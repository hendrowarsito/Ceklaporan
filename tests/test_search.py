import pytest
import Ceklaporan5


def test_exact_match_single_page():
    results = Ceklaporan5.search_text_ignore_spaces(["hello world"], "hello world")
    assert len(results) == 1
    assert results[0][0] == 1
    assert results[0][2] == 1


def test_no_match_returns_empty():
    results = Ceklaporan5.search_text_ignore_spaces(["no match here"], "xyz abc")
    assert results == []


def test_extra_whitespace_between_words():
    results = Ceklaporan5.search_text_ignore_spaces(["hello   world"], "hello world")
    assert len(results) == 1
    assert results[0][2] == 1


def test_newline_between_words():
    results = Ceklaporan5.search_text_ignore_spaces(["hello\nworld"], "hello world")
    assert len(results) == 1


def test_tab_between_words():
    results = Ceklaporan5.search_text_ignore_spaces(["hello\tworld"], "hello world")
    assert len(results) == 1


def test_case_insensitive_match():
    results = Ceklaporan5.search_text_ignore_spaces(["Hello World"], "hello world")
    assert len(results) == 1


def test_multiple_matches_on_same_page():
    results = Ceklaporan5.search_text_ignore_spaces(
        ["the cat sat on the mat, the cat is back"], "the cat"
    )
    assert len(results) == 1
    assert results[0][2] == 2


def test_matches_on_multiple_pages():
    doc = ["page one has term here", "page two no match", "page three has term too"]
    results = Ceklaporan5.search_text_ignore_spaces(doc, "term")
    assert len(results) == 2
    assert results[0][0] == 1
    assert results[1][0] == 3


def test_correct_page_numbers():
    doc = ["nothing", "nothing", "found here"]
    results = Ceklaporan5.search_text_ignore_spaces(doc, "found")
    assert results[0][0] == 3


def test_empty_document():
    results = Ceklaporan5.search_text_ignore_spaces([], "search")
    assert results == []


def test_single_word_phrase():
    results = Ceklaporan5.search_text_ignore_spaces(["penilaian aset tanah"], "penilaian")
    assert len(results) == 1
    assert results[0][2] == 1


def test_special_regex_characters_in_phrase():
    results = Ceklaporan5.search_text_ignore_spaces(["price is (100.00)"], "(100.00)")
    assert len(results) == 1


def test_returns_page_text():
    page = "some content with term inside"
    results = Ceklaporan5.search_text_ignore_spaces([page], "term")
    assert results[0][1] == page


def test_phrase_not_in_empty_page():
    results = Ceklaporan5.search_text_ignore_spaces([""], "term")
    assert results == []


def test_multiword_phrase_with_mixed_spacing():
    results = Ceklaporan5.search_text_ignore_spaces(
        ["laporan  penilaian  aset"], "laporan penilaian aset"
    )
    assert len(results) == 1
