import json
import re
import google.generativeai as genai

JSON_SCHEMA_HINT = """
Return ONLY valid JSON with these keys:
{
  "summary": string,
  "fit": {
    "category_fit": integer,
    "buyer_match": integer,
    "intent_signals": array of strings,
    "red_flags": array of strings
  },
  "confidence": number,
  "notes": string
}
"""


def _extract_json(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"^```(?:json)?\s*", "", text.strip(), flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text.strip())
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    return m.group(0) if m else text


def parse_site_with_gemini(api_key: str, model_name: str, product_desc: str, site_url: str, site_text: str, site_title: str) -> dict:
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)

        # Keep token use under control for MVP
        site_text = (site_text or "")[:12000]

        prompt = f"""
You are a sales assistant that qualifies prospects.

Our product/service:
{product_desc}

Prospect URL: {site_url}
Prospect title: {site_title}

Extracted website text:
{site_text}

Task:
1) Summarise what the prospect appears to do.
2) Assess fit for our product/service.

Scoring guidance:
- category_fit (0-3)
- buyer_match (0-3)

{JSON_SCHEMA_HINT}
"""

        resp = model.generate_content(prompt)
        raw = (getattr(resp, "text", None) or "").strip()

        data = json.loads(_extract_json(raw))

        fit = data.get("fit", {}) if isinstance(data, dict) else {}
        for k in ["category_fit", "buyer_match"]:
            try:
                fit[k] = int(fit.get(k, 0))
            except Exception:
                fit[k] = 0
        data["fit"] = fit

        try:
            data["confidence"] = float(data.get("confidence", 0.5))
        except Exception:
            data["confidence"] = 0.5

        return {"ok": True, "data": data, "error": None}

    except Exception as e:
        return {"ok": False, "data": None, "error": str(e)}
