"""Regex-based extraction of company notices under the Companies Act."""

import re
from pathlib import Path
from typing import Any

import pandas as pd

REASONS = [
    "Intended Dissolution",
    "Acquisition of Control",
    "Revocation of License",
    "Business Transfer",
    "Dissolution",
    "Restoration",
    "Bankruptcy",
    "Insolvency",
    "Liquidation",
]
REASON_PATTERN = re.compile(
    "|".join(re.escape(reason) for reason in sorted(REASONS, key=len, reverse=True)),
    re.IGNORECASE,
)
COMPANIES_START_PATTERN = re.compile(
    r"GAZETTE NOTICE NO\.\s*\d+\s*THE COMPANIES ACT", re.IGNORECASE
)
NUMBER_PATTERN = re.compile(r"^(?:PVT|CPR|FC|CS|SOC|BN|FLP|FRGN|LLP|CLG|C\.\s?|C\s)[-/A-Z0-9]+", re.IGNORECASE)
GAZETTE_NOTICE_PATTERN = re.compile(r"GAZETTE NOTICE NO\.\s*(\d+)", re.IGNORECASE)

OUTPUT_COLUMNS = [
    "Number",
    "Cleaned Numbers",
    "Name of Company",
    "Reason for Listing",
    "Gazette Notice Number",
    "Gazette Volume No",
    "Gazette Issue date",
]


def _company_volume_number(pdf_path: str) -> str | None:
    filename = Path(pdf_path).stem
    match = re.search(r"(\d+)$", filename)
    return match.group(1) if match else None


def extract_companies(state: dict[str, Any]) -> dict[str, Any]:
    """Extract Companies Act entries using the original stateful regex approach."""
    pages_text = state.get("companies_pages_text", [])
    if not pages_text:
        return {"extracted_companies": []}

    records: list[list[str | None]] = []
    extracting = False
    current_number: str | None = None
    current_name: list[str] = []
    current_notice: str | None = None
    current_reason: str | None = None

    def save_current() -> None:
        if current_number and current_name and current_reason:
            records.append(
                [current_number, " ".join(current_name).strip(), current_notice, current_reason]
            )

    for page_text in pages_text:
        if COMPANIES_START_PATTERN.search(page_text):
            extracting = True

        if not extracting:
            continue

        for raw_line in page_text.strip().splitlines():
            line = raw_line.strip()
            if not line:
                continue

            notice_match = GAZETTE_NOTICE_PATTERN.search(line)
            if notice_match:
                save_current()
                current_notice = notice_match.group(1)
                current_number, current_name, current_reason = None, [], None

            reason_match = REASON_PATTERN.search(line)
            if reason_match:
                current_reason = reason_match.group(0).title()

            if NUMBER_PATTERN.match(line):
                save_current()
                parts = line.split()
                if parts[0].upper() in {"C.", "C"} and len(parts) > 1:
                    current_number = "C " + parts[1]
                    current_name = parts[2:]
                else:
                    current_number = parts[0]
                    current_name = parts[1:]
            elif current_number:
                current_name.extend(line.split())

        # Stop at a subsequent Gazette notice belonging to another Act.
        if (
            "GAZETTE NOTICE NO." in page_text.upper()
            and not COMPANIES_START_PATTERN.search(page_text)
        ):
            break

    save_current()
    if not records:
        return {"extracted_companies": []}

    frame = pd.DataFrame(
        records,
        columns=["Number", "Name of Company", "Gazette Notice Number", "Reason for Listing"],
    )
    frame["Name of Company"] = frame["Name of Company"].apply(
        lambda name: re.sub(r"^(.*? Limited).*", r"\1", name, flags=re.IGNORECASE)
    )
    frame["Cleaned Numbers"] = frame["Number"].apply(
        lambda value: re.sub(r"[^A-Za-z0-9]", "", str(value))
    )
    frame["Gazette Volume No"] = _company_volume_number(state["pdf_path"])
    frame["Gazette Issue date"] = state.get("date_obj")
    return {"extracted_companies": frame[OUTPUT_COLUMNS].to_dict(orient="records")}
