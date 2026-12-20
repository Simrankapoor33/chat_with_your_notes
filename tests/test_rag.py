import os
import json
import pytest

from rag_engine import RAGEngine

TEST_NOTES_DIR = "tests/temp_notes"
INDEX_PATH = "tests/temp_index"


@pytest.fixture
def engine(tmp_path):
    notes = tmp_path / "notes"
    notes.mkdir()
    (notes / "sample.txt").write_text(
        "RAG stands for Retrieval-Augmented Generation. "
        "It retrieves relevant chunks from a vector database and feeds them to an LLM."
    )
    eng = RAGEngine(
        notes_dir=str(notes),
        index_path=str(tmp_path / "index"),
        top_k=2,
    )
    return eng


def test_retrieve_returns_chunks(engine):
    results = engine.retrieve("What does RAG stand for?")
    assert len(results) > 0
    doc, score = results[0]
    assert "Retrieval-Augmented Generation" in doc.page_content


def test_ask_returns_answer_and_sources(engine):
    result = engine.ask("What does RAG stand for?")
    assert "answer" in result
    assert "sources" in result
    assert len(result["sources"]) > 0


def test_test_set_has_expected_structure():
    with open("tests/test_questions.json", "r", encoding="utf-8") as f:
        tests = json.load(f)
    assert isinstance(tests, list)
    assert len(tests) > 0
    for t in tests:
        assert "question" in t
        assert "expected_keywords" in t
