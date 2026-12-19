"""Shared state passed between LangGraph nodes."""

from typing import Any, Optional, TypedDict


class GazetteState(TypedDict, total=False):
    pdf_path: str
    num_columns: int
    date_obj: Optional[str]
    companies_pages_text: list[str]
    insolvency_pages_text: list[str]
    extracted_companies: list[dict[str, Any]]
    insolvency_entities: list[dict[str, Any]]
