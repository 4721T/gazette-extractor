# Kenya Gazette Extractor

A modular Python project that uses **LangGraph** to extract structured information from Kenya Gazette PDF notices under:

- **The Companies Act** — regex-based extraction of company registration numbers, company names, listing reasons, Gazette notice numbers, volume numbers and issue dates.
- **The Insolvency Act** — local LLM extraction of companies or individuals and the insolvency action stated in the notice, using Ollama and Pydantic structured output.

The two Act-specific extraction branches run independently after the PDF-reading node and are combined into one Excel workbook.

> **Important:** This is an extraction aid, not a legal verification system. Review extracted records against the source Gazette before using them for decisions or downstream compliance processes. OCR is not currently included; scanned/image-only PDFs may require a separate OCR stage.

## 1. Architecture

```mermaid
flowchart TD
    A([Start]) --> B[Extract PDF text and issue date]
    B --> C[Identify Companies Act pages]
    B --> D[Identify Insolvency Act pages]
    C --> E[Companies Act regex extraction]
    D --> F[Insolvency Act section isolation]
    F --> G[Ollama LLM + Pydantic structured output]
    E --> H([Results])
    G --> H
    H --> I[Export Excel workbook]
```

### Project structure

```text
kenya-gazette-extractor/
├── data/                         # Optional local input PDFs (not committed)
├── outputs/                      # Generated Excel workbooks (not committed)
├── src/
│   └── gazette_extractor/
│       ├── extraction/
│       │   ├── companies.py       # Companies Act regex extraction
│       │   └── insolvency.py      # Insolvency Act LLM extraction
│       ├── exporters/
│       │   └── excel.py           # Excel report generation
│       ├── processing/
│       │   └── pdf_reader.py      # PDF and multi-column text extraction
│       ├── cli.py                 # Command-line interface
│       ├── config.py              # Environment-based configuration
│       ├── graph.py               # LangGraph orchestration
│       ├── schemas.py             # Pydantic output schemas
│       └── state.py               # Shared graph state
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## 2. Requirements

- Python 3.10 or later
- [Ollama](https://ollama.com/) installed and running locally
- A model available in Ollama that supports structured output through the installed LangChain/Ollama integration (the default is `qwen3.5:4b`)

Pull the configured model:

```bash
ollama pull qwen3.5:4b
```

Start the Ollama service if it is not already running:

```bash
ollama serve
```

The default Ollama endpoint is `http://127.0.0.1:11434`.

## 3. Installation

Clone the repository and move into its directory:

```bash
git clone https://github.com/YOUR-USERNAME/kenya-gazette-extractor.git
cd kenya-gazette-extractor
```

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Create your local environment file:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux:**

```bash
cp .env.example .env
```

Adjust `.env` if your Ollama endpoint or model differs from the defaults.

## 4. Run the extractor

```bash
python -m gazette_extractor.cli "data/Kenya Gazette Vol CXXVIII No 182.pdf"
```

Choose a different output location:

```bash
python -m gazette_extractor.cli "data/gazette.pdf" --output "outputs/december_gazette.xlsx"
```

If the PDF uses a different number of columns:

```bash
python -m gazette_extractor.cli "data/gazette.pdf" --columns 2
```

After successful execution, the Excel workbook contains:

- `Companies_Act`
- `Insolvency_Act`

You can also use the installed command:

```bash
gazette-extractor "data/gazette.pdf" --output "outputs/gazette_extracted.xlsx"
```

## 5. Configuration

Configuration is read from `.env` or the process environment.

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `qwen3.5:4b` | Local model used for Insolvency Act extraction |
| `OLLAMA_TEMPERATURE` | `0` | Model temperature |
| `OLLAMA_NUM_CTX` | `8192` | Model context window setting |
| `PDF_NUM_COLUMNS` | `3` | Default number of PDF text columns |

## 6. How the LangGraph workflow works

1. `extract_pages` opens the PDF, extracts text in column order, identifies the issue date and selects pages containing the target Acts.
2. `extract_companies` processes Companies Act pages using registration-number, notice-number and listing-reason patterns.
3. `extract_insolvency` isolates the relevant Insolvency Act notice and sends the text to the local Ollama model. The response is validated against `InsolvencyExtractionResult`.
4. The two extraction branches complete independently. Their results are returned in the final graph state.
5. The CLI passes the result to the Excel exporter.

The LLM is initialized lazily inside the insolvency extraction function. This means importing the package or running tests for the regex extractor does not require an active Ollama server.

## 7. Run tests

```bash
pytest -v
```

## 8. Current limitations and next improvements

- **Scanned PDFs:** PyMuPDF text extraction does not perform OCR. Add an OCR preprocessing node for image-only Gazette pages.
- **Layout complexity:** Multi-column ordering is heuristic. Validate it against different Gazette layouts and page templates.
- **Companies Act parsing:** Regex extraction depends on the Gazette's wording and registration-number formats. Add representative fixtures and edge-case tests as more notices are encountered.
- **Insolvency extraction:** LLM output should be checked against the notice. Consider adding source snippets/page references and a human-review status to each extracted record.
- **Observability:** Add structured logging, per-node timing and extraction metrics.
- **Persistence:** Add a database or checkpoint store if the workflow needs resumability, audit history or batch processing.

## 9. Publishing to GitHub

Before publishing:

1. Add representative, non-confidential sample PDFs only if you have permission to redistribute them. Otherwise keep PDFs local in `data/`.
2. Run the tests and validate output against several Gazette issues manually.
3. Confirm `.env`, PDFs and generated Excel files are not staged.
4. Replace the repository URL and author details with your own.

```bash
git init
git add .
git status
git commit -m "Initial LangGraph Gazette extraction project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/kenya-gazette-extractor.git
git push -u origin main
```

## 10. Responsible use

Gazette notices can contain personal and commercially sensitive information. Keep source documents and generated extracts in approved storage, avoid committing real customer or confidential data, and apply your organization's data-handling requirements. The local Ollama setup keeps model inference on the configured local server, but PDF files and generated workbooks still need appropriate access controls.

## License

MIT. See [LICENSE](LICENSE).
