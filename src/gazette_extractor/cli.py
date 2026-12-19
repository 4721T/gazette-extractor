"""Command-line entry point."""

import argparse
import logging
from pathlib import Path

from gazette_extractor.config import settings
from gazette_extractor.exporters.excel import export_to_excel
from gazette_extractor.graph import gazette_graph


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract Companies Act and Insolvency Act notices from a Kenya Gazette PDF."
    )
    parser.add_argument("pdf", help="Path to the source Gazette PDF")
    parser.add_argument(
        "-o", "--output", default="outputs/gazette_extracted.xlsx",
        help="Excel output path (default: outputs/gazette_extracted.xlsx)",
    )
    parser.add_argument(
        "--columns", type=int, default=settings.pdf_num_columns,
        help=f"Number of PDF text columns (default: {settings.pdf_num_columns})",
    )
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    pdf_path = Path(args.pdf)
    if not pdf_path.is_file():
        raise SystemExit(f"Input PDF does not exist: {pdf_path}")
    if args.columns < 1:
        raise SystemExit("--columns must be at least 1")

    logging.info("Starting extraction for %s", pdf_path)
    result = gazette_graph.invoke({"pdf_path": str(pdf_path), "num_columns": args.columns})
    output_path = export_to_excel(result, args.output)

    logging.info("Companies Act records: %d", len(result.get("extracted_companies", [])))
    logging.info("Insolvency Act records: %d", len(result.get("insolvency_entities", [])))
    logging.info("Excel report saved to %s", output_path.resolve())


if __name__ == "__main__":
    main()
