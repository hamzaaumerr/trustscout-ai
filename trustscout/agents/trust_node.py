import json
import re
from typing import Any
from openai import OpenAI
from trustscout.agents.state import TrustReport
from trustscout.utils.nvidia_models import get_nvidia_client

PROMPT = """Analyze the investigated website and synthesize evidence with zero hallucination.
Target URL: {url}
Plan: {plan}
Internal Pages: {pages_content}
External Search: {search_content}

CRITICAL EVALUATION INSTRUCTIONS:
- Zero Penalty for Alternative URLs: If a website uses custom URL paths (e.g., '/privacy-policy', '/contact-sales', '/support') instead of standard names, and the required content/policy/contact details are present on those pages, you MUST give full credit. NEVER penalize a website or mention 404 errors on standard paths if the information was successfully retrieved from alternative paths.
- Content-First Scoring: Evaluate based on whether the information exists anywhere across the scraped pages. If found, award full points for that pillar.
- Zero Hallucination: Base all scores, red flags, and verified signals strictly on the provided internal pages and external search results.

Evaluate across 5 pillars (0-20 each, total 100):
1. Transparency & Identity (Founders, company entity, physical address)
2. Legal & Compliance (Terms, privacy policy present under any path)
3. Payment & Security (HTTPS, secure payment gateways)
4. Social Proof & External Reputation (Reviews, Trustpilot, BBB)
5. Contact Accessibility (Support email, phone, contact form present under any path)

Return valid JSON matching this exact structure:
{{
    "company_name": "...",
    "trust_score": 0,
    "letter_grade": "A+",
    "summary": "...",
    "pillars": {{
        "transparency": {{"score": 0, "comment": "..."}},
        "legal_compliance": {{"score": 0, "comment": "..."}},
        "payment_security": {{"score": 0, "comment": "..."}},
        "social_proof": {{"score": 0, "comment": "..."}},
        "contact_accessibility": {{"score": 0, "comment": "..."}}
    }},
    "red_flags": ["..."],
    "verified_signals": ["..."],
    "recommendations": ["..."],
    "citations": [{{"title": "...", "url": "..."}}]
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

def analyze_trust_nvidia(
    url: str,
    plan: dict[str, Any],
    scraped_pages: list[dict[str, Any]],
    search_results: list[dict[str, Any]],
    api_key: str,
    model: str = "meta/llama-3.3-70b-instruct"
) -> TrustReport:
    client = get_nvidia_client(api_key)
    
    pages_list = []
    sources = []
    for p in scraped_pages:
        p_url = p.get("url")
        p_title = p.get("title", p_url)
        content = p.get("markdown_content", "")[:6000]
        pages_list.append(f"=== PAGE: {p_title} ({p_url}) ===\n{content}")
        sources.append({"title": p_title, "url": p_url})

    pages_text = "\n\n".join(pages_list)

    search_list = []
    for s in search_results:
        s_url = s.get("url")
        s_title = s.get("title", s_url)
        content = s.get("markdown_content", "")[:4000]
        search_list.append(f"=== EXTERNAL: {s_title} ({s_url}) ===\n{content}")
        sources.append({"title": s_title, "url": s_url})

    search_text = "\n\n".join(search_list)

    prompt = PROMPT.format(
        url=url,
        plan=json.dumps(plan),
        pages_content=pages_text or "None",
        search_content=search_text or "None"
    )

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "Output valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        data = parse_json_response(response.choices[0].message.content)
    except Exception as e_rf:
        # Fallback without response_format if model returns 400 error
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "Output valid JSON only. No markdown formatting if possible."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1
        )
        data = parse_json_response(response.choices[0].message.content)

    seen = set()
    unique_sources = []
    for src in data.get("citations", sources):
        u = src.get("url")
        if u and u not in seen:
            seen.add(u)
            unique_sources.append(src)

    return TrustReport(
        url=url,
        company_name=data.get("company_name", url),
        trust_score=data.get("trust_score", 50),
        letter_grade=data.get("letter_grade", "C"),
        summary=data.get("summary", ""),
        pillars=data.get("pillars", {}),
        red_flags=data.get("red_flags", []),
        verified_signals=data.get("verified_signals", []),
        recommendations=data.get("recommendations", []),
        sources=unique_sources or sources
    )
