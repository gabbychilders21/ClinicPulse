
# ClinicPulse

Automated operations intelligence for healthcare software
onboarding and customer engagement.

## Overview

ClinicPulse is an independent portfolio project designed
to demonstrate how automated analytics can help healthcare
software companies identify onboarding friction, monitor
customer activation, and prioritize operational interventions.

The system generates synthetic clinic activity, validates
incoming records, calculates performance metrics, identifies
bottlenecks, and publishes a standalone HTML dashboard.

## Business Problem

Customer registration does not necessarily translate into
meaningful product adoption. Operations teams need visibility
into where customers stall and which accounts require
intervention.

ClinicPulse addresses this through a reproducible,
automated reporting pipeline.

## Features

- Synthetic simulation of 120 fictional clinics
- Consistent clinic identities and evolving daily activity
- Automated data quality validation
- 14-day activation measurement
- Customer onboarding funnel analysis
- Automated bottleneck identification
- Prioritized operational intervention queue
- 30-day historical performance visualization
- Responsive HTML dashboard
- 17 automated tests covering core business logic

## Architecture

Synthetic Data Generation
    -> Data Validation
    -> Analytics and Risk Detection
    -> Historical Performance Analysis
    -> Dashboard Generation

## Technology

- Python 3.13
- Pandas
- NumPy
- HTML, CSS, and SVG
- Pytest
- GitHub Actions (scheduled execution)
- GitHub Pages (dashboard hosting)

## Run Locally

Create a virtual environment and install dependencies:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

Execute the complete pipeline:

    python -m src.main

Open docs/index.html in your browser.

## Testing

    python -m pytest -v

The test suite covers metric accuracy, activation cohort
eligibility, risk identification, invalid data rejection,
and simulation reproducibility.

## Metric Definitions

- 14-day activation: Percentage of eligible clinics
  creating their first note within 14 days of signup.
- Active usage: At least five notes in the preceding
  seven days.
- At-risk clinic: A clinic meeting predefined onboarding
  or engagement risk thresholds.
- Bottleneck: The funnel transition with the highest
  observed proportional drop-off.

## Limitations

All data is synthetic. Historical trends are reconstructed
from a deterministic simulation rather than collected from
a live production environment.

Risk thresholds are illustrative business assumptions.
Observed funnel drop-offs do not establish causality or
confirmed customer churn.

The current implementation is a demonstration, not a
production healthcare system.

## Development

Built as an independent, AI-assisted portfolio project
combining healthcare operations, software engineering,
data analytics, and automated quality assurance.

No employer resources, proprietary information, real
customer records, or patient data were used.
