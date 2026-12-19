from gazette_extractor.extraction.insolvency import isolate_insolvency_section


def test_isolates_insolvency_notice_before_next_act():
    text = (
        "GAZETTE NOTICE NO. 12 THE INSOLVENCY ACT\nNotice body\n"
        "GAZETTE NOTICE NO. 13 THE COMPANIES ACT\nOther body"
    )
    result = isolate_insolvency_section(text)
    assert "Notice body" in result
    assert "Other body" not in result


def test_returns_text_when_no_header_match():
    text = "Some extracted Gazette text"
    assert isolate_insolvency_section(text) == text
