"""
Root conftest.py — mocks heavy/optional dependencies before any test file
imports Ceklaporan5. The app has top-level st.* calls that execute on import,
so we need careful mock configuration to avoid errors during collection.
"""
import sys
from unittest.mock import MagicMock

# --- Mock PyPDF2 ---
mock_pypdf2 = MagicMock()
sys.modules["PyPDF2"] = mock_pypdf2

# --- Mock python-docx ---
mock_docx = MagicMock()
sys.modules["docx"] = mock_docx

# --- Mock streamlit ---
mock_st = MagicMock()

# st.columns must unpack into exactly 2 context managers
_col = MagicMock()
mock_st.columns.return_value = [_col, _col]

# Return falsy/empty values so conditional UI blocks are skipped on import
mock_st.selectbox.return_value = None
mock_st.text_input.return_value = ""
mock_st.file_uploader.return_value = []

sys.modules["streamlit"] = mock_st
