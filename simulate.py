import os
import sys
import time
import traceback
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

from main import init_db, process_lead

CSV_PATH = os.path.join(os.path.dirname(__file__), "data", "scored_companies.csv")
BATCH_SIZE = 20
BATCH_SLEEP = 2  # seconds between batches


def run_simulation():
    init_db()

    df = pd.read_csv(CSV_PATH)
    total = len(df)

    counters = {"Hot Lead": 0, "Warm Lead": 0, "Nurture": 0, "Rejected": 0}
    slack_alerts = 0
    score_sum = 0
    errors = 0

    for i, row in enumerate(df.itertuples(index=False), start=1):
        try:
            result = process_lead(
                company_name=str(getattr(row, "company_name", "") or ""),
                contact_email=str(getattr(row, "contact_email", "") or ""),
                website=str(getattr(row, "website", "") or ""),
                industries=str(getattr(row, "industries", "") or ""),
                employee_range=str(getattr(row, "employee_range", "") or ""),
                funding_stage=str(getattr(row, "funding_stage", "") or ""),
                last_funding_date=str(getattr(row, "last_funding_date", "") or ""),
                full_description=str(getattr(row, "full_description", "") or ""),
                icp_score=float(getattr(row, "icp_score", 0) or 0),
            )

            routing = result["routing"]
            counters[routing] = counters.get(routing, 0) + 1
            slack_alerts += result["slack_sent"]
            score_sum += result["final_score"]

        except Exception as e:
            errors += 1
            company = getattr(row, "company_name", "unknown")
            print(f"[ERROR] Company {i} ({company}) failed: {e}", file=sys.stderr)
            traceback.print_exc(file=sys.stderr)

        if i % BATCH_SIZE == 0:
            print(f"Processed {i} of {total}")
            if i < total:
                time.sleep(BATCH_SLEEP)

    # Final progress line if not already printed on last batch boundary
    if total % BATCH_SIZE != 0:
        print(f"Processed {total} of {total}")

    processed = total - errors
    avg_score = score_sum / processed if processed > 0 else 0

    hot = counters.get("Hot Lead", 0)
    warm = counters.get("Warm Lead", 0)
    nurture = counters.get("Nurture", 0)
    rejected = counters.get("Rejected", 0)

    def pct(n):
        return f"{n / total * 100:.1f}%" if total > 0 else "0.0%"

    print("")
    print("================================")
    print("INBOUND QUALIFICATION RESULTS")
    print("================================")
    print(f"Total Processed: {total}")
    print(f"Hot Leads: {hot} ({pct(hot)})")
    print(f"Warm Leads: {warm} ({pct(warm)})")
    print(f"Nurture: {nurture} ({pct(nurture)})")
    print(f"Rejected: {rejected} ({pct(rejected)})")
    print(f"Slack Alerts Sent: {slack_alerts}")
    print(f"Average Score: {avg_score:.1f}")
    if errors > 0:
        print(f"Errors (skipped): {errors}")
    print("================================")


if __name__ == "__main__":
    run_simulation()
