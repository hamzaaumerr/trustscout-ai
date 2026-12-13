"""
TrustScout AI — Enterprise Website Trust & Credibility Auditor.

Run:
    streamlit run app.py
"""
import asyncio
import streamlit as st

from trustscout.agents.graph import run_trust_audit_stream
from trustscout.config import config
from trustscout.utils.nvidia_models import list_nvidia_models, pick_default_nvidia

st.set_page_config(
    page_title="TrustScout AI — Enterprise Website Trust & Credibility Auditor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #0F172A; margin-bottom: 0px; letter-spacing: -0.025em; }
    .sub-header { font-size: 1.05rem; color: #475569; margin-bottom: 2rem; }
    
    .terminal-container {
        background-color: #0F172A;
        color: #38BDF8;
        padding: 1.25rem;
        border-radius: 0.5rem;
        font-family: 'SF Mono', SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace;
        font-size: 0.825rem;
        height: 280px;
        max-height: 280px;
        overflow-y: auto;
        display: flex;
        flex-direction: column-reverse;
        border: 1px solid #334155;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .log-line {
        padding: 3px 0;
        word-break: break-all;
        white-space: pre-wrap;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("TrustScout AI")
    st.markdown("Autonomous corporate legitimacy and trust verification engine powered by Olostep and NVIDIA NIM.")
    st.divider()

    olostep_key_input = st.text_input("Olostep API Key", value=config.olostep_api_key, type="password")
    nvidia_key_input = st.text_input("NVIDIA API Key", value=config.nvidia_api_key, type="password", key="nvidia_key_input")

    st.divider()
    st.subheader("Model Configuration")
    
    if not nvidia_key_input:
        st.info("Enter your NVIDIA API key above to initialize live inference models.")
        selected_model = st.selectbox("NVIDIA NIM Model", options=["(API Key Required)"], disabled=True, key="model_disabled")
    else:
        if "nvidia_models" not in st.session_state or st.session_state.get("last_nvidia_key") != nvidia_key_input:
            with st.spinner("Fetching available NVIDIA NIM models..."):
                st.session_state["nvidia_models"] = list_nvidia_models(nvidia_key_input)
                st.session_state["last_nvidia_key"] = nvidia_key_input
                default_mod = pick_default_nvidia(st.session_state["nvidia_models"])
                st.session_state["selected_nvidia_model"] = default_mod

        available_models = st.session_state["nvidia_models"]
        current_sel = st.session_state.get("selected_nvidia_model")
        if current_sel not in available_models:
            current_sel = pick_default_nvidia(available_models)
            st.session_state["selected_nvidia_model"] = current_sel

        default_index = available_models.index(current_sel) if current_sel in available_models else 0

        selected_model = st.selectbox(
            "NVIDIA NIM Model",
            options=available_models,
            index=default_index,
            key="model_selectbox",
            on_change=lambda: st.session_state.update({"selected_nvidia_model": st.session_state.model_selectbox})
        )

st.markdown('<p class="main-header">TrustScout AI</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Enterprise-grade digital trust, legitimacy, and regulatory compliance auditing platform.</p>', unsafe_allow_html=True)

with st.form("audit_form"):
    col1, col2 = st.columns([4, 1])
    with col1:
        url_input = st.text_input("Target Website URL", placeholder="https://example.com", value="", label_visibility="collapsed")
    with col2:
        submitted = st.form_submit_button("Run Audit", use_container_width=True)

if submitted:
    if not url_input.strip():
        st.warning("Please specify a valid target website URL.")
    elif not olostep_key_input:
        st.error("Olostep API key is required.")
    elif not nvidia_key_input:
        st.error("NVIDIA API key is required.")
    else:
        log_placeholder = st.empty()
        logs = []

        def log_cb(msg: str):
            logs.append(msg)
            reversed_logs = list(reversed(logs))
            html_content = '<div class="terminal-container">' + "".join([f'<div class="log-line">{line}</div>' for line in reversed_logs]) + '</div>'
            log_placeholder.markdown(html_content, unsafe_allow_html=True)

        log_cb("Initializing TrustScout Agent Runtime...")
        log_cb(f"Target URL: {url_input.strip()}")

        async def run_audit_coro():
            return await run_trust_audit_stream(
                url=url_input.strip(),
                olostep_api_key=olostep_key_input,
                nvidia_api_key=nvidia_key_input,
                model=selected_model,
                log_cb=log_cb
            )

        try:
            state = asyncio.run(run_audit_coro())
        except Exception as e:
            log_cb(f"Execution Error: {e}")
            st.error(f"Execution Error: {e}")
            state = None

        if state and state.report:
            report = state.report
            
            st.divider()
            
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("Organization", report.company_name[:25])
            with m2:
                st.metric("Trust Score", f"{report.trust_score} / 100")
            with m3:
                st.metric("Letter Grade", report.letter_grade)
            with m4:
                st.metric("Sources Analyzed", len(report.sources))

            st.markdown("### Executive Summary")
            st.info(report.summary)

            col_a, col_b = st.columns(2)

            with col_a:
                st.markdown("### Identified Risk Indicators")
                if report.red_flags:
                    for flag in report.red_flags:
                        st.markdown(f"- {flag}")
                else:
                    st.success("No critical risk indicators detected.")

                st.markdown("### Verified Trust Signals")
                if report.verified_signals:
                    for sig in report.verified_signals:
                        st.markdown(f"- {sig}")
                else:
                    st.info("No standout positive trust signals recorded.")

            with col_b:
                st.markdown("### Trust Pillar Evaluation (0 - 20)")
                pillars = report.pillars
                if isinstance(pillars, dict):
                    for pillar_key, pillar_data in pillars.items():
                        title = pillar_key.replace("_", " ").title()
                        if isinstance(pillar_data, dict):
                            score = pillar_data.get("score", 0)
                            comment = pillar_data.get("comment", "")
                        else:
                            score = int(pillar_data) if str(pillar_data).isdigit() else 10
                            comment = str(pillar_data)
                        st.markdown(f"**{title}** — {score} / 20")
                        st.progress(score / 20.0)
                        st.caption(comment)
                elif isinstance(pillars, list):
                    for item in pillars:
                        if isinstance(item, dict):
                            name = item.get("name", "Pillar")
                            score = item.get("score", 10)
                            comment = item.get("comment", "")
                            st.markdown(f"**{name}** — {score} / 20")
                            st.progress(score / 20.0)
                            st.caption(comment)

            st.divider()
            st.markdown("### Strategic Recommendations")
            for rec in report.recommendations:
                st.markdown(f"- {rec}")

            st.divider()
            st.markdown("### Verified Citations & Audit Trail")
            for src in report.sources:
                st.markdown(f"- [{src.get('title', 'Source Document')}]({src.get('url', '#')})")
