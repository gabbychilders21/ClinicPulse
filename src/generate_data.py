
import random
from datetime import date, timedelta, timezone, datetime
from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SIMULATION_START = date(2026, 8, 1)


def generate_clinic_data(as_of=None, num_clinics=120):
    """Simulate a consistent clinic population over time."""

    as_of = as_of or datetime.now(timezone.utc).date()
    clinics = []

    for i in range(1, num_clinics + 1):
        rng = random.Random(i * 42)

        signup_date = SIMULATION_START + timedelta(
            days=rng.randint(0, 120)
        )

        if signup_date > as_of:
            continue

        clinic_size = rng.choice(
            ["Small", "Medium", "Large"]
        )

        setup_delay = rng.randint(1, 10)
        note_delay = setup_delay + rng.randint(1, 14)

        setup_date = (
            signup_date + timedelta(days=setup_delay)
            if rng.random() < 0.92
            else None
        )

        first_note_date = (
            signup_date + timedelta(days=note_delay)
            if setup_date and rng.random() < 0.82
            else None
        )

        if setup_date and setup_date > as_of:
            setup_date = None

        if (
            not setup_date
            or (first_note_date and first_note_date > as_of)
        ):
            first_note_date = None

        days_since_signup = (as_of - signup_date).days

        engagement = rng.random()

        daily_capacity = {
            "Small": 3,
            "Medium": 6,
            "Large": 10,
        }[clinic_size]

        notes_last_7_days = 0

        if first_note_date:
            for offset in range(7):
                activity_date = as_of - timedelta(days=offset)

                if activity_date < first_note_date:
                    continue

                daily_rng = random.Random(
                    i * 1000000 + activity_date.toordinal()
                )

                if daily_rng.random() < engagement:
                    notes_last_7_days += daily_rng.randint(
                        1, daily_capacity
                    )

            # The first note is a real activity event
            # within the simulation.
            if first_note_date >= as_of - timedelta(days=6):
                notes_last_7_days = max(
                    1, notes_last_7_days
                )

        clinics.append({
            "clinic_id": f"CL-{i:04d}",
            "clinic_size": clinic_size,
            "signup_date": signup_date,
            "setup_date": setup_date,
            "first_note_date": first_note_date,
            "days_since_signup": days_since_signup,
            "notes_last_7_days": notes_last_7_days,
            "report_date": as_of,
        })

    df = pd.DataFrame(clinics)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_DIR / "clinics.csv", index=False)

    return df


if __name__ == "__main__":
    data = generate_clinic_data()

    print(f"Generated {len(data)} synthetic clinic records.")
    print(data.head().to_string(index=False))
