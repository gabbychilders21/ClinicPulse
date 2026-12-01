
import pandas as pd


def validate_data(df):
    """Validate clinic records before calculating metrics."""

    required_columns = {
        "clinic_id",
        "clinic_size",
        "signup_date",
        "setup_date",
        "first_note_date",
        "days_since_signup",
        "notes_last_7_days",
        "report_date",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Dataset is empty.")

    if df["clinic_id"].isna().any():
        raise ValueError("Missing clinic IDs detected.")

    if df["clinic_id"].duplicated().any():
        raise ValueError("Duplicate clinic IDs detected.")

    for column in ["days_since_signup", "notes_last_7_days"]:
        values = pd.to_numeric(df[column], errors="raise")

        if values.isna().any() or (values < 0).any():
            raise ValueError(f"Invalid values in {column}.")

        if (values % 1 != 0).any():
            raise ValueError(f"Non-integer values in {column}.")

    signup = pd.to_datetime(df["signup_date"])
    setup = pd.to_datetime(df["setup_date"])
    first_note = pd.to_datetime(df["first_note_date"])
    report = pd.to_datetime(df["report_date"])

    if signup.isna().any() or report.isna().any():
        raise ValueError("Missing required dates.")

    if (signup > report).any():
        raise ValueError("Signup occurs after report date.")

    if (setup < signup).any():
        raise ValueError("Setup occurs before signup.")

    if (setup > report).any():
        raise ValueError("Setup occurs after report date.")

    if (first_note.notna() & setup.isna()).any():
        raise ValueError("First note exists without account setup.")

    if (first_note < setup).any():
        raise ValueError("First note occurs before setup.")

    if (first_note > report).any():
        raise ValueError("First note occurs after report date.")

    expected_age = (report - signup).dt.days

    if (expected_age != df["days_since_signup"]).any():
        raise ValueError("Clinic age does not match signup date.")

    if (
        first_note.isna()
        & (df["notes_last_7_days"] > 0)
    ).any():
        raise ValueError("Note activity exists before activation.")

    print(f"Validation passed: {len(df)} clinic records.")

    return True
