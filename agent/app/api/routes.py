from __future__ import annotations

import asyncio
import json
import logging
import tempfile
import uuid
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import StreamingResponse

from ..config import get_settings
from ..errors import AgentError
from ..models import (
    AnalyzeResponse,
    ChatRequest,
    ChatResponse,
    DeleteDocumentRequest,
    DocumentMetadata,
    IngestResponse,
    SearchRequest,
    SearchResponse,
    TextIngestRequest,
)
from ..runtime import get_extractor, get_rag_service
from ..security import require_internal_token
from ..services.extractor import DocumentExtractor
from ..services.rag import RAGService

logger = logging.getLogger(__name__)

router = APIRouter()
protected = APIRouter(dependencies=[Depends(require_internal_token)])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready() -> dict[str, object]:
    settings = get_settings()
    missing = []
    if not settings.dashvector_api_key:
        missing.append("DASHVECTOR_API_KEY")
    if not settings.dashvector_endpoint:
        missing.append("DASHVECTOR_ENDPOINT")
    if not settings.embedding_api_key:
        missing.append("EMBEDDING_API_KEY")
    if not settings.chat_api_key:
        missing.append("CHAT_API_KEY")
    return {
        "status": "ok" if not missing else "degraded",
        "missing": missing,
        "vision_enabled": settings.vision_enabled,
        "collection": settings.dashvector_collection,
    }


@protected.get("/v1/vector/stats")
async def vector_stats(
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> dict[str, object]:
    return await rag.vector_store.stats()


@protected.post("/v1/documents/ingest-text", response_model=IngestResponse)
async def ingest_text(
    request: TextIngestRequest,
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> IngestResponse:
    result = await rag.ingest_text(metadata=request.metadata, content=request.content)
    return IngestResponse(
        tenant_id=result.tenant_id,
        knowledge_base_id=result.knowledge_base_id,
        document_id=result.document_id,
        chunks=result.chunks,
        sections=result.sections,
        extracted_chars=result.extracted_chars,
        collection=result.collection,
    )


@protected.post("/v1/documents/ingest", response_model=IngestResponse)
async def ingest_file(
    file: Annotated[UploadFile, File()],
    tenant_id: Annotated[str, Form(min_length=1, max_length=128)],
    knowledge_base_id: Annotated[str, Form(min_length=1, max_length=128)],
    rag: Annotated[RAGService, Depends(get_rag_service)],
    extractor: Annotated[DocumentExtractor, Depends(get_extractor)],
    document_id: Annotated[str | None, Form(max_length=128)] = None,
    file_id: Annotated[str | None, Form(max_length=128)] = None,
    source_type: Annotated[str, Form(max_length=64)] = "file",
    tags: Annotated[str, Form(max_length=2000)] = "",
) -> IngestResponse:
    metadata = _metadata(
        tenant_id=tenant_id,
        knowledge_base_id=knowledge_base_id,
        document_id=document_id,
        file_id=file_id,
        file_name=file.filename or "upload.bin",
        source_type=source_type,
        tags=tags,
    )
    temp_path = await _save_upload(file)
    try:
        sections = await extractor.extract(
            path=temp_path,
            file_name=metadata.file_name,
            content_type=file.content_type or "",
        )
        result = await rag.ingest_sections(metadata=metadata, sections=sections)
    finally:
        temp_path.unlink(missing_ok=True)
    return IngestResponse(
        tenant_id=result.tenant_id,
        knowledge_base_id=result.knowledge_base_id,
        document_id=result.document_id,
        chunks=result.chunks,
        sections=result.sections,
        extracted_chars=result.extracted_chars,
        collection=result.collection,
    )


@protected.post("/v1/documents/analyze", response_model=AnalyzeResponse)
async def analyze_file(
    file: Annotated[UploadFile, File()],
    extractor: Annotated[DocumentExtractor, Depends(get_extractor)],
) -> AnalyzeResponse:
    content_type = file.content_type or ""
    file_name = file.filename or "upload.bin"
    temp_path = await _save_upload(file)
    try:
        sections = await extractor.extract(
            path=temp_path,
            file_name=file_name,
            content_type=content_type,
        )
    finally:
        temp_path.unlink(missing_ok=True)
    return AnalyzeResponse(
        file_name=file_name,
        content_type=content_type,
        extracted_chars=sum(len(section.content) for section in sections),
        sections=[
            {
                "content": section.content,
                "page_number": section.page_number,
            }
            for section in sections
        ],
    )


@protected.post("/v1/documents/delete")
async def delete_document(
    request: DeleteDocumentRequest,
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> dict[str, object]:
    deleted = await rag.delete_document(
        tenant_id=request.tenant_id,
        document_id=request.document_id,
    )
    return {"deleted_chunks": deleted}


@protected.post("/v1/retrieval/search", response_model=SearchResponse)
async def search(
    request: SearchRequest,
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> SearchResponse:
    hits = await rag.retrieve(request)
    return SearchResponse(query=request.query, hits=hits)


@protected.post("/v1/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> ChatResponse:
    answer, citations = await rag.answer(request)
    return ChatResponse(answer=answer, citations=citations)


@protected.post("/v1/chat/stream")
async def chat_stream(
    request: ChatRequest,
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> StreamingResponse:
    async def events() -> AsyncIterator[str]:
        try:
            async for item in rag.stream_answer(request):
                name = item["event"]
                payload = json.dumps(item["data"], ensure_ascii=False)
                yield f"event: {name}\ndata: {payload}\n\n"
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.exception("streaming chat failed")
            message = exc.message if isinstance(exc, AgentError) else "chat failed"
            payload = json.dumps({"message": message}, ensure_ascii=False)
            yield f"event: error\ndata: {payload}\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


async def _save_upload(file: UploadFile) -> Path:
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "").suffix[:20]
    handle = tempfile.NamedTemporaryFile(
        prefix="chant-agent-",
        suffix=suffix,
        dir=settings.data_dir,
        delete=False,
    )
    path = Path(handle.name)
    total = 0
    try:
        while chunk := await file.read(1024 * 1024):
            total += len(chunk)
            if total > settings.max_upload_bytes:
                raise AgentError(
                    f"upload exceeds {settings.max_upload_mb} MB",
                    status_code=413,
                )
            handle.write(chunk)
    except Exception:
        handle.close()
        path.unlink(missing_ok=True)
        raise
    else:
        handle.close()
        return path


def _metadata(
    *,
    tenant_id: str,
    knowledge_base_id: str,
    document_id: str | None,
    file_id: str | None,
    file_name: str,
    source_type: str,
    tags: str,
) -> DocumentMetadata:
    return DocumentMetadata(
        tenant_id=tenant_id,
        knowledge_base_id=knowledge_base_id,
        document_id=(document_id or uuid.uuid4().hex).strip(),
        file_id=file_id,
        file_name=file_name,
        source_type=source_type,
        tags=_parse_tags(tags),
    )


def _parse_tags(raw: str) -> list[str]:
    value = raw.strip()
    if not value:
        return []
    if value.startswith("["):
        parsed = json.loads(value)
        if not isinstance(parsed, list) or not all(isinstance(item, str) for item in parsed):
            raise AgentError("tags must be a JSON array of strings or a comma-separated string")
        return parsed
    return [item.strip() for item in value.replace("，", ",").split(",") if item.strip()]


router.include_router(protected)
