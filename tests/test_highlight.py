import pytest
import Ceklaporan5

_MARK_OPEN = '<mark style="background-color: yellow;">'
_MARK_CLOSE = "</mark>"


def test_single_match_wrapped():
    result = Ceklaporan5.highlight_text("hello world", "hello")
    assert f"{_MARK_OPEN}hello{_MARK_CLOSE}" in result


def test_no_match_returns_text_unchanged():
    result = Ceklaporan5.highlight_text("hello world", "xyz")
    assert result == "hello world"


def test_multiple_matches_all_wrapped():
    result = Ceklaporan5.highlight_text("cat and cat", "cat")
    assert result.count(_MARK_OPEN) == 2


def test_case_insensitive_match():
    result = Ceklaporan5.highlight_text("Hello World", "hello")
    assert _MARK_OPEN in result


def test_case_insensitive_preserves_original_casing():
    result = Ceklaporan5.highlight_text("Hello World", "hello")
    assert "Hello" in result


def test_special_characters_in_phrase():
    result = Ceklaporan5.highlight_text("price (100.00)", "(100.00)")
    assert _MARK_OPEN in result


def test_surrounding_text_preserved():
    result = Ceklaporan5.highlight_text("before TERM after", "term")
    assert "before" in result
    assert "after" in result


def test_empty_text():
    result = Ceklaporan5.highlight_text("", "term")
    assert result == ""


def test_full_text_is_phrase():
    result = Ceklaporan5.highlight_text("penilaian", "penilaian")
    assert result == f'{_MARK_OPEN}penilaian{_MARK_CLOSE}'


def test_phrase_at_start_of_text():
    result = Ceklaporan5.highlight_text("term is here", "term")
    assert result.startswith(_MARK_OPEN)


def test_phrase_at_end_of_text():
    result = Ceklaporan5.highlight_text("here is the term", "term")
    assert result.endswith(_MARK_CLOSE)


def test_mark_tag_structure_is_valid():
    result = Ceklaporan5.highlight_text("test match here", "match")
    assert result.count(_MARK_OPEN) == result.count(_MARK_CLOSE)
