from typing_test import text_generator
import pytest


@pytest.fixture
def book(monkeypatch, tmp_path):
    book_path = tmp_path / "book.txt"
    with open(book_path, "w", encoding="utf-8") as file:
        file.write("Hi my name is arthur how have you been all this time\n")

    monkeypatch.setattr(text_generator, "FILE_PATH", book_path)

    yield book_path


def test_passage(book):
    result = text_generator.get_passage(12)
    passage, start, lenth = result
    assert passage == "Hi my name is arthur how have you been all this time"
    assert lenth == 12
    assert start == 0


def test_get_error(monkeypatch, tmp_path):
    missing_book = tmp_path / "book.txt"
    monkeypatch.setattr(text_generator, "FILE_PATH", missing_book)

    with pytest.raises(FileNotFoundError):
        text_generator.get_passage(4)


def test_get_passage_agrees_with_corpus_slice(book):
    corpus = book.read_text(encoding="utf-8").split()
    target_length = 5

    passage, start, length = text_generator.get_passage(target_length)

    expected_words = corpus[start : start + length]

    assert length == target_length
    assert passage == " ".join(expected_words)
    assert len(passage.split()) == length
