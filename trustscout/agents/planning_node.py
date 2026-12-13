import json
import re
from typing import Any
from openai import OpenAI
from trustscout.utils.nvidia_models import get_nvidia_client

PLANNING_PROMPT = """Analyze target URL and its homepage context to formulate a dynamic, intelligent multi-step investigation plan for website legitimacy, trust posture, and legal compliance.
Target URL: {url}
Homepage Content Snapshot (if available): {homepage_snippet}

Instructions for Search Queries:
- Do NOT just append the raw domain name blindly (e.g., avoid always outputting 'domain.com reviews scam').
- Identify the true brand name, company name, or service name from the homepage content.
- Generate realistic, high-value search queries combining the brand name with terms like 'reviews', 'trustpilot', 'scam or legitimate', 'BBB', or industry-specific reputation keywords.

Return a valid JSON object matching this exact structure:
{{
    "company_domain": "extracted domain",
    "target_paths": ["/about", "/about-us", "/contact", "/contact-sales", "/privacy", "/privacy-policy", "/terms", "/terms-of-service"],
    "external_search_queries": [
        "Brand Name reviews trustpilot",
        "Brand Name scam or legitimate"
    ],
    "investigation_strategy": "Brief strategy summary"
}}
Return ONLY valid JSON.
"""

def parse_json_response(content: str) -> dict[str, Any]:
    content = content.strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\n?", "", content)
        content = re.sub(r"\n?```$", "", content)
        content = content.strip()
    try:
        return json.loads(content)
    except Exception:
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(content[start:end+1])
        raise

def create_investigation_plan_nvidia(url: str, api_key: str, model: str = "meta/llama-3.3-70b-instruct", homepage_snippet: str = "") -> dict[str, Any]:
    client = get_nvidia_client(api_key)
    prompt = PLANNING_PROMPT.format(url=url, homepage_snippet=homepage_snippet[:2000] if homepage_snippet else "None provided yet")
    
    # Try with response_format first
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "Output valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        return parse_json_response(response.choices[0].message.content)
    except Exception as e_rf:
        # Fallback without response_format (fixes HTTP 400 on models that don't support json_object)
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "Output valid JSON only. No markdown formatting if possible."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )
            return parse_json_response(response.choices[0].message.content)
        except Exception as e:
            # Fallback plan if LLM planning fails completely
            from urllib.parse import urlparse
            domain = urlparse(url).netloc or url
            brand = domain.split(".")[0].replace("www.", "").title()
            return {
                "company_domain": domain,
                "target_paths": ["/about", "/about-us", "/contact", "/contact-sales", "/privacy", "/privacy-policy", "/terms", "/terms-of-service"],
                "external_search_queries": [
                    f"{brand} reviews trustpilot",
                    f"{brand} company legitimacy scam"
                ],
                "investigation_strategy": f"Fallback intelligent path and brand search for {brand} (Error: {e})."
            }
