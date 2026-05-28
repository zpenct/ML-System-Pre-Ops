from pathlib import Path
import pandas as pd

from src.preprocessing_utils import (
    build_preprocessed_dataset,
    split_dataset,
    save_outputs,
)

RANDOM_STATE = 42

def main():
    base_dir = Path(__file__).resolve().parent
    raw_path = base_dir.parent / "phishing_email_raw" / "phishing_email_detection_2026_dataset.csv"
    output_dir = base_dir / "phishing_email_preprocessing"

    df = pd.read_csv(raw_path)
    processed_df, encoders = build_preprocessed_dataset(df)
    train_df, test_df = split_dataset(
        processed_df,
        target_col="is_phishing",
        test_size=0.2,
        random_state=RANDOM_STATE,
    )

    save_outputs(
        processed_df=processed_df,
        train_df=train_df,
        test_df=test_df,
        encoders=encoders,
        output_dir=output_dir,
        random_state=RANDOM_STATE,
    )

    print("Preprocessing completed successfully.")

if __name__ == "__main__":
    main()