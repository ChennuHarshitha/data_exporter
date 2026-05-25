"""
Streamlit Multi-Agent PDF/Excel Processing App
================================================
A Streamlit application powered by LangGraph multi-agent orchestration
for extracting structured data from PDFs and filling Excel templates.

Agents:
    1. Input Handler - Analyzes PDF structure and creates extraction plan
    2. Task Executor - Performs data extraction or template filling
    3. Reviewer - Validates output quality (with retry capability)

Run:
    streamlit run app.py
"""

import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st

from components.sidebar import render_sidebar
from components.viewer import render_results_view
from config.llm_config import get_llm
from utils.pdf_parser import extract_pdf_text, extract_pdf_tables
from utils.excel_handler import read_excel_template, write_excel, fill_excel_template
from agents.graph import run_extraction_pipeline


# --- Page Configuration ---
st.set_page_config(
    page_title="AI Document Processor",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Main Title ---
st.title("🤖 AI Document Processor")
st.caption("Multi-Agent LangGraph Pipeline for PDF Data Extraction & Excel Filling")

# --- Render Sidebar ---
sidebar_config = render_sidebar()

# --- Main Content Area ---
if sidebar_config["process_clicked"]:
    # Validate inputs
    errors = []

    if not sidebar_config["pdf_file"]:
        errors.append("Please upload a PDF file.")

    if not sidebar_config["api_key"]:
        errors.append("Please enter your API key.")

    if sidebar_config["mode"] == "fill" and not sidebar_config["excel_file"]:
        errors.append("Please upload an Excel template for Fill mode.")

    if sidebar_config["provider"] == "azure_openai" and not sidebar_config["azure_endpoint"]:
        errors.append("Please enter the Azure endpoint URL.")

    if errors:
        for error in errors:
            st.error(error)
    else:
        # --- Run the Pipeline ---
        try:
            # Initialize LLM
            llm_kwargs = {"temperature": sidebar_config["temperature"]}
            if sidebar_config["azure_endpoint"]:
                llm_kwargs["azure_endpoint"] = sidebar_config["azure_endpoint"]

            llm = get_llm(
                provider=sidebar_config["provider"],
                model_name=sidebar_config["model_name"],
                api_key=sidebar_config["api_key"],
                **llm_kwargs,
            )

            # Status container for progress tracking
            status_container = st.status("🚀 Processing...", expanded=True)

            with status_container:
                # Step 1: Parse PDF
                st.write("📄 Parsing PDF document...")
                pdf_bytes = sidebar_config["pdf_file"].getvalue()
                pdf_content = extract_pdf_text(pdf_bytes)
                pdf_tables_raw = extract_pdf_tables(pdf_bytes)

                # Convert tables to list of dicts for state
                pdf_tables = [df.to_dict(orient="records") for df in pdf_tables_raw]

                st.write(f"✅ PDF parsed: {len(pdf_content)} characters, {len(pdf_tables)} tables found")

                # Step 2: Parse Excel template (if fill mode)
                excel_template = None
                if sidebar_config["mode"] == "fill" and sidebar_config["excel_file"]:
                    st.write("📊 Reading Excel template...")
                    excel_bytes = sidebar_config["excel_file"].getvalue()
                    excel_template = read_excel_template(excel_bytes)
                    st.write(f"✅ Template loaded: {len(excel_template['columns'])} columns")

                # Step 3: Run multi-agent pipeline
                st.write("🤖 Running multi-agent pipeline...")
                st.write("  → Agent 1: Input Handler (analyzing document)...")
                st.write("  → Agent 2: Task Executor (extracting data)...")
                st.write("  → Agent 3: Reviewer (validating results)...")

                result = run_extraction_pipeline(
                    llm=llm,
                    mode=sidebar_config["mode"],
                    pdf_content=pdf_content,
                    pdf_tables=pdf_tables,
                    excel_template=excel_template,
                )

                # Check for errors
                if result.get("errors"):
                    for err in result["errors"]:
                        st.warning(f"⚠️ {err}")

                st.write(f"✅ Pipeline complete! Status: {result.get('status', 'done')}")

            # --- Generate Output Excel ---
            excel_output = None
            excel_filename = "output.xlsx"
            highlight_columns = None

            if sidebar_config["mode"] == "extract":
                # Generate Excel from extracted data
                extracted_data = result.get("extracted_data", [])
                if extracted_data:
                    excel_output = write_excel(extracted_data)
                    excel_filename = "extracted_data.xlsx"
                    st.success(f"✅ Extracted {len(extracted_data)} rows of structured data!")
                else:
                    st.warning("No structured data was extracted. Check the PDF content and try again.")

            elif sidebar_config["mode"] == "fill":
                # Fill the Excel template
                filled_data = result.get("filled_data")
                if filled_data and sidebar_config["excel_file"]:
                    excel_bytes = sidebar_config["excel_file"].getvalue()
                    excel_output = fill_excel_template(excel_bytes, filled_data)
                    excel_filename = "filled_template.xlsx"
                    highlight_columns = list(filled_data.keys())
                    st.success(f"✅ Template filled with {len(filled_data)} fields!")
                else:
                    st.warning("No data was filled. Check the PDF content and template columns.")

            # --- Display Results ---
            if excel_output:
                st.divider()
                st.header("📋 Results")

                render_results_view(
                    pdf_file=sidebar_config["pdf_file"],
                    excel_data=excel_output,
                    excel_filename=excel_filename,
                    highlight_columns=highlight_columns,
                    review_result=result.get("review_result", ""),
                )

                # --- Agent Trace (for transparency) ---
                with st.expander("🔬 Agent Pipeline Details", expanded=False):
                    st.subheader("Extraction Plan (Agent 1)")
                    st.code(result.get("extraction_plan", "N/A"), language="json")

                    st.subheader("Review Result (Agent 3)")
                    st.text(result.get("review_result", "N/A"))

                    st.subheader("Pipeline State")
                    st.json({
                        "mode": result.get("mode"),
                        "status": result.get("status"),
                        "retry_count": result.get("retry_count"),
                        "review_approved": result.get("review_approved"),
                        "errors": result.get("errors"),
                        "data_rows": len(result.get("extracted_data", [])),
                        "filled_fields": len(result.get("filled_data", {}) or {}),
                    })

        except ValueError as e:
            st.error(f"Configuration Error: {e}")
        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.exception(e)

else:
    # --- Welcome / Instructions ---
    st.markdown("""
    ## How to Use

    ### 1️⃣ Select Mode (Left Sidebar)
    - **Extract Data**: Upload a PDF → AI extracts all structured data → Download as Excel
    - **Fill Data**: Upload a PDF + Excel template → AI fills the template with data from the PDF

    ### 2️⃣ Configure LLM
    - Choose your provider (OpenAI, Anthropic, or Azure OpenAI)
    - Enter your API key and model name

    ### 3️⃣ Upload Files
    - Upload your PDF document
    - (Fill mode only) Upload your Excel template with column headers

    ### 4️⃣ Click Process
    - The multi-agent pipeline will:
      1. **Agent 1 (Input Handler)**: Analyze the PDF and plan the extraction
      2. **Agent 2 (Task Executor)**: Extract or fill the data
      3. **Agent 3 (Reviewer)**: Validate the output quality

    ### 5️⃣ View & Download Results
    - View the PDF and Excel side-by-side
    - Download the generated Excel file

    ---

    ### Architecture

    ```
    ┌─────────────┐     ┌────────────────┐     ┌──────────┐
    │   Input     │────▶│  Task          │────▶│ Reviewer │
    │   Handler   │     │  Executor      │     │          │
    │  (Agent 1)  │     │  (Agent 2)     │     │(Agent 3) │
    └─────────────┘     └────────────────┘     └──────────┘
                              ▲                       │
                              │    Retry (max 2)      │
                              └───────────────────────┘
    ```

    Built with **LangGraph** (v1.2.x) multi-agent orchestration.
    """)
