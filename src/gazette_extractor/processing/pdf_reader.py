"""PDF text extraction helpers."""

import re
from pathlib import Path

import fitz

DATE_PATTERN = re.compile(r"\b\d{1,2}(?:st|nd|rd|th)?\s+[A-Z][a-z]+,\s+\d{4}\b")


def extract_multicolumn_text(page: fitz.Page, num_columns: int = 3) -> str:
    """Read text blocks column-by-column, from left to right and top to bottom."""
    if num_columns < 1:
        raise ValueError("num_columns must be at least 1")

    column_width = page.rect.width / num_columns
    blocks = page.get_text("blocks", sort=True)
    text_blocks = [block for block in blocks if block[6] == 0 and block[4].strip()]
    text_blocks.sort(key=lambda block: (int(block[0] // column_width), block[1]))
    return "\n".join(block[4].strip() for block in text_blocks)


def extract_gazette_pages(pdf_path: str, num_columns: int = 3) -> dict[str, object]:
    """Extract issue date and pages containing the two target Acts."""
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")

    issue_date = None
    companies_pages: list[str] = []
    insolvency_pages: list[str] = []

    with fitz.open(path) as document:
        for page in document:
            page_text = extract_multicolumn_text(page, num_columns=num_columns)
            if issue_date is None:
                date_match = DATE_PATTERN.search(page_text)
                if date_match:
                    issue_date = date_match.group(0)

            upper_text = page_text.upper()
            if "COMPANIES ACT" in upper_text:
                companies_pages.append(page_text)
            if "INSOLVENCY ACT" in upper_text:
                insolvency_pages.append(page_text)

    return {
        "date_obj": issue_date,
        "companies_pages_text": companies_pages,
        "insolvency_pages_text": insolvency_pages,
    }
