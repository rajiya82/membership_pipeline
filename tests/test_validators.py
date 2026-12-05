import pandas as pd

from src.validators import is_over_18, is_valid_email, is_valid_mobile, validate_and_split


def test_is_over_18_accepts_older_applicant() -> None:
    assert is_over_18(pd.Timestamp("1980-01-01")) is True


def test_is_over_18_rejects_missing_and_young_applicant() -> None:
    assert is_over_18(pd.NaT) is False
    assert is_over_18(pd.Timestamp("2010-01-01")) is False


def test_is_valid_mobile_accepts_only_eight_digits() -> None:
    assert is_valid_mobile("12345678") is True
    assert is_valid_mobile("1234-5678") is True
    assert is_valid_mobile("1234567") is False
    assert is_valid_mobile("") is False


def test_is_valid_email_accepts_allowed_domains() -> None:
    assert is_valid_email("person@example.com") is True
    assert is_valid_email("person@example.net") is True
    assert is_valid_email("person@example.org") is False


def test_validate_and_split_returns_successful_and_unsuccessful() -> None:
    dataframe = pd.DataFrame({
        "name": ["John Doe", "Jane Smith"],
        "first_name": ["John", "Jane"],
        "last_name": ["Doe", "Smith"],
        "birthday": ["19800101", "20100101"],
        "_dob_dt": [pd.Timestamp("1980-01-01"), pd.Timestamp("2010-01-01")],
        "email": ["john@example.com", "jane@example.org"],
        "mobile_no": ["12345678", "12345678"],
    })

    successful, unsuccessful = validate_and_split(dataframe)

    assert len(successful) == 1
    assert len(unsuccessful) == 1
    assert "membership_id" in successful.columns
