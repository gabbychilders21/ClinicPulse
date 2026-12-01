
from datetime import datetime, timezone

from src.generate_data import generate_clinic_data
from src.validation import validate_data
from src.history import generate_history
from src.analytics import (
    calculate_metrics,
    identify_bottleneck,
    identify_at_risk_clinics,
)
from src.dashboard import generate_dashboard


def run_pipeline():
    print("Starting ClinicPulse pipeline...")

    as_of = datetime.now(timezone.utc).date()

    history = generate_history(as_of)

    print("Historical performance calculated.")

    df = generate_clinic_data(as_of=as_of)
    validate_data(df)

    metrics = calculate_metrics(df)
    bottleneck = identify_bottleneck(metrics)
    at_risk = identify_at_risk_clinics(df)

    print("Analytics completed.")
    print(f"Flagged {len(at_risk)} at-risk clinics.")

    output = generate_dashboard(
        metrics,
        bottleneck,
        at_risk,
        history
    )

    print(f"Dashboard published locally: {output}")
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    run_pipeline()
