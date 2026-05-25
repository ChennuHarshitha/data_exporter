"""Agent 2: Task Executor - Performs data extraction or filling based on the plan."""

import json
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from agents.state import AgentState


EXTRACT_SYSTEM_PROMPT = """You are a data extraction specialist. Based on the extraction plan provided, extract ALL structured data from the PDF content into a clean relational format.

Rules:
1. Extract data exactly as it appears in the document (do not infer or fabricate)
2. Use consistent formatting for dates, numbers, etc.
3. If a value is unclear or missing, use null
4. Return data as a JSON array of objects, where each object is a row

Respond ONLY with valid JSON in this format:
{
    "extracted_data": [
        {"column1": "value1", "column2": "value2", ...},
        {"column1": "value3", "column2": "value4", ...}
    ],
    "extraction_notes": "any notes about the extraction quality or issues"
}"""

FILL_SYSTEM_PROMPT = """You are a data extraction specialist. Based on the mapping plan, extract specific data from the PDF to fill an Excel template.

Rules:
1. Extract data exactly as it appears in the document
2. Match the extracted data to the correct Excel column names
3. If a value cannot be found, use null
4. If multiple values exist for a field, return them as a list
5. Use consistent formatting

Respond ONLY with valid JSON in this format:
{
    "filled_data": {
        "column_name_1": "extracted_value_1",
        "column_name_2": "extracted_value_2",
        "column_name_3": ["value1", "value2"]
    },
    "fill_notes": "any notes about data quality or missing fields"
}"""

RETRY_ADDENDUM = """

IMPORTANT: A previous extraction attempt was reviewed and found lacking. 
Reviewer feedback: {review_feedback}

Please address the reviewer's concerns and provide an improved extraction."""


def create_task_executor(llm: BaseChatModel):
    """Create the task executor agent node function.

    Args:
        llm: The language model to use for extraction

    Returns:
        A function compatible with LangGraph node signature
    """

    def task_executor(state: AgentState) -> dict[str, Any]:
        """Agent 2: Execute extraction or filling based on the plan."""
        mode = state["mode"]
        pdf_content = state["pdf_content"]
        extraction_plan = state["extraction_plan"]
        retry_count = state.get("retry_count", 0)
        review_result = state.get("review_result", "")

        # Truncate content for LLM
        max_content_length = 12000
        content_for_llm = pdf_content[:max_content_length]
        if len(pdf_content) > max_content_length:
            content_for_llm += f"\n\n[... truncated, {len(pdf_content) - max_content_length} more characters ...]"

        # Build system prompt
        if mode == "extract":
            system_prompt = EXTRACT_SYSTEM_PROMPT
        else:
            system_prompt = FILL_SYSTEM_PROMPT

        # Add retry context if this is a retry
        if retry_count > 0 and review_result:
            system_prompt += RETRY_ADDENDUM.format(review_feedback=review_result)

        if mode == "extract":
            user_message = f"""Extract structured data from this PDF based on the extraction plan.

Extraction Plan:
{extraction_plan}

PDF Content:
{content_for_llm}"""

        elif mode == "fill":
            excel_template = state.get("excel_template") or {}
            columns = excel_template.get("columns", [])

            user_message = f"""Fill the Excel template columns with data from the PDF.

Target Excel Columns: {columns}

Mapping Plan:
{extraction_plan}

PDF Content:
{content_for_llm}"""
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
            response_text = response.content

            # Parse the JSON response
            # Try to extract JSON from the response (handles markdown code blocks)
            json_str = response_text
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            parsed = json.loads(json_str.strip())

            if mode == "extract":
                extracted_data = parsed.get("extracted_data", [])
                return {
                    "extracted_data": extracted_data,
                    "retry_count": retry_count,
                    "status": "data_extracted",
                    "errors": state.get("errors", []),
                }
            else:
                filled_data = parsed.get("filled_data", {})
                return {
                    "filled_data": filled_data,
                    "retry_count": retry_count,
                    "status": "data_filled",
                    "errors": state.get("errors", []),
                }

        except json.JSONDecodeError as e:
            return {
                "extracted_data": state.get("extracted_data", []),
                "filled_data": state.get("filled_data"),
                "errors": state.get("errors", []) + [f"Task Executor JSON parse error: {str(e)}"],
                "retry_count": retry_count + 1,
                "status": "error",
            }
        except Exception as e:
            return {
                "extracted_data": state.get("extracted_data", []),
                "filled_data": state.get("filled_data"),
                "errors": state.get("errors", []) + [f"Task Executor error: {str(e)}"],
                "retry_count": retry_count + 1,
                "status": "error",
            }

    return task_executor
