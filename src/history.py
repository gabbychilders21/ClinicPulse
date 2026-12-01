
from datetime import timedelta
from pathlib import Path

import pandas as pd

from src.generate_data import generate_clinic_data
from src.analytics import (
    calculate_metrics,
    identify_at_risk_clinics,
)
from src.validation import validate_data


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def generate_history(as_of, days=30):
    """Reconstruct historical performance from synthetic data."""

    records = []

    for offset in range(days - 1, -1, -1):
        report_date = as_of - timedelta(days=offset)

        df = generate_clinic_data(
            as_of=report_date
        )

        validate_data(df)

        metrics = calculate_metrics(df)
        at_risk = identify_at_risk_clinics(df)

        records.append({
            "date": report_date.isoformat(),
            "total_clinics": metrics["total_clinics"],
            "activation_14_day_rate": (
                metrics["activation_14_day_rate"]
            ),
            "active_usage_rate": (
                metrics["active_usage_rate"]
            ),
            "at_risk_clinics": len(at_risk),
        })

    history = pd.DataFrame(records)

    history.to_csv(
        DATA_DIR / "history.csv",
        index=False
    )

    return history
