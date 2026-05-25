"""Streamlit Viewer Component - PDF and Excel display with download options."""

import base64
import io

import pandas as pd
import streamlit as st


def render_pdf_viewer(pdf_file) -> None:
    """Render a PDF viewer pane using an iframe with base64-encoded PDF.

    Args:
        pdf_file: Uploaded PDF file (Streamlit UploadedFile)
    """
    st.subheader("📄 PDF Document")

    if pdf_file is None:
        st.info("No PDF uploaded yet.")
        return

    # Read PDF bytes
    pdf_bytes = pdf_file.getvalue()

    # Encode to base64 for iframe display
    base64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="600" type="application/pdf"></iframe>'

    st.markdown(pdf_display, unsafe_allow_html=True)

    # Download button for PDF
    st.download_button(
        label="⬇️ Download PDF",
        data=pdf_bytes,
        file_name=pdf_file.name,
        mime="application/pdf",
    )


def render_excel_viewer(
    excel_data: bytes | None,
    filename: str = "output.xlsx",
    highlight_columns: list[str] | None = None,
) -> None:
    """Render an Excel data viewer with optional highlighting and download.

    Args:
        excel_data: Excel file content as bytes
        filename: Name for the download file
        highlight_columns: Columns to highlight in the display
    """
    st.subheader("📊 Excel Output")

    if excel_data is None:
        st.info("No Excel data generated yet.")
        return

    # Read the Excel data into a DataFrame for display
    try:
        df = pd.read_excel(io.BytesIO(excel_data), engine="openpyxl")
    except Exception as e:
        st.error(f"Error reading Excel data: {e}")
        return

    if df.empty:
        st.warning("The Excel file contains no data.")
    else:
        st.caption(f"📊 {len(df)} rows × {len(df.columns)} columns")

        # Apply highlighting if specified
        if highlight_columns:
            # Style: highlight specific columns with green background
            def highlight_cols(s):
                return [
                    "background-color: #C6EFCE" if s.name in highlight_columns else ""
                    for _ in s
                ]

            styled_df = df.style.apply(highlight_cols)
            st.dataframe(styled_df, use_container_width=True, height=400)
        else:
            st.dataframe(df, use_container_width=True, height=400)

    # Download button
    st.download_button(
        label="⬇️ Download Excel",
        data=excel_data,
        file_name=filename,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


def render_results_view(
    pdf_file,
    excel_data: bytes | None,
    excel_filename: str = "output.xlsx",
    highlight_columns: list[str] | None = None,
    review_result: str = "",
) -> None:
    """Render the complete results view with PDF and Excel side by side.

    Args:
        pdf_file: Uploaded PDF file
        excel_data: Generated Excel file bytes
        excel_filename: Name for the Excel download
        highlight_columns: Columns to highlight
        review_result: Review feedback to display
    """
    # Show review result if available
    if review_result:
        with st.expander("🔍 Agent Review Notes", expanded=False):
            st.text(review_result)

    # Side-by-side layout
    col1, col2 = st.columns(2)

    with col1:
        render_pdf_viewer(pdf_file)

    with col2:
        render_excel_viewer(excel_data, excel_filename, highlight_columns)
