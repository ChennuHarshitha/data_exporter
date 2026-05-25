# AI Document Processor

A Streamlit application powered by **LangGraph** (v1.2.x) multi-agent orchestration for extracting structured data from PDFs and filling Excel templates.

## Features

- **Extract Data Mode**: Upload a PDF → AI extracts all structured data → Download as Excel
- **Fill Data Mode**: Upload PDF + Excel template → AI fills the template with data from the PDF
- **Multi-Model Support**: OpenAI, Anthropic, Azure OpenAI
- **Multi-Agent Pipeline** (LangGraph):
  1. **Input Handler** — Analyzes PDF structure and creates extraction plan
  2. **Task Executor** — Performs data extraction or template filling
  3. **Reviewer** — Validates output quality (with retry up to 2x)
- **Side-by-side Viewer**: View PDF and Excel results with highlighting
- **Download**: Export generated Excel files

## Architecture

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

## Quick Start

### One-command setup (recommended)

```bash
# Windows
run.bat

# Linux/macOS
chmod +x run.sh
./run.sh
```

This will create a virtual environment, install dependencies, and launch the app.

### Manual Setup

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/macOS)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run
streamlit run app.py
```

## Project Structure

```
streamlit_agent_app/
├── app.py                    # Main Streamlit entry point
├── requirements.txt          # Python dependencies
├── run.bat                   # Windows one-click launcher
├── run.sh                    # Linux/macOS one-click launcher
├── config/
│   └── llm_config.py        # LLM provider factory (OpenAI/Anthropic/Azure)
├── agents/
│   ├── state.py             # LangGraph shared state TypedDict
│   ├── graph.py             # StateGraph orchestration (3 agents + conditional retry)
│   ├── input_handler.py     # Agent 1: PDF analysis & extraction planning
│   ├── task_executor.py     # Agent 2: Data extraction / template filling
│   └── reviewer.py          # Agent 3: Quality validation
├── utils/
│   ├── pdf_parser.py        # pdfplumber-based PDF text & table extraction
│   ├── excel_handler.py     # openpyxl read/write with styled output
│   └── file_helpers.py      # Temporary file utilities
└── components/
    ├── sidebar.py           # Sidebar UI: mode, LLM config, file upload
    └── viewer.py            # PDF/Excel side-by-side viewer + download
```

## Usage

1. **Select Mode** in the sidebar (Extract Data or Fill Data)
2. **Configure LLM**: Choose provider, enter API key, select model
3. **Upload Files**: PDF (required), Excel template (Fill mode only)
4. **Click Process**: The 3-agent pipeline runs automatically
5. **View Results**: PDF and Excel displayed side-by-side with download buttons

## Requirements

- Python 3.10+
- API key for one of: OpenAI, Anthropic, or Azure OpenAI

## Tech Stack

- **Streamlit** — UI framework
- **LangGraph** v1.2.x — Multi-agent orchestration (StateGraph)
- **LangChain** — LLM abstraction layer
- **pdfplumber** — PDF text and table extraction
- **openpyxl / pandas** — Excel read/write with styling
