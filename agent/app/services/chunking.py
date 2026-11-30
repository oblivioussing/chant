from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class TextSection:
    content: str
    page_number: int | None = None


@dataclass(slots=True, frozen=True)
class TextChunk:
    content: str
    chunk_index: int
    page_number: int | None = None


_SEPARATORS = ("\n\n", "\n", "。", "！", "？", ". ", "! ", "? ", "；", "; ", "，", ", ")


def split_sections(
    sections: list[TextSection],
    *,
    chunk_size: int,
    overlap: int,
) -> list[TextChunk]:
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be in [0, chunk_size)")

    chunks: list[TextChunk] = []
    index = 0
    for section in sections:
        text = _normalize(section.content)
        if not text:
            continue
        for part in _split_text(text, chunk_size=chunk_size, overlap=overlap):
            chunks.append(
                TextChunk(
                    content=part,
                    chunk_index=index,
                    page_number=section.page_number,
                )
            )
            index += 1
    return chunks


def _split_text(text: str, *, chunk_size: int, overlap: int) -> list[str]:
    chunks: list[str] = []
    start = 0
    text_length = len(text)

    while start < text_length:
        hard_end = min(start + chunk_size, text_length)
        end = hard_end
        if hard_end < text_length:
            soft_start = start + max(chunk_size // 2, 1)
            for separator in _SEPARATORS:
                candidate = text.rfind(separator, soft_start, hard_end)
                if candidate >= soft_start:
                    end = candidate + len(separator)
                    break

        part = text[start:end].strip()
        if part:
            chunks.append(part)
        if end >= text_length:
            break

        next_start = max(end - overlap, start + 1)
        while next_start < end and text[next_start].isspace():
            next_start += 1
        start = next_start

    return chunks


def _normalize(text: str) -> str:
    text = text.replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
