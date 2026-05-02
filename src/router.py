def route_lead(final_score: int, ai_decision: str) -> str:
    decision = ai_decision.strip().lower() if ai_decision else ""

    if final_score >= 80 and decision == "qualify":
        return "Hot Lead"
    elif final_score >= 60 and decision == "qualify":
        return "Warm Lead"
    elif final_score >= 40:
        return "Nurture"
    else:
        return "Rejected"
