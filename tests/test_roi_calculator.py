import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from roi_calculator import RoiInputs, compute_roi  # noqa: E402


def test_compute_roi_basic_math():
    inputs = RoiInputs(
        hourly_rate=200.0,
        minutes_saved_per_doc=10.0,
        docs_per_week=20.0,
        weeks_per_year=50.0,
        seats=1,
    )
    result = compute_roi(inputs)

    expected_hours = (10.0 * 20.0 * 50.0) / 60.0
    assert result.hours_saved_per_year == expected_hours
    assert result.dollars_saved_per_seat_per_year == expected_hours * 200.0
    assert result.dollars_saved_per_year == result.dollars_saved_per_seat_per_year


def test_compute_roi_scales_with_seats():
    single = compute_roi(
        RoiInputs(hourly_rate=100, minutes_saved_per_doc=5, docs_per_week=10, weeks_per_year=40, seats=1)
    )
    team = compute_roi(
        RoiInputs(hourly_rate=100, minutes_saved_per_doc=5, docs_per_week=10, weeks_per_year=40, seats=5)
    )
    assert team.dollars_saved_per_year == single.dollars_saved_per_seat_per_year * 5


def test_compute_roi_zero_inputs_yield_zero():
    result = compute_roi(
        RoiInputs(hourly_rate=0, minutes_saved_per_doc=0, docs_per_week=0, weeks_per_year=0, seats=1)
    )
    assert result.dollars_saved_per_year == 0
    assert result.hours_saved_per_year == 0
