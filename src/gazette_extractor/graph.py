"""LangGraph workflow definition."""

from langgraph.graph import END, START, StateGraph

from gazette_extractor.extraction.companies import extract_companies
from gazette_extractor.extraction.insolvency import extract_insolvency_entities
from gazette_extractor.processing.pdf_reader import extract_gazette_pages
from gazette_extractor.state import GazetteState


def extract_target_pages(state: GazetteState) -> dict:
    """LangGraph node: read the PDF and identify relevant Gazette pages."""
    return extract_gazette_pages(
        pdf_path=state["pdf_path"],
        num_columns=state.get("num_columns", 3),
    )


def build_gazette_graph():
    """Build and compile the extraction graph.

    The Companies Act regex branch and Insolvency Act LLM branch run in parallel
    after the shared PDF-reading node.
    """
    graph = StateGraph(GazetteState)
    graph.add_node("extract_pages", extract_target_pages)
    graph.add_node("extract_companies", extract_companies)
    graph.add_node("extract_insolvency", extract_insolvency_entities)

    graph.add_edge(START, "extract_pages")
    graph.add_edge("extract_pages", "extract_companies")
    graph.add_edge("extract_pages", "extract_insolvency")
    graph.add_edge("extract_companies", END)
    graph.add_edge("extract_insolvency", END)

    return graph.compile()


gazette_graph = build_gazette_graph()
