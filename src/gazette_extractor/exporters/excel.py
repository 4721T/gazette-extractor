"""Excel export for extraction results."""

from pathlib import Path
from typing import Any

import pandas as pd

from gazette_extractor.extraction.companies import OUTPUT_COLUMNS

INSOLVENCY_COLUMNS = ["name", "entity_type", "gazette_notice_no", "action_or_reason"]


def export_to_excel(result: dict[str, Any], output_path: str) -> Path:
    """Write both extraction datasets to separate worksheets."""
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    companies = pd.DataFrame(result.get("extracted_companies", []), columns=OUTPUT_COLUMNS)
    insolvency = pd.DataFrame(
        result.get("insolvency_entities", []), columns=INSOLVENCY_COLUMNS
    )

    with pd.ExcelWriter(destination, engine="openpyxl") as writer:
        companies.to_excel(writer, sheet_name="Companies_Act", index=False)
        insolvency.to_excel(writer, sheet_name="Insolvency_Act", index=False)

    return destination
