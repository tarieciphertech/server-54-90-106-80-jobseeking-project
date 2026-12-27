from app.services.job_extractor import extract_job


def test_extracts_botswana_vacancy():
    result = extract_job("Software Developer", "We are hiring in Gaborone, Botswana. Full-time role.", "https://example.com/jobs/1")
    assert result is not None
    assert result["location"] == "Gaborone"
    assert result["category"] == "Technology"


def test_ignores_non_botswana_vacancy():
    assert extract_job("Sales Manager", "Role based in London, United Kingdom.", "https://example.com/jobs/2") is None


def test_flags_upfront_application_fee():
    result = extract_job("Office Assistant Botswana", "Pay an application fee to apply in Gaborone.", "https://example.com/jobs/3")
    assert result["risk_level"] == "elevated"


def test_recognises_tlokweng_and_orapa():
    assert extract_job("Accounts Clerk", "Position based in Tlokweng, Botswana.", "https://example.com/1")["location"] == "Tlokweng"
    assert extract_job("Operator", "Mining role in Orapa, Botswana.", "https://example.com/2")["location"] == "Orapa"
