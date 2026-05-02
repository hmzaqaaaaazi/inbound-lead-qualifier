import json
import os
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = (
    "You are a GTM qualification agent. Analyze inbound leads and make a qualify or disqualify "
    "decision based on ICP fit. Be direct and concise. Always respond in valid JSON only."
)


def qualify_lead(company_name: str, industries: str, employee_range: str,
                 funding_stage: str, full_description: str) -> dict:
    user_prompt = (
        f"Company: {company_name}\n"
        f"Industry: {industries}\n"
        f"Employee Range: {employee_range}\n"
        f"Funding Stage: {funding_stage}\n"
        f"Description: {full_description}\n\n"
        'Respond in this exact JSON format with no other text:\n'
        '{"decision": "qualify" or "disqualify", "reason": "one sentence", "confidence": "high" or "medium" or "low"}'
    )

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,
            timeout=30,
        )
        raw = response.choices[0].message.content.strip()
        result = json.loads(raw)
        return {
            "decision": result.get("decision", "qualify"),
            "reason": result.get("reason", ""),
            "confidence": result.get("confidence", "low"),
        }
    except json.JSONDecodeError:
        return {"decision": "qualify", "reason": "parse error", "confidence": "low"}
    except Exception as e:
        return {"decision": "qualify", "reason": f"api error: {str(e)}", "confidence": "low"}
