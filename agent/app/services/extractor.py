from __future__ import annotations

import asyncio
import csv
import io
import json
from pathlib import Path

from ..clients.vision import VisionClient
from ..config import Settings
from ..errors import AgentError
from .chunking import TextSection

_TEXT_SUFFIXES = {
    ".txt",
    ".md",
    ".markdown",
    ".csv",
    ".tsv",
    ".json",
    ".yaml",
    ".yml",
    ".xml",
    ".html",
    ".htm",
    ".log",
}
_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
_OFFICE_SUFFIXES = {".pdf", ".docx", ".xlsx", ".xlsm"}
SUPPORTED_SUFFIXES = _TEXT_SUFFIXES | _IMAGE_SUFFIXES | _OFFICE_SUFFIXES


class DocumentExtractor:
    def __init__(self, settings: Settings, vision: VisionClient) -> None:
        self.settings = settings
        self.vision = vision

    async def extract(
        self,
        *,
        path: Path,
        file_name: str,
        content_type: str,
    ) -> list[TextSection]:
        suffix = Path(file_name).suffix.lower()
        if suffix not in SUPPORTED_SUFFIXES:
            allowed = ", ".join(sorted(SUPPORTED_SUFFIXES))
            raise AgentError(f"unsupported file type {suffix or '(none)'}; allowed: {allowed}")

        if suffix in _IMAGE_SUFFIXES:
            if not self.vision.enabled:
                raise AgentError(
                    "image extraction requires a configured vision model",
                    status_code=503,
                )
            data = await asyncio.to_thread(path.read_bytes)
            text = await self.vision.analyze_image(
                data,
                _normalize_image_mime(content_type, suffix),
                file_name,
            )
            return [TextSection(content=text)]

        if suffix == ".pdf":
            return await self._extract_pdf(path, file_name)
        if suffix == ".docx":
            return await asyncio.to_thread(self._extract_docx, path)
        if suffix in {".xlsx", ".xlsm"}:
            return await asyncio.to_thread(self._extract_xlsx, path)
        if suffix in {".csv", ".tsv"}:
            return await asyncio.to_thread(self._extract_csv, path, suffix)
        if suffix == ".json":
            return await asyncio.to_thread(self._extract_json, path)
        if suffix in {".html", ".htm"}:
            return await asyncio.to_thread(self._extract_html, path)

        text = await asyncio.to_thread(path.read_text, encoding="utf-8", errors="replace")
        return [TextSection(content=text)]

    async def _extract_pdf(self, path: Path, file_name: str) -> list[TextSection]:
        sections = await asyncio.to_thread(self._extract_pdf_text_sync, path)
        if not self.vision.enabled:
            return sections

        for index, section in enumerate(sections):
            if len(section.content) >= self.settings.pdf_vision_min_text_chars:
                continue
            image = await asyncio.to_thread(self._render_pdf_page, path, index)
            vision_text = await self.vision.analyze_image(
                image,
                "image/png",
                f"{file_name} 第{index + 1}页",
            )
            sections[index] = TextSection(
                content=vision_text,
                page_number=index + 1,
            )
        return sections

    def _extract_pdf_text_sync(self, path: Path) -> list[TextSection]:
        import fitz

        sections: list[TextSection] = []
        with fitz.open(path) as document:
            for page_index, page in enumerate(document, 1):
                text = page.get_text("text").strip()
                sections.append(
                    TextSection(
                        content=text or f"第 {page_index} 页未提取到文本，需要视觉识别。",
                        page_number=page_index,
                    )
                )
        return sections

    def _render_pdf_page(self, path: Path, index: int) -> bytes:
        import fitz

        with fitz.open(path) as document:
            page = document[index]
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            return pixmap.tobytes("png")

    def _extract_docx(self, path: Path) -> list[TextSection]:
        from docx import Document

        document = Document(path)
        blocks: list[str] = []
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                blocks.append(paragraph.text.strip())
        for table_index, table in enumerate(document.tables, 1):
            rows = [
                " | ".join(cell.text.strip().replace("\n", " ") for cell in row.cells)
                for row in table.rows
            ]
            rows = [row for row in rows if row.strip(" |")]
            if rows:
                blocks.append(f"[表格 {table_index}]\n" + "\n".join(rows))
        return [TextSection(content="\n\n".join(blocks))]

    def _extract_xlsx(self, path: Path) -> list[TextSection]:
        from openpyxl import load_workbook

        workbook = load_workbook(path, read_only=True, data_only=True)
        sections: list[TextSection] = []
        try:
            for sheet in workbook.worksheets:
                lines: list[str] = [f"[工作表：{sheet.title}]"]
                for row in sheet.iter_rows(values_only=True):
                    values = ["" if value is None else str(value) for value in row]
                    if any(value.strip() for value in values):
                        lines.append(" | ".join(values).rstrip())
                sections.append(TextSection(content="\n".join(lines)))
        finally:
            workbook.close()
        return sections

    def _extract_csv(self, path: Path, suffix: str) -> list[TextSection]:
        raw = path.read_text(encoding="utf-8-sig", errors="replace")
        delimiter = "\t" if suffix == ".tsv" else ","
        reader = csv.reader(io.StringIO(raw), delimiter=delimiter)
        lines = [" | ".join(cell.strip() for cell in row) for row in reader]
        return [TextSection(content="\n".join(line for line in lines if line.strip()))]

    def _extract_json(self, path: Path) -> list[TextSection]:
        raw = path.read_text(encoding="utf-8", errors="replace")
        parsed = json.loads(raw)
        return [TextSection(content=json.dumps(parsed, ensure_ascii=False, indent=2, default=str))]

    def _extract_html(self, path: Path) -> list[TextSection]:
        from html.parser import HTMLParser

        class TextParser(HTMLParser):
            def __init__(self) -> None:
                super().__init__()
                self.parts: list[str] = []

            def handle_data(self, data: str) -> None:
                value = data.strip()
                if value:
                    self.parts.append(value)

        parser = TextParser()
        parser.feed(path.read_text(encoding="utf-8", errors="replace"))
        return [TextSection(content="\n".join(parser.parts))]


def _normalize_image_mime(content_type: str, suffix: str) -> str:
    if content_type.startswith("image/"):
        return content_type
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
        ".tif": "image/tiff",
        ".tiff": "image/tiff",
    }.get(suffix, "image/png")
