"""Loading, cleaning and filtering. Works with any CSV placed in data/."""
from pathlib import Path
import numpy as np
import pandas as pd

def load_raw():
    files = sorted(Path(__file__).parent.joinpath("data").glob("*.csv"))
    if not files:
        raise FileNotFoundError("Put a CSV file in the data/ folder.")
    return pd.read_csv(files[0])

def clean(raw):
    df = raw.drop_duplicates().copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    for c in df.select_dtypes(exclude=[np.number, "datetime"]):
        df[c] = df[c].astype("string").str.strip().replace(["NULL", "Undefined", ""], pd.NA)

    # Cricket data: real dates, one spelling per margin type, numbers out of text
    if "match_date" in df:
        df["match_date"] = pd.to_datetime(df["match_date"].str.replace(r"-\d+(?=,)", "", regex=True),
                                          format="mixed", errors="coerce")  # two-day matches: first day
    if "margin_type" in df:
        df["margin_type"] = df["margin_type"].str.lower().str.rstrip("s") + "s"
    if "ball_remaining" in df:
        df["ball_remaining"] = pd.to_numeric(df["ball_remaining"].str.extract(r"(\d+)")[0])
    if {"score_team1", "score_team2"} <= set(df.columns):
        df["total_runs"] = df["score_team1"] + df["score_team2"]
    if {"toss", "winner"} <= set(df.columns):
        df["toss_winner_won"] = np.where(df["toss"] == df["winner"], "Yes", "No")

    for c in df.columns:
        if "date" in c and not pd.api.types.is_numeric_dtype(df[c]):
            df[c] = pd.to_datetime(df[c], errors="coerce")
        elif pd.api.types.is_numeric_dtype(df[c]):
            continue  # keep blanks: a margin or balls left may not apply
        else:
            df[c] = df[c].fillna("Unknown").astype(str)
    return df.reset_index(drop=True)

def column_types(df):
    num = df.select_dtypes(include=np.number).columns.tolist()
    date = df.select_dtypes(include="datetime").columns.tolist()
    cat = [c for c in df.columns if c not in num + date]
    return num, cat, date

def apply_filters(df, date_col=None, dates=None, selections=None,
                  num_col=None, num_range=None, search=""):
    mask = pd.Series(True, index=df.index)
    if date_col and dates and len(dates) == 2:
        mask &= df[date_col].dt.date.between(*dates)
    for col, values in (selections or []):
        if values:
            mask &= df[col].isin(values)
    if num_col and num_range:
        mask &= df[num_col].between(*num_range)
    if search:
        hit = pd.Series(False, index=df.index)
        for c in column_types(df)[1]:
            hit |= df[c].str.contains(search, case=False, regex=False)
        mask &= hit
    return df[mask]
