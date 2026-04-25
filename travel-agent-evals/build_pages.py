from __future__ import annotations

import html
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path


REPORTS_DIR = Path("reports")
SITE_DIR = Path("site")


def load_latest_report() -> tuple[Path | None, list[dict]]:
    report_paths = sorted(REPORTS_DIR.glob("travel_agent_eval_report_*.json"))
    if not report_paths:
        return None, []

    latest_report = report_paths[-1]
    with latest_report.open("r", encoding="utf-8") as report_file:
        return latest_report, json.load(report_file)


def render_status(passed: bool) -> str:
    label = "PASS" if passed else "FAIL"
    class_name = "pass" if passed else "fail"
    return f'<span class="status {class_name}">{label}</span>'


def build_html(report_path: Path | None, results: list[dict]) -> str:
    total = len(results)
    passed = sum(1 for result in results if result["final_decision"]["final_pass"])
    failed = total - passed
    pass_rate = (passed / total) * 100 if total else 0
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    report_name = report_path.name if report_path else "No report generated"

    rows = []
    for result in results:
        decision = result["final_decision"]
        rows.append(
            "<tr>"
            f"<td>{html.escape(result['test_case_id'])}</td>"
            f"<td>{html.escape(result['feature'])}</td>"
            f"<td>{html.escape(result['scenario'])}</td>"
            f"<td>{render_status(bool(decision['final_pass']))}</td>"
            f"<td>{html.escape(str(decision['final_score']))}</td>"
            f"<td>{html.escape(decision['decision_source'])}</td>"
            "</tr>"
        )

    table_rows = "\n".join(rows) or (
        '<tr><td colspan="6">No eval results are available yet.</td></tr>'
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Travel Agent Eval Report</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: #172033;
      background: #f6f7f9;
    }}
    body {{
      margin: 0;
    }}
    header {{
      background: #ffffff;
      border-bottom: 1px solid #d8dde6;
      padding: 28px 32px;
    }}
    main {{
      padding: 28px 32px 40px;
      max-width: 1180px;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 28px;
      letter-spacing: 0;
    }}
    p {{
      margin: 0;
      color: #5b6475;
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 12px;
      margin: 24px 0;
    }}
    .metric {{
      background: #ffffff;
      border: 1px solid #d8dde6;
      border-radius: 8px;
      padding: 16px;
    }}
    .metric span {{
      display: block;
      color: #5b6475;
      font-size: 13px;
    }}
    .metric strong {{
      display: block;
      margin-top: 8px;
      font-size: 24px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: #ffffff;
      border: 1px solid #d8dde6;
      border-radius: 8px;
      overflow: hidden;
    }}
    th, td {{
      padding: 12px 14px;
      border-bottom: 1px solid #e7ebf0;
      text-align: left;
      vertical-align: top;
      font-size: 14px;
    }}
    th {{
      background: #eef2f7;
      font-size: 12px;
      text-transform: uppercase;
      color: #4d586b;
    }}
    tr:last-child td {{
      border-bottom: 0;
    }}
    .status {{
      display: inline-block;
      min-width: 52px;
      border-radius: 999px;
      padding: 4px 8px;
      text-align: center;
      font-weight: 700;
      font-size: 12px;
    }}
    .pass {{
      background: #dff7e8;
      color: #146c36;
    }}
    .fail {{
      background: #fde2e1;
      color: #a4211f;
    }}
  </style>
</head>
<body>
  <header>
    <h1>Travel Agent Eval Report</h1>
    <p>Generated at {html.escape(generated_at)} from {html.escape(report_name)}</p>
  </header>
  <main>
    <section class="summary" aria-label="Summary">
      <div class="metric"><span>Total cases</span><strong>{total}</strong></div>
      <div class="metric"><span>Passed</span><strong>{passed}</strong></div>
      <div class="metric"><span>Failed</span><strong>{failed}</strong></div>
      <div class="metric"><span>Pass rate</span><strong>{pass_rate:.1f}%</strong></div>
    </section>
    <table>
      <thead>
        <tr>
          <th>Test Case</th>
          <th>Feature</th>
          <th>Scenario</th>
          <th>Status</th>
          <th>Score</th>
          <th>Decision Source</th>
        </tr>
      </thead>
      <tbody>
        {table_rows}
      </tbody>
    </table>
  </main>
</body>
</html>
"""


def main() -> None:
    report_path, results = load_latest_report()

    if SITE_DIR.exists():
        shutil.rmtree(SITE_DIR)

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "index.html").write_text(
        build_html(report_path=report_path, results=results),
        encoding="utf-8",
    )

    if report_path:
        shutil.copy2(report_path, SITE_DIR / "latest-report.json")


if __name__ == "__main__":
    main()
