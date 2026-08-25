#!/usr/bin/env python3
"""Estimates the annual value of time saved by local RAG-assisted document review.

This is a transparent estimate, not a guarantee: every assumption is a named,
overridable input, and the formula is a straight line-item multiplication, not
a model. Run with --help to see and override every assumption.

    python tools/roi_calculator.py --hourly-rate 275 --minutes-saved-per-doc 12 \
        --docs-per-week 40
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass
class RoiInputs:
    hourly_rate: float
    minutes_saved_per_doc: float
    docs_per_week: float
    weeks_per_year: float
    seats: int


@dataclass
class RoiResult:
    hours_saved_per_year: float
    dollars_saved_per_year: float
    dollars_saved_per_seat_per_year: float


def compute_roi(inputs: RoiInputs) -> RoiResult:
    hours_saved_per_seat = (
        inputs.minutes_saved_per_doc * inputs.docs_per_week * inputs.weeks_per_year
    ) / 60.0
    dollars_per_seat = hours_saved_per_seat * inputs.hourly_rate
    return RoiResult(
        hours_saved_per_year=hours_saved_per_seat * inputs.seats,
        dollars_saved_per_year=dollars_per_seat * inputs.seats,
        dollars_saved_per_seat_per_year=dollars_per_seat,
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--hourly-rate",
        type=float,
        default=250.0,
        help="Billable or fully-loaded hourly rate of the person doing the review (default: 250)",
    )
    parser.add_argument(
        "--minutes-saved-per-doc",
        type=float,
        default=10.0,
        help="Minutes saved per document/chart/matter reviewed with RAG assistance (default: 10)",
    )
    parser.add_argument(
        "--docs-per-week",
        type=float,
        default=25.0,
        help="Documents reviewed per week, per seat (default: 25)",
    )
    parser.add_argument(
        "--weeks-per-year",
        type=float,
        default=46.0,
        help="Working weeks per year, after PTO/holidays (default: 46)",
    )
    parser.add_argument(
        "--seats",
        type=int,
        default=1,
        help="Number of people using the assistant (default: 1)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    inputs = RoiInputs(
        hourly_rate=args.hourly_rate,
        minutes_saved_per_doc=args.minutes_saved_per_doc,
        docs_per_week=args.docs_per_week,
        weeks_per_year=args.weeks_per_year,
        seats=args.seats,
    )
    result = compute_roi(inputs)

    print("VaultRAG time-savings estimate (adjust with --help flags — these are your inputs, not ours)")
    print("-" * 78)
    print(f"  Hours saved per seat / year:   {result.hours_saved_per_year / max(inputs.seats, 1):,.1f}")
    print(f"  $ saved per seat / year:        ${result.dollars_saved_per_seat_per_year:,.0f}")
    if inputs.seats > 1:
        print(f"  Seats:                          {inputs.seats}")
        print(f"  Total hours saved / year:       {result.hours_saved_per_year:,.1f}")
        print(f"  Total $ saved / year:           ${result.dollars_saved_per_year:,.0f}")
    print()
    print(
        "This counts only review-time saved. It does not count what a per-seat cloud AI "
        "subscription would cost, or the compliance risk of sending privileged/PHI content "
        "to a third party in the first place — see docs/COMPLIANCE_NOTES.md."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
