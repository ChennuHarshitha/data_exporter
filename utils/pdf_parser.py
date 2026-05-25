"""PDF parsing utilities using pdfplumber."""

import io
from typing import Any

import pdfplumber
import pandas as pd


def extract_pdf_text(file) -> str:
    """Extract full text content from a PDF file.

    Args:
        file: File-like object or path to PDF

    Returns:
        Complete text content from all pages
    """
    text_parts = []

    if isinstance(file, bytes):
        file = io.BytesIO(file)

    with pdfplumber.open(file) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {page_num} ---\n{page_text}")

    return "\n\n".join(text_parts)


def extract_pdf_tables(file) -> list[pd.DataFrame]:
    """Extract tables from a PDF file.

    Args:
        file: File-like object or path to PDF

    Returns:
        List of DataFrames, one per table found
    """
    tables = []

    if isinstance(file, bytes):
        file = io.BytesIO(file)

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_tables = page.extract_tables()
            for table in page_tables:
                if table and len(table) > 1:
                    # Use first row as headers
                    headers = [str(h).strip() if h else f"col_{i}" for i, h in enumerate(table[0])]
                    rows = table[1:]
                    df = pd.DataFrame(rows, columns=headers)
                    tables.append(df)

    return tables


def extract_pdf_metadata(file) -> dict[str, Any]:
    """Extract metadata from a PDF file.

    Args:
        file: File-like object or path to PDF

    Returns:
        Dictionary with PDF metadata (page count, etc.)
    """
    if isinstance(file, bytes):
        file = io.BytesIO(file)

    with pdfplumber.open(file) as pdf:
        return {
            "page_count": len(pdf.pages),
            "metadata": pdf.metadata or {},
        }


def get_pdf_content_summary(file) -> dict[str, Any]:
    """Get a summary of PDF content including text length and table count.

    Args:
        file: File-like object or path to PDF

    Returns:
        Dictionary with content summary
    """
    if isinstance(file, bytes):
        file = io.BytesIO(file)

    text = extract_pdf_text(file)

    # Reset file position for tables
    if hasattr(file, "seek"):
        file.seek(0)

    tables = extract_pdf_tables(file)

    return {
        "text_length": len(text),
        "text_preview": text[:500] if text else "",
        "table_count": len(tables),
        "tables_preview": [df.head(3).to_dict() for df in tables[:3]],
    }
