"""Agent 1: Input Handler - Analyzes PDF content and creates an extraction plan."""

import json
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from agents.state import AgentState


EXTRACT_MODE_SYSTEM_PROMPT = """You are a document analysis expert. Your job is to analyze PDF content and identify ALL structured data that can be extracted into a relational Excel format.

Analyze the document and create a detailed extraction plan. Identify:
1. Entities (people, organizations, dates, amounts, IDs, etc.)
2. Relationships between entities
3. Tables or tabular data
4. Key-value pairs (like form fields)
5. Any repeating patterns that could form rows in a spreadsheet

Respond in JSON format:
{
    "document_type": "description of document type",
    "entities_found": ["list of entity types found"],
    "extraction_schema": {
        "sheet_name": "suggested sheet name",
        "columns": ["column1", "column2", ...],
        "description": "what each row represents"
    },
    "additional_sheets": [
        {
            "sheet_name": "name",
            "columns": ["col1", "col2"],
            "description": "what this sheet contains"
        }
    ],
    "notes": "any important observations about the document"
}"""

FILL_MODE_SYSTEM_PROMPT = """You are a document analysis expert. You have a PDF document and an Excel template with specific columns that need to be filled.

Your job is to:
1. Understand what data each Excel column requires
2. Identify where that data exists in the PDF content
3. Create a mapping plan between PDF content and Excel columns

Respond in JSON format:
{
    "column_mappings": [
        {
            "column_name": "the Excel column header",
            "data_location": "where in the PDF this data can be found",
            "extraction_method": "how to extract it (direct text, pattern matching, inference)",
            "confidence": "high/medium/low"
        }
    ],
    "unmappable_columns": ["columns that cannot be filled from this PDF"],
    "notes": "any observations or concerns"
}"""


def create_input_handler(llm: BaseChatModel):
    """Create the input handler agent node function.

    Args:
        llm: The language model to use for analysis

    Returns:
        A function compatible with LangGraph node signature
    """

    def input_handler(state: AgentState) -> dict[str, Any]:
        """Agent 1: Analyze input and create extraction plan."""
        mode = state["mode"]
        pdf_content = state["pdf_content"]
        pdf_tables = state["pdf_tables"]

        # Truncate content if too long (token limits)
        max_content_length = 12000
        content_for_llm = pdf_content[:max_content_length]
        if len(pdf_content) > max_content_length:
            content_for_llm += f"\n\n[... truncated, {len(pdf_content) - max_content_length} more characters ...]"

        # Add table info if available
        table_info = ""
        if pdf_tables:
            table_info = f"\n\nTables found in PDF ({len(pdf_tables)} tables):\n"
            for i, table in enumerate(pdf_tables[:3]):
                table_info += f"\nTable {i+1} columns: {list(table.keys()) if table else 'empty'}\n"
                # Show first few rows
                if isinstance(table, dict):
                    table_info += f"Sample: {json.dumps(table, default=str)[:500]}\n"

        if mode == "extract":
            system_prompt = EXTRACT_MODE_SYSTEM_PROMPT
            user_message = f"""Analyze this PDF document and create an extraction plan for converting its content into structured Excel data.

PDF Content:
{content_for_llm}
{table_info}"""

        elif mode == "fill":
            excel_template = state.get("excel_template") or {}
            columns = excel_template.get("columns", [])
            existing_data = excel_template.get("data", [])

            system_prompt = FILL_MODE_SYSTEM_PROMPT
            user_message = f"""Analyze this PDF document and map its content to the following Excel template columns.

Excel Template Columns: {columns}
Existing data in template (sample): {json.dumps(existing_data[:3], default=str) if existing_data else 'None'}

PDF Content:
{content_for_llm}
{table_info}"""
        else:
            return {
                "errors": state.get("errors", []) + [f"Unknown mode: {mode}"],
                "status": "error",
            }

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_message),
            ]

            response = llm.invoke(messages)
            extraction_plan = response.content

            return {
                "extraction_plan": extraction_plan,
                "status": "input_analyzed",
                "errors": state.get("errors", []),
            }

        except Exception as e:
            return {
                "extraction_plan": "",
                "errors": state.get("errors", []) + [f"Input Handler error: {str(e)}"],
                "status": "error",
            }

    return input_handler
