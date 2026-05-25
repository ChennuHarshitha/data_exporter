"""LangGraph Multi-Agent Orchestration Graph.

Defines a 3-agent pipeline:
    START → input_handler → task_executor → reviewer → (conditional: END or retry task_executor)
"""

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.graph import END, START, StateGraph

from agents.state import AgentState
from agents.input_handler import create_input_handler
from agents.task_executor import create_task_executor
from agents.reviewer import create_reviewer


def should_retry(state: AgentState) -> str:
    """Conditional edge: decide whether to retry task_executor or finish.

    Returns 'task_executor' if review failed and retries remain, otherwise 'end'.
    """
    if state.get("review_approved", True):
        return "end"

    retry_count = state.get("retry_count", 0)
    if retry_count >= 2:
        return "end"

    return "task_executor"


def build_agent_graph(llm: BaseChatModel) -> Any:
    """Build and compile the multi-agent LangGraph StateGraph.

    Args:
        llm: The language model to use for all agents

    Returns:
        Compiled LangGraph that can be invoked with AgentState
    """
    # Create agent node functions
    input_handler = create_input_handler(llm)
    task_executor = create_task_executor(llm)
    reviewer = create_reviewer(llm)

    # Build the state graph
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("input_handler", input_handler)
    graph.add_node("task_executor", task_executor)
    graph.add_node("reviewer", reviewer)

    # Add edges: linear flow START → input_handler → task_executor → reviewer
    graph.add_edge(START, "input_handler")
    graph.add_edge("input_handler", "task_executor")
    graph.add_edge("task_executor", "reviewer")

    # Conditional edge from reviewer: retry or end
    graph.add_conditional_edges(
        "reviewer",
        should_retry,
        {
            "task_executor": "task_executor",
            "end": END,
        },
    )

    # Compile the graph
    compiled_graph = graph.compile()

    return compiled_graph


def run_extraction_pipeline(
    llm: BaseChatModel,
    mode: str,
    pdf_content: str,
    pdf_tables: list[dict],
    excel_template: dict | None = None,
) -> AgentState:
    """Run the full multi-agent extraction pipeline.

    Args:
        llm: Configured language model
        mode: 'extract' or 'fill'
        pdf_content: Extracted text from the PDF
        pdf_tables: Tables extracted from the PDF
        excel_template: Excel template structure (for fill mode)

    Returns:
        Final AgentState with results
    """
    graph = build_agent_graph(llm)

    # Initial state
    initial_state: AgentState = {
        "mode": mode,
        "pdf_content": pdf_content,
        "pdf_tables": pdf_tables,
        "excel_template": excel_template,
        "extraction_plan": "",
        "extracted_data": [],
        "filled_data": None,
        "review_result": "",
        "review_approved": False,
        "retry_count": 0,
        "errors": [],
        "status": "starting",
    }

    # Run the graph
    result = graph.invoke(initial_state)

    return result
