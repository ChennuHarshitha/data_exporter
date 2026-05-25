"""Streamlit Sidebar Component - Mode selection and LLM configuration."""

import streamlit as st

from config.llm_config import DEFAULT_MODELS, PROVIDER_DISPLAY_NAMES


def render_sidebar() -> dict:
    """Render the sidebar with mode selection, LLM config, and file uploaders.

    Returns:
        Dictionary with all sidebar selections:
        {
            'mode': 'extract' | 'fill',
            'provider': str,
            'model_name': str,
            'api_key': str,
            'temperature': float,
            'azure_endpoint': str | None,
            'pdf_file': UploadedFile | None,
            'excel_file': UploadedFile | None,
            'process_clicked': bool,
        }
    """
    with st.sidebar:
        st.title("⚙️ Configuration")

        # --- Mode Selection ---
        st.header("📋 Operation Mode")
        mode = st.radio(
            "Select Mode",
            options=["Extract Data", "Fill Data"],
            help=(
                "**Extract Data**: Upload a PDF → AI extracts structured data → Download as Excel\n\n"
                "**Fill Data**: Upload PDF + Excel template → AI fills the template with data from the PDF"
            ),
        )
        mode_key = "extract" if mode == "Extract Data" else "fill"

        st.divider()

        # --- LLM Configuration ---
        st.header("🤖 LLM Configuration")

        provider = st.selectbox(
            "Provider",
            options=list(PROVIDER_DISPLAY_NAMES.keys()),
            format_func=lambda x: PROVIDER_DISPLAY_NAMES[x],
            help="Select your LLM provider",
        )

        model_name = st.text_input(
            "Model Name",
            value=DEFAULT_MODELS.get(provider, ""),
            help="Model identifier (e.g., gpt-4o, claude-sonnet-4-20250514)",
        )

        api_key = st.text_input(
            "API Key",
            type="password",
            help="Your API key for the selected provider",
        )

        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.0,
            step=0.1,
            help="Lower = more deterministic, Higher = more creative",
        )

        # Azure-specific fields
        azure_endpoint = None
        if provider == "azure_openai":
            azure_endpoint = st.text_input(
                "Azure Endpoint",
                placeholder="https://your-resource.openai.azure.com/",
                help="Your Azure OpenAI endpoint URL",
            )

        st.divider()

        # --- File Upload ---
        st.header("📁 Upload Files")

        pdf_file = st.file_uploader(
            "Upload PDF",
            type=["pdf"],
            help="Upload the PDF document to process",
        )

        excel_file = None
        if mode_key == "fill":
            excel_file = st.file_uploader(
                "Upload Excel Template",
                type=["xlsx", "xls"],
                help="Upload the Excel template with column headers to fill",
            )

        st.divider()

        # --- Process Button ---
        process_clicked = st.button(
            "🚀 Process",
            type="primary",
            use_container_width=True,
            disabled=(not pdf_file or not api_key),
        )

        if not api_key:
            st.caption("⚠️ Enter API key to enable processing")
        if not pdf_file:
            st.caption("⚠️ Upload a PDF file to enable processing")
        if mode_key == "fill" and not excel_file:
            st.caption("⚠️ Upload an Excel template for Fill mode")

    return {
        "mode": mode_key,
        "provider": provider,
        "model_name": model_name,
        "api_key": api_key,
        "temperature": temperature,
        "azure_endpoint": azure_endpoint,
        "pdf_file": pdf_file,
        "excel_file": excel_file,
        "process_clicked": process_clicked,
    }
