"""Agent 3: Reviewer - Validates extracted/filled data quality and completeness."""

import json
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from agents.state import AgentState


REVIEW_SYSTEM_PROMPT = """You are a quality assurance reviewer for data extraction tasks. Your job is to validate the extracted data against the original PDF content.

Check for:
1. COMPLETENESS: Was all available data extracted? Are there obvious missing fields?
2. ACCURACY: Does the extracted data match what's in the PDF? Any obvious errors?
3. FORMAT: Is the data properly formatted? Dates, numbers, names consistent?
4. STRUCTURE: Is the data well-organized for Excel output?

Respond ONLY with valid JSON:
{
    "approved": true/false,
    "quality_score": 1-10,
    "issues": ["list of specific issues found"],
    "suggestions": ["list of improvements needed"],
    "summary": "brief overall assessment"
}

IMPORTANT: Only reject (approved: false) if there are SIGNIFICANT issues. Minor formatting differences are acceptable. If the extraction is reasonable given the source material, approve it."""


def create_reviewer(llm: BaseChatModel):
    """Create the reviewer agent node function.

    Args:
        llm: The language model to use for review

    Returns:
        A function compatible with LangGraph node signature
    """

    def reviewer(state: AgentState) -> dict[str, Any]:
        """Agent 3: Review and validate the extracted/filled data."""
        mode = state["mode"]
        pdf_content = state["pdf_content"]
        extracted_data = state.get("extracted_data", [])
        filled_data = state.get("filled_data")
        extraction_plan = state.get("extraction_plan", "")
        retry_count = state.get("retry_count", 0)

        # If there was an error in previous step, auto-approve to avoid infinite loops
        if state.get("status") == "error":
            return {
                "review_result": "Skipped review due to upstream error.",
                "review_approved": True,
                "status": "review_complete",
            }

        # Truncate content for review
        max_content_length = 6000
        content_preview = pdf_content[:max_content_length]

        if mode == "extract":
            data_to_review = json.dumps(extracted_data[:20], default=str, indent=2)
            data_summary = f"Extracted {len(extracted_data)} rows of data."
        else:
            data_to_review = json.dumps(filled_data, default=str, indent=2) if filled_data else "No data filled"
            data_summary = f"Filled data for template columns."

        user_message = f"""Review the following data extraction results.

Mode: {mode}
{data_summary}

Extraction Plan:
{extraction_plan[:2000]}

Original PDF Content (preview):
{content_preview}

Extracted/Filled Data:
{data_to_review}

Provide your quality assessment."""

        try:
            messages = [
                SystemMessage(content=REVIEW_SYSTEM_PROMPT),
                HumanMessage(content=user_message),
            ]

            response = llm.invoke(messages)
            response_text = response.content

            # Parse JSON response
            json_str = response_text
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            parsed = json.loads(json_str.strip())

            approved = parsed.get("approved", True)
            review_summary = parsed.get("summary", "Review complete")
            issues = parsed.get("issues", [])
            suggestions = parsed.get("suggestions", [])

            # Build review result string
            review_result = f"Score: {parsed.get('quality_score', 'N/A')}/10\n"
            review_result += f"Summary: {review_summary}\n"
            if issues:
                review_result += f"Issues: {'; '.join(issues)}\n"
            if suggestions:
                review_result += f"Suggestions: {'; '.join(suggestions)}\n"

            # Force approve if max retries reached
            if retry_count >= 2:
                approved = True
                review_result += "\n[Auto-approved: max retry limit reached]"

            return {
                "review_result": review_result,
                "review_approved": approved,
                "retry_count": retry_count + (0 if approved else 1),
                "status": "review_complete" if approved else "needs_retry",
                "errors": state.get("errors", []),
            }

        except Exception as e:
            # On review error, approve to avoid blocking
            return {
                "review_result": f"Review error (auto-approved): {str(e)}",
                "review_approved": True,
                "status": "review_complete",
                "errors": state.get("errors", []) + [f"Reviewer error: {str(e)}"],
            }

    return reviewer
