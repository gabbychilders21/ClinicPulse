
from pathlib import Path
import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def calculate_metrics(df):
    """Calculate clinic onboarding and engagement metrics."""

    total = len(df)

    setup = df["setup_date"].notna()
    activated = df["first_note_date"].notna()
    active = activated & (df["notes_last_7_days"] >= 5)

    # Only include clinics that have had 14 days to activate.
    eligible = df["days_since_signup"] >= 14

    activation_days = (
        pd.to_datetime(df["first_note_date"])
        - pd.to_datetime(df["signup_date"])
    ).dt.days

    activated_within_14 = (
        eligible & activated & (activation_days <= 14)
    )

    def percentage(numerator, denominator):
        return round(100 * numerator / denominator, 1) if denominator else 0.0

    return {
        "total_clinics": total,
        "setup_completed": int(setup.sum()),
        "activated_clinics": int(activated.sum()),
        "active_clinics": int(active.sum()),
        "setup_rate": percentage(setup.sum(), total),
        "activation_rate": percentage(activated.sum(), total),
        "eligible_clinics": int(eligible.sum()),
        "activated_within_14": int(activated_within_14.sum()),
        "activation_14_day_rate": percentage(
            activated_within_14.sum(), eligible.sum()
        ),
        "active_usage_rate": percentage(active.sum(), total),
        "median_days_to_activation": (
            round(float(activation_days.median()), 1)
            if activated.any()
            else None
        ),
    }


def identify_bottleneck(metrics):
    """Identify the funnel stage with the highest drop-off."""

    stages = [
        ("Signup", metrics["total_clinics"]),
        ("Account setup", metrics["setup_completed"]),
        ("First note", metrics["activated_clinics"]),
        ("Active usage", metrics["active_clinics"]),
    ]

    transitions = []

    for i in range(len(stages) - 1):
        current_name, current_count = stages[i]
        next_name, next_count = stages[i + 1]

        lost = current_count - next_count

        dropoff = (
            round(100 * lost / current_count, 1)
            if current_count else 0.0
        )

        transitions.append({
            "stage": f"{current_name} to {next_name}",
            "clinics_lost": lost,
            "dropoff_rate": dropoff,
        })

    return max(
        transitions,
        key=lambda x: x["dropoff_rate"]
    )


def identify_at_risk_clinics(df):
    """Flag clinics requiring operational intervention."""

    flagged = []

    for _, clinic in df.iterrows():
        age = clinic["days_since_signup"]

        if age >= 7 and pd.isna(clinic["setup_date"]):
            reason = "Account setup incomplete"
            priority = "High"

        elif age >= 14 and pd.isna(clinic["first_note_date"]):
            reason = "No first note within 14 days"
            priority = "High"

        elif (
            age >= 21
            and pd.notna(clinic["first_note_date"])
            and clinic["notes_last_7_days"] == 0
        ):
            reason = "No recent product usage"
            priority = "High"

        elif (
            age >= 21
            and pd.notna(clinic["first_note_date"])
            and clinic["notes_last_7_days"] < 5
        ):
            reason = "Low product engagement"
            priority = "Medium"

        else:
            continue

        flagged.append({
            "clinic_id": clinic["clinic_id"],
            "clinic_size": clinic["clinic_size"],
            "days_since_signup": int(age),
            "reason": reason,
            "priority": priority,
        })

    result = pd.DataFrame(
        flagged,
        columns=[
            "clinic_id",
            "clinic_size",
            "days_since_signup",
            "reason",
            "priority",
        ],
    )

    return result.sort_values(
        ["priority", "days_since_signup"],
        ascending=[True, False]
    ).reset_index(drop=True)


if __name__ == "__main__":
    df = pd.read_csv(DATA_DIR / "clinics.csv")

    metrics = calculate_metrics(df)
    bottleneck = identify_bottleneck(metrics)
    at_risk = identify_at_risk_clinics(df)

    print("\n=== CLINICPULSE DAILY METRICS ===")

    for key, value in metrics.items():
        print(f"{key}: {value}")

    print("\n=== PRIMARY BOTTLENECK ===")

    for key, value in bottleneck.items():
        print(f"{key}: {value}")

    print(f"\n=== AT-RISK CLINICS: {len(at_risk)} ===")
    print(at_risk.head(10).to_string(index=False))
