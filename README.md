# TrustScout AI

> **Autonomous Website Trust, Legitimacy & Regulatory Compliance Auditor**  
> *Built for the Agents at Work: 24-Hour AI Hackathon with Olostep*

---

## Overview

**TrustScout AI** is an autonomous multi-agent intelligence platform designed to evaluate the credibility, security, legal compliance and external reputation of any e-commerce store, B2B SaaS platform or transactional website in seconds. 

Powered by **Olostep's high-speed web crawling & search infrastructure** and **NVIDIA NIM's deterministic LLM reasoning**, TrustScout eliminates manual vendor due diligence, protects consumers from fraudulent online merchants and provides institutional grade risk telemetry.

---

## Key Features

1. **Brand-Aware Autonomous Planning**: Intelligently extracts the brand identity and context from the target homepage to formulate tailored investigation strategies and targeted search queries.
2. **Intelligent Parallel Web Traversal**: Automatically discovers and concurrently scrapes critical trust and compliance pages (Homepage, About Us, Contact Sales, Privacy Policy, Terms of Service) using Olostep's async infrastructure—handling custom URL variations seamlessly without 404 penalties.
3. **Multi-Source External Sentiment Discovery**: Queries external reputation telemetry (Trustpilot, Better Business Bureau, independent reviews) in parallel via Olostep search to verify real customer sentiment.
4. **5-Pillar Zero-Hallucination Scorecard**: Evaluates Transparency & Identity, Legal Compliance, Payment Security, Social Proof and Contact Accessibility on a 0–100 scale backed by verifiable Olostep source citations.

---

## Architecture & Technology Stack

* **Web Infrastructure**: Olostep Python SDK (`AsyncOlostep`) for high-speed markdown extraction, subpage mapping, and live web search.
* **AI & Reasoning**: NVIDIA NIM (`meta/llama-3.3-70b-instruct`) via OpenAI-compatible client for zero-hallucination structured synthesis.
* **Frontend**: Streamlit for a clean, professional, enterprise-grade executive interface with live audit telemetry terminal.
* **Core Logic**: Asynchronous parallel processing (`asyncio.gather`) for lightning-fast execution (~3–5 seconds per audit).

---

## Project Structure

```text
trustscout-ai/
├── app.py                # Streamlit executive frontend
├── requirements.txt      # Python dependencies
├── .gitignore            # Git exclusion rules
└── trustscout/
    ├── __init__.py
    ├── config.py         # Environment configuration
    ├── agents/
    │   ├── graph.py      # Asynchronous parallel agent orchestration
    │   ├── planning_node.py # Brand-aware planning and search formulation
    │   ├── trust_node.py # NVIDIA NIM scoring and citation synthesis
    │   └── state.py      # Pydantic state models & audit report schema
    ├── tools/
    │   └── olostep_client.py # Olostep SDK integration wrapper
    └── utils/
        └── nvidia_models.py # Dynamic NVIDIA NIM model loader
```

---

## Quick Start Guide

### 1. Prerequisites
* Python 3.10+
* Olostep API Key ([Get one here](https://www.olostep.com/))
* NVIDIA API Key ([Get one here](https://build.nvidia.com/))

### 2. Installation
Clone the repository and install dependencies:
```bash
git clone https://github.com/your-username/trustscout-ai.git
cd trustscout-ai

python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory:
```env
OLOSTEP_API_KEY=your_olostep_api_key_here
NVIDIA_API_KEY=your_nvidia_api_key_here
```

### 4. Running the Application
Launch the Streamlit dashboard:
```bash
streamlit run app.py
```

---

## Use Cases

* **E-Commerce Risk & Fraud Prevention**: Instantly audit unknown Shopify or WooCommerce stores before purchasing or onboarding as a merchant.
* **B2B Vendor Due Diligence**: Accelerate corporate legal and procurement reviews by automatically verifying vendor compliance, privacy policies, and headquarters presence.
* **M&A Target Auditing**: Private equity firms and investors can rapidly assess digital asset transparency and external reputation.

---

## License
Licensed under the MIT License. Built with Olostep and NVIDIA NIM.
