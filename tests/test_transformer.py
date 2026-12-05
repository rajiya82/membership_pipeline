import pandas as pd

from src.transformer import apply_transformation, generate_membership_id, parse_dob, split_name


def test_split_name_removes_title_and_suffix() -> None:
    assert split_name("Dr John Michael Doe Jr") == ("John", "Michael Doe")


def test_split_name_handles_blank_and_single_name() -> None:
    assert split_name("  ") == ("", "")
    assert split_name("Madonna") == ("Madonna", "")


def test_parse_dob_supports_formatted_dates() -> None:
    assert parse_dob("1990-01-31") == pd.Timestamp("1990-01-31")
    assert parse_dob("31/01/1990") == pd.Timestamp("1990-01-31")


def test_parse_dob_returns_nat_for_blank_or_invalid_value() -> None:
    assert pd.isna(parse_dob(""))
    assert pd.isna(parse_dob("not-a-date"))


def test_generate_membership_id() -> None:
    membership_id = generate_membership_id("Smith Jones", "19900131")

    assert membership_id.startswith("Smith_Jones_")
    assert len(membership_id.rsplit("_", 1)[1]) == 5


def test_generate_membership_id_handles_missing_values() -> None:
    assert generate_membership_id("", "19900131") == ""
    assert generate_membership_id("Smith", "") == ""


def test_apply_transformation_adds_expected_columns() -> None:
    dataframe = pd.DataFrame({
        "name": ["Mr John Doe"],
        "date_of_birth": ["1990-01-31"],
    })

    transformed = apply_transformation(dataframe)

    assert transformed.loc[0, "first_name"] == "John"
    assert transformed.loc[0, "last_name"] == "Doe"
    assert transformed.loc[0, "birthday"] == "19900131"
