import re
import pandas as pd

from config.settings import (
AGE_REF_DATE,
VALID_EMAIL_DOMAINS,
MIN_AGE,
LEN_MOBILE_NUM
)

from src.transformer import generate_membership_id

def is_over_18(dob: pd.Timestamp) -> bool:
    if pd.isna(dob):
        return False

    age = (
            AGE_REF_DATE.year
            - dob.year
            - ((AGE_REF_DATE.month, AGE_REF_DATE.day) < (dob.month, dob.day))
    )
    return age > MIN_AGE


def is_valid_mobile(mobile: str) ->bool:
    if not mobile:
        return False

    digits_only_mobile = re.sub('[^0-9]', '', mobile)
    return len(digits_only_mobile) == LEN_MOBILE_NUM and digits_only_mobile.isdigit()

def is_valid_email(email: str) -> bool:
    if not email:
        return False

    clean_email = email.strip().lower()

    if '@' not in clean_email and clean_email.startswith('@'):
        return False

    return clean_email.endswith(VALID_EMAIL_DOMAINS)

def validate_and_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:

    df = df.copy()
    has_name = (df["name"].str.strip() != "") & (df["first_name"].str.strip() != "")

    df = df[has_name].copy()

    df["above_18"] = df["_dob_dt"].apply(is_over_18)
    valid_mobile = df["mobile_no"].apply(is_valid_mobile)
    valid_email = df["email"].apply(is_valid_email)

    is_successful = df["above_18"] & valid_mobile & valid_email

    successful_df = df[is_successful].copy()
    unsuccessful_df = df[~is_successful].copy()

    col_list = successful_df.columns.tolist()

    successful_df["membership_id"] = successful_df.apply(lambda row: generate_membership_id(row["last_name"], row["birthday"]), axis=1)

    output_columns = [
        "first_name",
        "last_name",
        "birthday",
        "email",
        "mobile_no",
        "above_18",
    ]

    successful_df = successful_df[output_columns + ["membership_id"]]
    unsuccessful_df = unsuccessful_df[output_columns]

    return successful_df, unsuccessful_df


