from gazette_extractor.extraction.companies import extract_companies


def test_extract_companies_basic_record():
    state = {
        "pdf_path": "Kenya_Gazette_Vol_182.pdf",
        "date_obj": "12th December, 2026",
        "companies_pages_text": [
            "GAZETTE NOTICE NO. 100 THE COMPANIES ACT\n"
            "PVT-ABC123 Example Holdings Limited\n"
            "Notice of intended dissolution of the company."
        ],
    }

    result = extract_companies(state)["extracted_companies"]
    assert len(result) == 1
    assert result[0]["Number"] == "PVT-ABC123"
    assert result[0]["Name of Company"] == "Example Holdings Limited"
    assert result[0]["Gazette Notice Number"] == "100"
    assert result[0]["Gazette Volume No"] == "182"
    assert result[0]["Gazette Issue date"] == "12th December, 2026"


def test_no_companies_pages_returns_empty_list():
    assert extract_companies({"companies_pages_text": []}) == {"extracted_companies": []}
