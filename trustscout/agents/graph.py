import asyncio
import logging
from urllib.parse import urlparse, urljoin
from typing import Callable, Any
from trustscout.agents.state import AgentState
from trustscout.agents.planning_node import create_investigation_plan_nvidia
from trustscout.agents.trust_node import analyze_trust_nvidia
from trustscout.tools.olostep_client import OlostepClient

logger = logging.getLogger(__name__)

async def run_trust_audit_stream(
    url: str,
    olostep_api_key: str,
    nvidia_api_key: str,
    model: str = "meta/llama-3.3-70b-instruct",
    log_cb: Callable[[str], None] = lambda x: None
) -> AgentState:
    state = AgentState(url=url, step="scraping")
    client = OlostepClient(api_key=olostep_api_key)
    
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url
        state.url = url

    parsed_url = urlparse(url)
    base_domain = f"{parsed_url.scheme}://{parsed_url.netloc}"

    # Step 1: Scrape homepage first to extract brand identity & title
    log_cb(f"Scraping primary URL for brand identity: {url}")
    hp_result = await client.scrape_url(url)
    
    scraped = []
    homepage_markdown = ""
    if hp_result["success"]:
        scraped.append(hp_result)
        homepage_markdown = hp_result.get("markdown_content", "")
        log_cb(f"   -> Scraped Homepage successfully ({len(homepage_markdown)} chars)")
    else:
        log_cb(f"   -> Failed to scrape homepage: {hp_result.get('markdown_content')}")

    # Step 2: Formulate dynamic investigation plan using homepage content so AI knows the brand name
    state.step = "planning"
    log_cb("Formulating brand-aware investigation plan via NVIDIA NIM...")
    try:
        plan = create_investigation_plan_nvidia(
            url=url, 
            api_key=nvidia_api_key, 
            model=model,
            homepage_snippet=homepage_markdown
        )
        state.plan = plan
        log_cb(f"Investigation Plan Ready: Queries -> {plan.get('external_search_queries')}")
    except Exception as e:
        domain_name = parsed_url.netloc.replace("www.", "").split(".")[0].title()
        plan = {
            "company_domain": parsed_url.netloc,
            "target_paths": ["/about", "/about-us", "/contact", "/contact-sales", "/privacy", "/privacy-policy", "/terms"],
            "external_search_queries": [f"{domain_name} reviews trustpilot", f"{domain_name} legitimacy scam"],
            "investigation_strategy": "Fallback brand-aware path scan."
        }
        state.plan = plan
        log_cb(f"Plan fallback used: {e}")

    # Step 3: Parallel crawl of trust & compliance paths
    state.step = "scraping"
    ai_paths = plan.get("target_paths", [])
    common_variations = [
        "/about", "/about-us", "/company", "/who-we-are",
        "/contact", "/contact-sales", "/support", "/help",
        "/privacy", "/privacy-policy", "/legal/privacy",
        "/terms", "/terms-of-service", "/refund-policy"
    ]
    
    all_candidate_paths = list(set(ai_paths + common_variations))
    suburls = []
    seen_urls = {url.rstrip("/")}
    
    for path in all_candidate_paths:
        if not path.startswith("/"):
            path = "/" + path
        sub_url = base_domain + path
        if sub_url.rstrip("/") in seen_urls:
            continue
        seen_urls.add(sub_url.rstrip("/"))
        suburls.append(sub_url)

    if suburls:
        log_cb(f"Executing parallel intelligent crawl across {len(suburls)} candidate trust & compliance paths...")
        
        async def scrape_single(sub_url):
            try:
                res = await client.scrape_url(sub_url)
                return sub_url, res
            except Exception as ex:
                return sub_url, {"success": False, "markdown_content": str(ex), "url": sub_url}

        parallel_results = await asyncio.gather(*(scrape_single(u) for u in suburls))
        
        valid_subpages_count = 0
        for sub_url, sub_res in parallel_results:
            if sub_res.get("success") and len(sub_res.get("markdown_content", "")) > 100:
                scraped.append(sub_res)
                valid_subpages_count += 1
                log_cb(f"   -> Discovered & Scraped: {sub_url} ({len(sub_res['markdown_content'])} chars)")

        log_cb(f"Successfully verified and scraped {valid_subpages_count} relevant subpages.")

    state.scraped_pages = scraped

    # Step 4: Execute smart external searches in parallel
    state.step = "searching"
    search_results = []
    queries = plan.get("external_search_queries", [f"{parsed_url.netloc} reviews"])[:2]
    
    if queries:
        log_cb(f"Executing parallel external multi-source sentiment searches: {queries}")
        
        async def search_single(q):
            try:
                items = await client.search_and_scrape(query=q, limit=2)
                return q, items
            except Exception as ex:
                return q, []

        search_parallel_results = await asyncio.gather(*(search_single(q) for q in queries))
        
        for q, items in search_parallel_results:
            search_results.extend(items)
            log_cb(f"   -> Query '{q}' retrieved {len(items)} external sources")

    state.search_results = search_results

    # Step 5: Synthesize final report via NVIDIA NIM
    state.step = "analyzing"
    log_cb("Synthesizing zero-hallucination trust scorecard and citations via NVIDIA NIM...")
    try:
        report = analyze_trust_nvidia(
            url=url,
            plan=plan,
            scraped_pages=scraped,
            search_results=search_results,
            api_key=nvidia_api_key,
            model=model
        )
        state.report = report
        state.step = "completed"
        log_cb("Audit analysis completed successfully.")
    except Exception as e:
        state.error = str(e)
        state.step = "failed"
        log_cb(f"Analysis failed: {e}")

    return state
