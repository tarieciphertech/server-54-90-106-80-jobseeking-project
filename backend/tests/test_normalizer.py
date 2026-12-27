from app.services.normalizer import canonicalise_url, content_fingerprint, normalise_text


def test_normalise_text_collapses_whitespace():
    assert normalise_text("  Senior   Developer\n Botswana ") == "Senior Developer Botswana"


def test_canonicalise_url_removes_tracking_query():
    assert canonicalise_url("https://www.example.com/jobs/123/?utm_source=fb") == "https://example.com/jobs/123"


def test_fingerprint_is_stable():
    first = content_fingerprint("Role", "Employer", "Gaborone", "Some text")
    second = content_fingerprint(" Role ", "Employer", "Gaborone", "Some text")
    assert first == second


def test_canonicalise_url_preserves_job_id_query():
    assert canonicalise_url("https://jobs.example/apply?id=123&utm_source=fb") == "https://jobs.example/apply?id=123"
