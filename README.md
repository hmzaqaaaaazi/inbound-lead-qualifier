# Inbound Lead Qualification Agent

Processes inbound B2B leads through an AI-powered qualification pipeline. Scores each company against ICP criteria, makes a qualify or disqualify decision using an LLM, routes leads into tiers, and sends real-time Slack alerts for hot leads.

## Architecture
CSV Input → scorer.py → qualifier.py (Groq API) → router.py → alerter.py → SQLite + Slack

## How It Works

1. Reads company data from scored_companies.csv
2. Scores each company 0-100 across funding stage, industry fit, employee range, and funding recency
3. Calls Groq LLM API to make a qualify or disqualify decision with reasoning
4. Routes based on score and AI decision: Hot Lead, Warm Lead, Nurture, or Rejected
5. Sends Slack alert for Hot Leads (score 80+ and AI qualified)
6. Logs every lead to SQLite database with full decision audit trail

## Results

| Routing | Count | Percentage |
|---|---|---|
| Hot Leads | 506 | 50.9% |
| Warm Leads | 326 | 32.8% |
| Nurture | 136 | 13.7% |
| Rejected | 26 | 2.6% |

Total Processed: 994 companies
Average Score: 76.4
Slack Alerts Sent: 506

## How to Run

Install dependencies:
pip install -r requirements.txt

Set environment variables:
GROQ_API_KEY=your_groq_api_key
SLACK_WEBHOOK_URL=your_slack_webhook_url

Run the pipeline:
python simulate.py

## Project Structure

| File | What It Does |
|---|---|
| simulate.py | Reads CSV and runs all companies through the pipeline in batches |
| main.py | Processes a single lead end to end |
| src/qualifier.py | Calls Groq API for qualify or disqualify decision |
| src/scorer.py | Calculates ICP score 0-100 |
| src/router.py | Assigns routing based on score and AI decision |
| src/alerter.py | Sends Slack webhook alerts for hot leads |

## Database Schema

```sql
CREATE TABLE leads (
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
```

## Tech Stack

Python, SQLite, Groq API, pandas, requests
