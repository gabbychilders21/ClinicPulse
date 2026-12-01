
from datetime import date

import pandas as pd
import pytest

from src.analytics import (
    calculate_metrics,
    identify_bottleneck,
    identify_at_risk_clinics,
)
from src.validation import validate_data
from src.generate_data import generate_clinic_data


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "clinic_id": ["CL-001", "CL-002", "CL-003", "CL-004"],
        "clinic_size": ["Small", "Medium", "Large", "Small"],
        "signup_date": [
            "2026-11-01",
            "2026-11-01",
            "2026-11-01",
            "2026-11-28",
        ],
        "setup_date": [
            "2026-11-03",
            "2026-11-04",
            None,
            None,
        ],
        "first_note_date": [
            "2026-11-07",
            None,
            None,
            None,
        ],
        "days_since_signup": [30, 30, 30, 3],
        "notes_last_7_days": [10, 0, 0, 0],
        "report_date": ["2026-12-01"] * 4,
    })


def test_total_clinics(sample_data):
    metrics = calculate_metrics(sample_data)
    assert metrics["total_clinics"] == 4


def test_setup_rate(sample_data):
    metrics = calculate_metrics(sample_data)
    assert metrics["setup_rate"] == 50.0


def test_activation_rate(sample_data):
    metrics = calculate_metrics(sample_data)
    assert metrics["activation_rate"] == 25.0


def test_14_day_activation(sample_data):
    metrics = calculate_metrics(sample_data)

    assert metrics["eligible_clinics"] == 3
    assert metrics["activated_within_14"] == 1
    assert metrics["activation_14_day_rate"] == 33.3


def test_median_activation_time(sample_data):
    metrics = calculate_metrics(sample_data)
    assert metrics["median_days_to_activation"] == 6.0


def test_active_usage(sample_data):
    metrics = calculate_metrics(sample_data)
    assert metrics["active_clinics"] == 1
    assert metrics["active_usage_rate"] == 25.0


def test_bottleneck(sample_data):
    metrics = calculate_metrics(sample_data)
    bottleneck = identify_bottleneck(metrics)

    assert bottleneck["dropoff_rate"] == 50.0
    assert bottleneck["stage"] == "Signup to Account setup"


def test_risk_detection(sample_data):
    flagged = identify_at_risk_clinics(sample_data)

    assert len(flagged) == 2
    assert set(flagged["clinic_id"]) == {
        "CL-002", "CL-003"
    }


def test_new_clinic_not_flagged(sample_data):
    flagged = identify_at_risk_clinics(sample_data)

    assert "CL-004" not in flagged["clinic_id"].values


def test_valid_data(sample_data):
    assert validate_data(sample_data) is True


def test_duplicate_clinic_rejected(sample_data):
    sample_data.loc[1, "clinic_id"] = "CL-001"

    with pytest.raises(ValueError, match="Duplicate"):
        validate_data(sample_data)


def test_negative_activity_rejected(sample_data):
    sample_data.loc[0, "notes_last_7_days"] = -5

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_invalid_date_rejected(sample_data):
    sample_data.loc[0, "setup_date"] = "2026-10-01"

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_activity_without_activation(sample_data):
    sample_data.loc[1, "notes_last_7_days"] = 10

    with pytest.raises(ValueError):
        validate_data(sample_data)


def test_empty_dataset_rejected(sample_data):
    with pytest.raises(ValueError, match="empty"):
        validate_data(sample_data.iloc[0:0])


def test_simulation_reproducibility(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "src.generate_data.DATA_DIR", tmp_path
    )

    first = generate_clinic_data(
        as_of=date(2026, 12, 1)
    )

    second = generate_clinic_data(
        as_of=date(2026, 12, 1)
    )

    pd.testing.assert_frame_equal(first, second)


def test_simulation_evolves(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "src.generate_data.DATA_DIR", tmp_path
    )

    first = generate_clinic_data(
        as_of=date(2026, 12, 1)
    )

    second = generate_clinic_data(
        as_of=date(2026, 12, 2)
    )

    assert first["clinic_id"].equals(second["clinic_id"])
    assert first["signup_date"].equals(second["signup_date"])

    assert not first["notes_last_7_days"].equals(
        second["notes_last_7_days"]
    )
