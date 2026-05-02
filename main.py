import os
import sqlite3
from datetime import datetime

from src.qualifier import qualify_lead
from src.scorer import score_lead
from src.router import route_lead
from src.alerter import send_slack_alert

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "leads.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            company_name TEXT,
            email TEXT,
            website TEXT,
            industries TEXT,
            employee_range TEXT,
            funding_stage TEXT,
            icp_score INTEGER,
            ai_decision TEXT,
            ai_reason TEXT,
            ai_confidence TEXT,
            final_score INTEGER,
            routing TEXT,
            slack_sent INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def process_lead(company_name: str, contact_email: str, website: str,
                 industries: str, employee_range: str, funding_stage: str,
                 last_funding_date: str, full_description: str,
                 icp_score: float) -> dict:

    # Step 1 — AI qualification
    ai_result = qualify_lead(
        company_name=company_name,
        industries=industries,
        employee_range=employee_range,
        funding_stage=funding_stage,
        full_description=full_description,
    )

    # Step 2 — Scoring
    final_score = score_lead(
        funding_stage=funding_stage,
        industries=industries,
        employee_range=employee_range,
        icp_score=icp_score,
    )

    # Step 3 — Routing
    routing = route_lead(final_score=final_score, ai_decision=ai_result["decision"])

    # Step 4 — Slack alert for Hot Leads
    slack_sent = 0
    if routing == "Hot Lead":
        sent = send_slack_alert(
            company_name=company_name,
            final_score=final_score,
            ai_decision=ai_result["decision"],
            ai_confidence=ai_result["confidence"],
            ai_reason=ai_result["reason"],
            industries=industries,
            contact_email=contact_email,
            website=website,
        )
        slack_sent = 1 if sent else 0

    # Step 5 — Persist to SQLite
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        INSERT INTO leads (
            timestamp, company_name, email, website, industries, employee_range,
            funding_stage, icp_score, ai_decision, ai_reason, ai_confidence,
            final_score, routing, slack_sent
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.utcnow().isoformat(),
            company_name,
            contact_email,
            website,
            industries,
            employee_range,
            funding_stage,
            int(icp_score) if icp_score else 0,
            ai_result["decision"],
            ai_result["reason"],
            ai_result["confidence"],
            final_score,
            routing,
            slack_sent,
        ),
    )
    conn.commit()
    conn.close()

    return {
        "company_name": company_name,
        "ai_decision": ai_result["decision"],
        "ai_reason": ai_result["reason"],
        "ai_confidence": ai_result["confidence"],
        "final_score": final_score,
        "routing": routing,
        "slack_sent": slack_sent,
    }


if __name__ == "__main__":
    init_db()
