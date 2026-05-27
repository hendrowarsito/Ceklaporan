import pytest
from unittest.mock import MagicMock, patch
import Ceklaporan5

PDF_TYPE = "application/pdf"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _mock_file(name="file"):
    f = MagicMock()
    f.name = name
    return f


def test_extract_pdf_returns_page_texts():
    mock_file = _mock_file("test.pdf")
    page1, page2 = MagicMock(), MagicMock()
    page1.extract_text.return_value = "Page one text"
    page2.extract_text.return_value = "Page two text"

    with patch("Ceklaporan5.PyPDF2.PdfReader") as mock_reader:
        mock_reader.return_value.pages = [page1, page2]
        result = Ceklaporan5.extract_text(mock_file, PDF_TYPE)

    assert result == ["Page one text", "Page two text"]


def test_extract_pdf_single_page():
    mock_file = _mock_file("single.pdf")
    page = MagicMock()
    page.extract_text.return_value = "Only page"

    with patch("Ceklaporan5.PyPDF2.PdfReader") as mock_reader:
        mock_reader.return_value.pages = [page]
        result = Ceklaporan5.extract_text(mock_file, PDF_TYPE)

    assert result == ["Only page"]


def test_extract_pdf_empty_file():
    mock_file = _mock_file("empty.pdf")
    with patch("Ceklaporan5.PyPDF2.PdfReader") as mock_reader:
        mock_reader.return_value.pages = []
        result = Ceklaporan5.extract_text(mock_file, PDF_TYPE)

    assert result == []


def test_extract_docx_returns_paragraph_texts():
    mock_file = _mock_file("test.docx")
    para1, para2 = MagicMock(), MagicMock()
    para1.text = "Paragraph one"
    para2.text = "Paragraph two"

    with patch("Ceklaporan5.Document") as mock_doc:
        mock_doc.return_value.paragraphs = [para1, para2]
        result = Ceklaporan5.extract_text(mock_file, DOCX_TYPE)

    assert result == ["Paragraph one", "Paragraph two"]


def test_extract_docx_empty_document():
    mock_file = _mock_file("empty.docx")
    with patch("Ceklaporan5.Document") as mock_doc:
        mock_doc.return_value.paragraphs = []
        result = Ceklaporan5.extract_text(mock_file, DOCX_TYPE)

    assert result == []


def test_extract_unsupported_type_returns_empty():
    mock_file = _mock_file("test.txt")
    result = Ceklaporan5.extract_text(mock_file, "text/plain")
    assert result == []


def test_extract_unsupported_type_calls_st_warning():
    mock_file = _mock_file("test.txt")
    with patch.object(Ceklaporan5, "st") as mock_st_local:
        Ceklaporan5.extract_text(mock_file, "text/plain")
        mock_st_local.warning.assert_called()


def test_extract_pdf_exception_returns_empty():
    mock_file = _mock_file("bad.pdf")
    with patch("Ceklaporan5.PyPDF2.PdfReader", side_effect=Exception("corrupted")):
        result = Ceklaporan5.extract_text(mock_file, PDF_TYPE)
    assert result == []


def test_extract_pdf_exception_calls_st_error():
    mock_file = _mock_file("bad.pdf")
    with patch.object(Ceklaporan5, "st") as mock_st_local:
        with patch("Ceklaporan5.PyPDF2.PdfReader", side_effect=Exception("corrupted")):
            Ceklaporan5.extract_text(mock_file, PDF_TYPE)
        mock_st_local.error.assert_called()


def test_extract_docx_exception_returns_empty():
    mock_file = _mock_file("bad.docx")
    with patch("Ceklaporan5.Document", side_effect=Exception("corrupted")):
        result = Ceklaporan5.extract_text(mock_file, DOCX_TYPE)
    assert result == []


def test_extract_pdf_passes_file_to_reader():
    mock_file = _mock_file("test.pdf")
    with patch("Ceklaporan5.PyPDF2.PdfReader") as mock_reader:
        mock_reader.return_value.pages = []
        Ceklaporan5.extract_text(mock_file, PDF_TYPE)
    mock_reader.assert_called_once_with(mock_file)


def test_extract_docx_passes_file_to_document():
    mock_file = _mock_file("test.docx")
    with patch("Ceklaporan5.Document") as mock_doc:
        mock_doc.return_value.paragraphs = []
        Ceklaporan5.extract_text(mock_file, DOCX_TYPE)
    mock_doc.assert_called_once_with(mock_file)
