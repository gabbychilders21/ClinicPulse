
from pathlib import Path
from datetime import datetime, timezone
from html import escape


DOCS_DIR = Path(__file__).resolve().parents[1] / "docs"


def generate_dashboard(metrics, bottleneck, at_risk, history):
    """Generate a standalone HTML operations dashboard."""

    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%B %d, %Y at %H:%M UTC"
    )

    total = metrics["total_clinics"]

    stages = [
        ("Signup", total),
        ("Account setup", metrics["setup_completed"]),
        ("First note", metrics["activated_clinics"]),
        ("Active usage", metrics["active_clinics"]),
    ]

    funnel_html = ""

    for label, count in stages:
        pct = count / total * 100 if total else 0

        funnel_html += f"""
        <div class="funnel-row">
            <div class="funnel-label">
                <span>{label}</span>
                <strong>{count} ({pct:.1f}%)</strong>
            </div>
            <div class="track">
                <div class="bar" style="width:{pct:.1f}%"></div>
            </div>
        </div>
        """

    risk_rows = ""

    for _, clinic in at_risk.iterrows():
        priority = escape(str(clinic["priority"]))

        risk_rows += f"""
        <tr>
            <td>{escape(str(clinic["clinic_id"]))}</td>
            <td>{escape(str(clinic["clinic_size"]))}</td>
            <td>{clinic["days_since_signup"]}</td>
            <td>{escape(str(clinic["reason"]))}</td>
            <td>
                <span class="priority {priority.lower()}">
                    {priority}
                </span>
            </td>
        </tr>
        """

    median = metrics["median_days_to_activation"]
    median_display = f"{median:g} days" if median is not None else "N/A"

    def chart_points(column):
        values = history[column].tolist()

        return " ".join(
            f"{60 + i * 800 / max(len(values) - 1, 1):.1f},"
            f"{230 - value * 2:.1f}"
            for i, value in enumerate(values)
        )

    activation_points = chart_points(
        "activation_14_day_rate"
    )

    usage_points = chart_points(
        "active_usage_rate"
    )

    grid_lines = ""

    for value in range(0, 101, 25):
        y = 230 - value * 2

        grid_lines += f"""
        <line x1="60" y1="{y}" x2="860" y2="{y}"
              stroke="#e1e8ed"/>
        <text x="45" y="{y + 4}" text-anchor="end"
              font-size="12" fill="#637786">
            {value}%
        </text>
        """

    trend_html = f"""
    <svg viewBox="0 0 920 275" width="100%"
         role="img" aria-label="30-day performance trends">

        {grid_lines}

        <polyline points="{activation_points}"
                  fill="none" stroke="#277e83"
                  stroke-width="3"
                  stroke-linejoin="round"/>

        <polyline points="{usage_points}"
                  fill="none" stroke="#64748b"
                  stroke-width="3"
                  stroke-linejoin="round"/>

        <text x="60" y="255" font-size="12"
              fill="#637786">
            {history.iloc[0]["date"]}
        </text>

        <text x="860" y="255" font-size="12"
              text-anchor="end" fill="#637786">
            {history.iloc[-1]["date"]}
        </text>
    </svg>

    <p style="font-size:14px;">
        <span style="color:#277e83;">
            ● 14-day activation
        </span>
        &nbsp;&nbsp;
        <span style="color:#64748b;">
            ● Active usage
        </span>
    </p>
    """

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">
    <title>ClinicPulse | Operations Intelligence</title>

    <style>
        * {{ box-sizing: border-box; }}

        body {{
            margin: 0;
            background: #f4f7f9;
            color: #182b3a;
            font-family: -apple-system, BlinkMacSystemFont,
                         "Segoe UI", sans-serif;
        }}

        header {{
            background: #102e3d;
            color: white;
            padding: 32px 6%;
        }}

        header h1 {{
            margin: 0;
            font-size: 32px;
            letter-spacing: -1px;
        }}

        header p {{ color: #b9d4dc; }}

        main {{
            max-width: 1200px;
            margin: auto;
            padding: 32px 24px;
        }}

        .eyebrow {{
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
        }}

        .status {{
            display: inline-block;
            background: #d9f5e9;
            color: #176b4a;
            padding: 7px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
        }}

        .metrics {{
            display: grid;
            grid-template-columns: repeat(
                auto-fit, minmax(210px, 1fr)
            );
            gap: 18px;
            margin: 24px 0;
        }}

        .card, .panel {{
            background: white;
            border: 1px solid #e1e8ed;
            border-radius: 12px;
            padding: 24px;
        }}

        .card span {{
            color: #637786;
            font-size: 14px;
        }}

        .card h2 {{
            margin: 12px 0 4px;
            font-size: 34px;
            letter-spacing: -1px;
        }}

        .panel {{ margin-bottom: 24px; }}

        .panel h2 {{
            margin-top: 0;
            font-size: 20px;
        }}

        .funnel-row {{ margin: 20px 0; }}

        .funnel-label {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 8px;
            font-size: 14px;
        }}

        .track {{
            background: #edf2f5;
            border-radius: 6px;
            overflow: hidden;
        }}

        .bar {{
            height: 25px;
            background: #277e83;
            border-radius: 6px;
        }}

        .insight {{
            background: #fff8e8;
            border-left: 4px solid #d69e35;
            padding: 20px;
            margin: 24px 0;
            border-radius: 6px;
            line-height: 1.6;
        }}

        .table-wrap {{ overflow-x: auto; }}

        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }}

        th, td {{
            text-align: left;
            padding: 14px 10px;
            border-bottom: 1px solid #e9eef2;
        }}

        th {{
            color: #637786;
            font-size: 12px;
            text-transform: uppercase;
        }}

        .priority {{
            padding: 5px 10px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }}

        .high {{
            background: #fee4e2;
            color: #b42318;
        }}

        .medium {{
            background: #fff0cc;
            color: #92620a;
        }}

        footer {{
            color: #637786;
            font-size: 13px;
            line-height: 1.7;
            padding: 16px 0;
        }}
    </style>
</head>

<body>
    <header>
        <div class="eyebrow">Operations Intelligence</div>
        <h1>ClinicPulse</h1>
        <p>Automated clinic onboarding and engagement monitoring</p>
    </header>

    <main>
        <span class="status">Pipeline completed</span>
        <p>Last generated: {timestamp}</p>

        <section class="metrics">
            <div class="card">
                <span>Total clinics</span>
                <h2>{total}</h2>
            </div>

            <div class="card">
                <span>14-day activation</span>
                <h2>{metrics["activation_14_day_rate"]}%</h2>
                <span>
                    {metrics["activated_within_14"]} of
                    {metrics["eligible_clinics"]} eligible clinics
                </span>
            </div>

            <div class="card">
                <span>At-risk clinics</span>
                <h2>{len(at_risk)}</h2>
            </div>

            <div class="card">
                <span>Median time to first note</span>
                <h2>{median_display}</h2>
            </div>
        </section>

        <section class="panel">
            <h2>Customer onboarding funnel</h2>
            {funnel_html}

            <div class="insight">
                <strong>Primary bottleneck</strong>
                <p>{escape(bottleneck["stage"])}</p>
                <p>
                    {bottleneck["clinics_lost"]} clinics have
                    not progressed to the next stage.
                    Observed drop-off:
                    <strong>{bottleneck["dropoff_rate"]}%</strong>.
                </p>
                <strong>Recommended next step:</strong>
                Investigate customer friction at this transition
                before prioritizing an intervention.
            </div>
        </section>

        <section class="panel">
            <h2>30-day performance trends</h2>
            <p>
                Reconstructed historical metrics from
                the synthetic clinic simulation.
            </p>
            {trend_html}
        </section>


        <section class="panel">
            <h2>Operational intervention queue</h2>
            <p>
                {len(at_risk)} clinics flagged for follow-up
                using predefined engagement thresholds.
            </p>

            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>Clinic</th>
                            <th>Size</th>
                            <th>Days since signup</th>
                            <th>Risk signal</th>
                            <th>Priority</th>
                        </tr>
                    </thead>
                    <tbody>
                        {risk_rows}
                    </tbody>
                </table>
            </div>
        </section>

        <footer>
            <strong>Methodology and disclaimer</strong>
            <p>
                ClinicPulse is an independent demonstration
                using entirely synthetic data. No real patient,
                employer, or customer information is used.
            </p>
            <p>
                The 14-day activation rate excludes clinics
                younger than 14 days. Active usage is defined
                as at least five notes in the previous seven days.
                Risk thresholds are illustrative assumptions.
                Funnel drop-offs represent observed progression,
                not confirmed customer churn.
            </p>
        </footer>
    </main>
</body>
</html>
"""

    output = DOCS_DIR / "index.html"
    output.write_text(html, encoding="utf-8")

    return output
