from __future__ import annotations

import pytest

from app.services.chunking import TextSection, split_sections


def test_split_sections_keeps_page_and_produces_overlap() -> None:
    text = "第一段。" * 120
    chunks = split_sections(
        [TextSection(content=text, page_number=3)],
        chunk_size=200,
        overlap=40,
    )

    assert len(chunks) > 1
    assert all(chunk.page_number == 3 for chunk in chunks)
    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))
    assert all(len(chunk.content) <= 200 for chunk in chunks)


def test_split_sections_rejects_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        split_sections([TextSection(content="abc")], chunk_size=100, overlap=100)


def test_split_sections_skips_empty_sections() -> None:
    chunks = split_sections(
        [TextSection(content=" \n "), TextSection(content="有效内容", page_number=2)],
        chunk_size=100,
        overlap=10,
    )
    assert len(chunks) == 1
    assert chunks[0].content == "有效内容"
    assert chunks[0].page_number == 2
