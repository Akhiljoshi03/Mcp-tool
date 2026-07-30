import re


def _word_count(text):
    return len(re.findall(r"\b\w+\b", text))


def test_word_count_basic():
    assert _word_count("hello world") == 2


def test_word_count_empty():
    assert _word_count("") == 0


def test_word_count_punctuation():
    assert _word_count("Hello, world! How are you?") == 5
