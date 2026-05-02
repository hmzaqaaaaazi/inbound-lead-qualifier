def score_lead(funding_stage: str, industries: str, employee_range: str, icp_score: float) -> int:
    score = 0

    # Funding stage (25 pts)
    stage = funding_stage.strip().lower() if funding_stage else ""
    if "series b" in stage:
        score += 25
    elif "series a" in stage:
        score += 20
    elif "series c" in stage:
        score += 10
    elif "seed" in stage:
        score += 5

    # Industry fit (30 pts)
    high_fit = {"saas", "software", "ai", "artificial intelligence", "fintech",
                "cybersecurity", "developer", "cloud", "machine learning", "generative ai"}
    zero_fit = {"biotech", "hardware", "defense", "manufacturing", "aerospace"}

    industries_lower = industries.lower() if industries else ""
    if any(kw in industries_lower for kw in high_fit):
        score += 30
    elif any(kw in industries_lower for kw in zero_fit):
        score += 0
    else:
        score += 15

    # Employee range (20 pts)
    emp = employee_range.strip().lower() if employee_range else ""
    emp_map = {
        "51-100": 20,
        "101-250": 20,
        "251-500": 15,
        "11-50": 15,
        "1-10": 5,
    }
    if emp in emp_map:
        score += emp_map[emp]
    elif "501" in emp or "500+" in emp or "1000" in emp or "1,000" in emp:
        score += 5
    else:
        score += 10

    # Funding recency proxy (25 pts) — icp_score / 4
    try:
        score += float(icp_score) / 4.0
    except (TypeError, ValueError):
        pass

    return int(round(score))
