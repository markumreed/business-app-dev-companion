from requirements_check import unsupported


def test_flags_missing_and_unknown_sources() -> None:
    reqs = [
        {"id": "A", "source": "EP-7.2"},
        {"id": "B", "source": ""},
        {"id": "C", "source": "EP-7.2, I-9"},
    ]
    assert unsupported(reqs, {"EP-7.2"}) == [
        ("B", "no source cited"),
        ("C", "cites unknown source I-9"),
    ]
