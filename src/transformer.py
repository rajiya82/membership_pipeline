import hashlib

import pandas as pd
from config.settings import NAME_PREFIXES, NAME_SUFFIXES
import re

def split_name(full_name: str) -> tuple[str, str]:

    if pd.isna(full_name) or not str(full_name).strip():
        return "", ""

    tokens = [re.sub(r"\.", "", part) for part in str(full_name).strip().split()]
    # print(tokens)

    while tokens and tokens[0].lower() in NAME_PREFIXES:
        tokens.pop(0)

    while tokens and tokens[-1].lower() in NAME_SUFFIXES:
        tokens.pop(-1)

    if not tokens:
        return "", ""
    elif len(tokens) == 1:
        return tokens[0], ""

    first_name = tokens[0]
    last_name = " ".join(tokens[1:])

    return first_name, last_name

def parse_dob(dob:str) -> pd.datetime:

    if pd.isna(dob) or not str(dob).strip():
        return pd.NaT

    val = str(dob).strip()

    for dtf in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            return pd.to_datetime(val, format=dtf)
        except ValueError:
            continue

    return pd.to_datetime(val, errors="coerce")

def generate_membership_id(last_name: str, dob: str) ->str:
    if not last_name or not dob:
        return ""

    clean_last_name = last_name.replace(" ", "_")
    dob_hash = hashlib.sha256(dob.encode("utf-8")).hexdigest()[:5]
    return f"{clean_last_name}_{dob_hash}"

def apply_transformation(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    column_list = df.columns.tolist()

    name_splits = df['name'].apply(split_name)
    df["first_name"] = name_splits.apply(lambda x: x[0])
    df["last_name"] = name_splits.apply(lambda x: x[1])

    df["_dob_dt"] = df["date_of_birth"].apply(parse_dob)
    df["birthday"] = df["_dob_dt"].dt.strftime("%Y%m%d").fillna("")

    return df