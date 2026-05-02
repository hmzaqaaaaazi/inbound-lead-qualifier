import os
import requests


def send_slack_alert(company_name: str, final_score: int, ai_decision: str,
                     ai_confidence: str, ai_reason: str, industries: str,
                     contact_email: str, website: str) -> bool:
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL", "")
    if not webhook_url:
        return False

    message = (
        f"🔥 *Hot Inbound Lead*\n"
        f"*Company:* {company_name}\n"
        f"*Score:* {final_score}/100\n"
        f"*AI Decision:* {ai_decision} ({ai_confidence} confidence)\n"
        f"*Reason:* {ai_reason}\n"
        f"*Industry:* {industries}\n"
        f"*Contact:* {contact_email}\n"
        f"*Website:* {website}\n"
        f"*Routing:* Immediate outreach"
    )

    try:
        resp = requests.post(webhook_url, json={"text": message}, timeout=10)
        resp.raise_for_status()
        return True
    except Exception:
        return False
