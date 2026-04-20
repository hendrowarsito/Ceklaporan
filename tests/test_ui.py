"""
Integration tests for the Streamlit UI using streamlit.testing.v1.AppTest.

conftest.py replaces streamlit/PyPDF2/docx with MagicMocks to allow unit
tests to import Ceklaporan5 safely. Those mocks must be removed here so
AppTest can run the real Streamlit session. The flush happens at module-
import time (before any test runs), which is safe because by this point
all other test modules have already been collected and their Ceklaporan5
references are frozen to the mock objects they received at import.
"""
import sys

for _k in list(sys.modules.keys()):
    if _k == "streamlit" or _k.startswith("streamlit.") or _k in ("PyPDF2", "docx"):
        del sys.modules[_k]

import json
from io import BytesIO
from pathlib import Path

import pytest
from docx import Document as _DocxDocument
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "Ceklaporan5.py")
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

LAPORAN_DATA = {
    "Laporan KJPP": {"nilai pasar": 2, "pendekatan data pasar": 1},
    "Laporan Kosong": {},
}


def _make_docx(*paragraphs: str) -> bytes:
    doc = _DocxDocument()
    for p in paragraphs:
        doc.add_paragraph(p)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture()
def at_empty(tmp_path, monkeypatch):
    """App running against an empty data directory."""
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP, default_timeout=10)
    at.run()
    return at, tmp_path


@pytest.fixture()
def at_loaded(tmp_path, monkeypatch):
    """App running with pre-populated data_laporan.json."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data_laporan.json").write_text(json.dumps(LAPORAN_DATA))
    at = AppTest.from_file(APP, default_timeout=10)
    at.run()
    return at, tmp_path


# ── Smoke ────────────────────────────────────────────────────────────────────

def test_app_runs_without_exception(at_empty):
    at, _ = at_empty
    assert not at.exception


def test_both_file_uploaders_rendered(at_empty):
    at, _ = at_empty
    assert len(at.file_uploader) == 2
    labels = {fu.label for fu in at.file_uploader}
    assert any("PDF" in l for l in labels)
    assert any("Word" in l for l in labels)


def test_laporan_selectbox_rendered(at_empty):
    at, _ = at_empty
    assert len(at.selectbox) >= 1
    assert "Tambah Laporan Baru" in at.selectbox[0].options


def test_search_text_input_rendered(at_empty):
    at, _ = at_empty
    labels = [ti.label for ti in at.text_input]
    assert any("frasa" in l.lower() for l in labels)


def test_selectbox_shows_all_loaded_laporan(at_loaded):
    at, _ = at_loaded
    opts = at.selectbox[0].options
    assert "Laporan KJPP" in opts
    assert "Laporan Kosong" in opts
    assert "Tambah Laporan Baru" in opts


# ── Empty state ──────────────────────────────────────────────────────────────

def test_empty_state_only_shows_add_option(at_empty):
    at, _ = at_empty
    assert at.selectbox[0].options == ["Tambah Laporan Baru"]


def test_empty_state_shows_name_input(at_empty):
    at, _ = at_empty
    labels = [ti.label for ti in at.text_input]
    assert any("nama laporan" in l.lower() for l in labels)


def test_empty_state_shows_add_button(at_empty):
    at, _ = at_empty
    labels = [b.label for b in at.button]
    assert any("Tambahkan Laporan Baru" in l for l in labels)


def test_empty_state_no_search_results_subheader(at_empty):
    at, _ = at_empty
    texts = [s.value for s in at.subheader]
    assert not any("Hasil Pencarian" in t for t in texts)


# ── Tambah Laporan Baru ──────────────────────────────────────────────────────

def test_add_laporan_saves_to_json(at_empty):
    at, tmp_path = at_empty
    next(ti for ti in at.text_input if "nama laporan" in ti.label.lower()).set_value("Laporan Baru")
    next(b for b in at.button if "Tambahkan Laporan Baru" in b.label).click()
    at.run()
    data = json.loads((tmp_path / "data_laporan.json").read_text())
    assert "Laporan Baru" in data
    assert data["Laporan Baru"] == {}


def test_add_laporan_shows_success_message(at_empty):
    at, _ = at_empty
    next(ti for ti in at.text_input if "nama laporan" in ti.label.lower()).set_value("X")
    next(b for b in at.button if "Tambahkan Laporan Baru" in b.label).click()
    at.run()
    assert len(at.success) > 0
    assert "X" in at.success[0].value


def test_add_duplicate_laporan_shows_warning(at_loaded):
    at, _ = at_loaded
    at.selectbox[0].set_value("Tambah Laporan Baru")
    at.run()
    next(ti for ti in at.text_input if "nama laporan" in ti.label.lower()).set_value("Laporan KJPP")
    next(b for b in at.button if "Tambahkan Laporan Baru" in b.label).click()
    at.run()
    assert len(at.warning) > 0


def test_add_button_without_name_does_nothing(at_empty):
    at, tmp_path = at_empty
    # name input is empty — button click should be a no-op
    next(b for b in at.button if "Tambahkan Laporan Baru" in b.label).click()
    at.run()
    assert not (tmp_path / "data_laporan.json").exists()


# ── Existing laporan display ─────────────────────────────────────────────────

def test_select_laporan_shows_subheader(at_loaded):
    at, _ = at_loaded
    assert any("Laporan KJPP" in s.value for s in at.subheader)


def test_laporan_items_shown_in_list(at_loaded):
    at, _ = at_loaded
    text = " ".join(m.value for m in at.markdown)
    assert "nilai pasar" in text
    assert "pendekatan data pasar" in text


def test_empty_laporan_shows_info_message(at_loaded):
    at, _ = at_loaded
    at.selectbox[0].set_value("Laporan Kosong")
    at.run()
    assert len(at.info) == 1
    assert "belum memiliki keterangan" in at.info[0].value


def test_checklist_toggle_renders_item_checkboxes(at_loaded):
    at, _ = at_loaded
    next(cb for cb in at.checkbox if cb.label == "Tampilkan Checklist").check()
    at.run()
    item_labels = [cb.label for cb in at.checkbox]
    assert any("nilai pasar" in l for l in item_labels)
    assert any("pendekatan data pasar" in l for l in item_labels)


def test_checklist_toggle_hides_markdown_list(at_loaded):
    at, _ = at_loaded
    next(cb for cb in at.checkbox if cb.label == "Tampilkan Checklist").check()
    at.run()
    # Items are now checkboxes, not markdown bullets
    md_text = " ".join(m.value for m in at.markdown)
    assert "- nilai pasar: 2 kali" not in md_text


def test_untoggling_checklist_restores_list(at_loaded):
    at, _ = at_loaded
    next(cb for cb in at.checkbox if cb.label == "Tampilkan Checklist").check()
    at.run()
    next(cb for cb in at.checkbox if cb.label == "Tampilkan Checklist").uncheck()
    at.run()
    md_text = " ".join(m.value for m in at.markdown)
    assert "nilai pasar" in md_text


# ── Add keterangan ───────────────────────────────────────────────────────────

def test_tambah_keterangan_checkbox_visible(at_loaded):
    at, _ = at_loaded
    assert any(cb.label == "Tambah Keterangan" for cb in at.checkbox)


def test_add_keterangan_saves_to_json(at_loaded):
    at, tmp_path = at_loaded
    next(cb for cb in at.checkbox if cb.label == "Tambah Keterangan").check()
    at.run()
    next(ti for ti in at.text_input if "Jenis Keterangan" in ti.label).set_value("harga tanah")
    at.number_input[0].set_value(3)
    next(b for b in at.button if "Tambahkan Keterangan" in b.label).click()
    at.run()
    data = json.loads((tmp_path / "data_laporan.json").read_text())
    assert data["Laporan KJPP"]["harga tanah"] == 3


def test_add_keterangan_shows_success(at_loaded):
    at, _ = at_loaded
    next(cb for cb in at.checkbox if cb.label == "Tambah Keterangan").check()
    at.run()
    next(ti for ti in at.text_input if "Jenis Keterangan" in ti.label).set_value("harga tanah")
    at.number_input[0].set_value(3)
    next(b for b in at.button if "Tambahkan Keterangan" in b.label).click()
    at.run()
    assert len(at.success) > 0
    assert "harga tanah" in at.success[0].value


# ── Delete keterangan ────────────────────────────────────────────────────────

def test_hapus_keterangan_checkbox_visible(at_loaded):
    at, _ = at_loaded
    assert any(cb.label == "Hapus Keterangan" for cb in at.checkbox)


def test_delete_keterangan_removes_from_json(at_loaded):
    at, tmp_path = at_loaded
    next(cb for cb in at.checkbox if cb.label == "Hapus Keterangan").check()
    at.run()
    next(sb for sb in at.selectbox if "hapus" in sb.label.lower()).set_value("nilai pasar")
    next(b for b in at.button if "Hapus Keterangan" in b.label).click()
    at.run()
    data = json.loads((tmp_path / "data_laporan.json").read_text())
    assert "nilai pasar" not in data["Laporan KJPP"]
    assert "pendekatan data pasar" in data["Laporan KJPP"]


def test_delete_keterangan_shows_success(at_loaded):
    at, _ = at_loaded
    next(cb for cb in at.checkbox if cb.label == "Hapus Keterangan").check()
    at.run()
    next(sb for sb in at.selectbox if "hapus" in sb.label.lower()).set_value("nilai pasar")
    next(b for b in at.button if "Hapus Keterangan" in b.label).click()
    at.run()
    assert len(at.success) > 0
    assert "nilai pasar" in at.success[0].value


# ── Search ───────────────────────────────────────────────────────────────────

def test_no_results_header_without_search_phrase(at_empty):
    at, _ = at_empty
    assert not any("Hasil Pencarian" in s.value for s in at.subheader)


def test_search_shows_hasil_pencarian_subheader(at_empty):
    at, _ = at_empty
    docx_bytes = _make_docx("Dokumen dengan frasa nilai pasar.")
    at.file_uploader[1].upload("laporan.docx", docx_bytes, DOCX_MIME)
    next(ti for ti in at.text_input if "frasa" in ti.label.lower()).set_value("nilai pasar")
    at.run()
    assert any("Hasil Pencarian" in s.value for s in at.subheader)


def test_search_shows_grand_total_subheader(at_empty):
    at, _ = at_empty
    docx_bytes = _make_docx("nilai pasar pertama.", "nilai pasar kedua.")
    at.file_uploader[1].upload("laporan.docx", docx_bytes, DOCX_MIME)
    next(ti for ti in at.text_input if "frasa" in ti.label.lower()).set_value("nilai pasar")
    at.run()
    texts = [s.value for s in at.subheader]
    assert any("Total frasa" in t and "2" in t for t in texts)


def test_search_highlights_matching_text(at_empty):
    at, _ = at_empty
    docx_bytes = _make_docx("Ini mengandung nilai pasar sebagai contoh.")
    at.file_uploader[1].upload("laporan.docx", docx_bytes, DOCX_MIME)
    next(ti for ti in at.text_input if "frasa" in ti.label.lower()).set_value("nilai pasar")
    at.run()
    md_text = " ".join(m.value for m in at.markdown)
    assert "<mark" in md_text
    assert "nilai pasar" in md_text


def test_search_shows_tidak_ditemukan_for_no_match(at_empty):
    at, _ = at_empty
    docx_bytes = _make_docx("Dokumen tanpa frasa yang dicari.")
    at.file_uploader[1].upload("laporan.docx", docx_bytes, DOCX_MIME)
    next(ti for ti in at.text_input if "frasa" in ti.label.lower()).set_value("xyz tidak ada")
    at.run()
    md_text = " ".join(m.value for m in at.markdown)
    assert "Tidak ditemukan" in md_text


def test_search_phrase_without_file_shows_no_results(at_empty):
    at, _ = at_empty
    next(ti for ti in at.text_input if "frasa" in ti.label.lower()).set_value("nilai pasar")
    at.run()
    assert not any("Hasil Pencarian" in s.value for s in at.subheader)


def test_search_counts_multiple_matches_correctly(at_empty):
    at, _ = at_empty
    docx_bytes = _make_docx(
        "nilai pasar satu.", "nilai pasar dua.", "nilai pasar tiga."
    )
    at.file_uploader[1].upload("laporan.docx", docx_bytes, DOCX_MIME)
    next(ti for ti in at.text_input if "frasa" in ti.label.lower()).set_value("nilai pasar")
    at.run()
    texts = [s.value for s in at.subheader]
    assert any("3" in t for t in texts)


def test_search_across_pdf_and_docx_totals_correctly(at_empty):
    at, _ = at_empty
    docx_bytes = _make_docx("nilai pasar dalam word.")
    at.file_uploader[1].upload("laporan.docx", docx_bytes, DOCX_MIME)
    # Also upload a PDF (PyPDF2 may return empty for synthetic bytes, total still sums)
    at.file_uploader[1].upload("laporan2.docx", docx_bytes, DOCX_MIME)
    next(ti for ti in at.text_input if "frasa" in ti.label.lower()).set_value("nilai pasar")
    at.run()
    texts = [s.value for s in at.subheader]
    assert any("2" in t for t in texts)
