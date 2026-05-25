"""Excel handling utilities using openpyxl and pandas."""

import io
from typing import Any

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font


def read_excel_template(file) -> dict[str, Any]:
    """Read an Excel file and extract its structure (column headers and existing data).

    Args:
        file: File-like object or path to Excel file

    Returns:
        Dictionary with 'columns' (list of header names) and 'data' (list of row dicts)
    """
    if isinstance(file, bytes):
        file = io.BytesIO(file)

    df = pd.read_excel(file, engine="openpyxl")

    return {
        "columns": list(df.columns),
        "data": df.to_dict(orient="records"),
        "row_count": len(df),
    }


def write_excel(data: list[dict], sheet_name: str = "Extracted Data") -> bytes:
    """Write structured data to an Excel file.

    Args:
        data: List of dictionaries representing rows
        sheet_name: Name for the worksheet

    Returns:
        Excel file content as bytes
    """
    if not data:
        # Create empty workbook with a message
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name
        ws["A1"] = "No data extracted"
        buffer = io.BytesIO()
        wb.save(buffer)
        return buffer.getvalue()

    df = pd.DataFrame(data)

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)

        # Style the header row
        ws = writer.sheets[sheet_name]
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

    return buffer.getvalue()


def fill_excel_template(template_file, data: dict[str, Any]) -> bytes:
    """Fill an Excel template with extracted data.

    Args:
        template_file: File-like object of the template Excel
        data: Dictionary mapping column names to values (or list of values for multiple rows)

    Returns:
        Filled Excel file content as bytes
    """
    if isinstance(template_file, bytes):
        template_file = io.BytesIO(template_file)

    df = pd.read_excel(template_file, engine="openpyxl")

    # Determine if data contains lists (multiple rows) or single values
    max_rows = 1
    for value in data.values():
        if isinstance(value, list):
            max_rows = max(max_rows, len(value))

    # Fill data into the DataFrame
    new_rows = []
    for i in range(max_rows):
        row = {}
        for col in df.columns:
            col_lower = col.lower().strip()
            # Try to match column names (case-insensitive)
            matched_value = None
            for key, value in data.items():
                if key.lower().strip() == col_lower:
                    if isinstance(value, list):
                        matched_value = value[i] if i < len(value) else None
                    else:
                        matched_value = value if i == 0 else None
                    break
            row[col] = matched_value
        new_rows.append(row)

    # If template had existing data, append; otherwise replace
    if len(df) == 0:
        result_df = pd.DataFrame(new_rows, columns=df.columns)
    else:
        result_df = pd.concat([df, pd.DataFrame(new_rows, columns=df.columns)], ignore_index=True)

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        result_df.to_excel(writer, index=False, sheet_name="Sheet1")

        # Style: highlight filled cells
        ws = writer.sheets["Sheet1"]
        fill_highlight = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)

        # Style headers
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font

        # Highlight filled data rows (new rows start after original data)
        start_row = len(df) + 2  # +1 for header, +1 for 1-indexing
        for row_idx in range(start_row, start_row + max_rows):
            for cell in ws[row_idx]:
                if cell.value is not None:
                    cell.fill = fill_highlight

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

    return buffer.getvalue()
