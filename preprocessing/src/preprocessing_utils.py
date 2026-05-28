from __future__ import annotations

from pathlib import Path
import json
import re
from typing import Dict, List, Tuple

import pandas as pd
from sklearn.model_selection import train_test_split


REQUIRED_COLUMNS = [
    "email_id",
    "sender_email",
    "subject",
    "has_link",
    "has_attachment",
    "urgency_score",
    "spelling_errors",
    "email_length_words",
    "is_phishing",
]

PHISHING_KEYWORDS = [
    "urgent",
    "verify",
    "verification",
    "suspend",
    "suspended",
    "password",
    "login",
    "reward",
    "account",
    "security",
]


def validate_columns(df: pd.DataFrame, required_columns: List[str] | None = None) -> None:
    required = required_columns or REQUIRED_COLUMNS
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [col.strip().lower() for col in df.columns]
    return df


def extract_domain(email: str) -> str:
    if pd.isna(email):
        return "unknown"
    email = str(email).strip().lower()
    if "@" not in email:
        return "unknown"
    return email.split("@")[-1]


def clean_subject(text: str) -> str:
    if pd.isna(text):
        return ""
    text = str(text).lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def add_subject_keyword_features(
    df: pd.DataFrame, keywords: List[str] | None = None
) -> pd.DataFrame:
    df = df.copy()
    keywords = keywords or PHISHING_KEYWORDS

    for keyword in keywords:
        df[f"kw_{keyword}"] = df["subject_clean"].str.contains(
            rf"\b{re.escape(keyword)}\b", regex=True
        ).astype(int)

    return df


def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["sender_domain"] = df["sender_email"].apply(extract_domain)
    df["subject_clean"] = df["subject"].apply(clean_subject)

    df["subject_length_chars"] = df["subject_clean"].str.len()
    df["subject_word_count"] = df["subject_clean"].str.split().str.len()

    df = add_subject_keyword_features(df)

    domain_counts = df["sender_domain"].value_counts()
    subject_counts = df["subject_clean"].value_counts()

    df["domain_freq"] = df["sender_domain"].map(domain_counts).fillna(0).astype(int)
    df["subject_freq"] = df["subject_clean"].map(subject_counts).fillna(0).astype(int)

    df["is_short_email"] = (df["email_length_words"] < 50).astype(int)
    df["is_high_urgency"] = (df["urgency_score"] >= 7).astype(int)
    df["has_many_typos"] = (df["spelling_errors"] >= 5).astype(int)

    return df


def encode_categorical_features(
    df: pd.DataFrame,
) -> Tuple[pd.DataFrame, Dict[str, Dict[str, int]]]:
    df = df.copy()
    encoders: Dict[str, Dict[str, int]] = {}

    categorical_columns = ["sender_domain"]

    for col in categorical_columns:
        unique_values = sorted(df[col].astype(str).unique())
        mapping = {value: idx for idx, value in enumerate(unique_values)}
        df[f"{col}_encoded"] = df[col].astype(str).map(mapping).astype(int)
        encoders[col] = mapping

    return df, encoders


def drop_unused_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    columns_to_drop = [
        "email_id",
        "sender_email",
        "subject",
        "subject_clean",
        "sender_domain",
    ]
    return df.drop(columns=columns_to_drop, errors="ignore")


def build_preprocessed_dataset(
    df: pd.DataFrame,
) -> Tuple[pd.DataFrame, Dict[str, Dict[str, int]]]:
    df = standardize_column_names(df)
    validate_columns(df)
    df = add_engineered_features(df)
    df, encoders = encode_categorical_features(df)
    df = drop_unused_columns(df)
    return df, encoders


def split_dataset(
    df: pd.DataFrame,
    target_col: str = "is_phishing",
    test_size: float = 0.2,
    random_state: int = 42,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=random_state,
        stratify=df[target_col],
    )
    return train_df, test_df


def save_outputs(
    processed_df: pd.DataFrame,
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    encoders: Dict[str, Dict[str, int]],
    output_dir: str | Path,
    random_state: int = 42,
) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    processed_df.to_csv(output_dir / "phishing_email_processed.csv", index=False)
    train_df.to_csv(output_dir / "train.csv", index=False)
    test_df.to_csv(output_dir / "test.csv", index=False)

    with open(output_dir / "encoders.json", "w", encoding="utf-8") as f:
        json.dump(encoders, f, indent=2)

    metadata = {
        "processed_shape": list(processed_df.shape),
        "train_shape": list(train_df.shape),
        "test_shape": list(test_df.shape),
        "columns": processed_df.columns.tolist(),
        "target_column": "is_phishing",
        "random_state": random_state,
    }

    with open(output_dir / "preprocessing_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)