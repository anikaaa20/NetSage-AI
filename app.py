"""
NetSage AI – Applied AI + Network Troubleshooting
A Cisco AICTE VIP 2026 Applied AI Project for Cisco Packet Tracer Lab Troubleshooting.
"""

import os
import json
import pandas as pd
import streamlit as st
import altair as alt
from src.diagnosis import DiagnosisEngine
from src.review_manager import ReviewManager

# Page Configuration
st.set_page_config(
    page_title="NetSage AI – Cisco Network Troubleshooting",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0d6efd;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #6c757d;
        margin-bottom: 1.2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 15px;
        text-align: center;
    }
    .badge-critical { background-color: #dc3545; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
    .badge-high { background-color: #fd7e14; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
    .badge-medium { background-color: #ffc107; color: #212529; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
    .badge-low { background-color: #20c997; color: white; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
    .badge-info { background-color: #0dcaf0; color: #212529; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
    .rule-card {
        border-left: 4px solid #0d6efd;
        background-color: #f1f7ff;
        padding: 12px 16px;
        margin-bottom: 10px;
        border-radius: 4px;
    }
    .hitl-banner {
        border: 1px solid #ffeeba;
        background-color: #fff3cd;
        color: #856404;
        padding: 12px;
        border-radius: 6px;
        font-weight: 500;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Helper Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CASES_FILE = os.path.join(DATA_DIR, "cases.csv")
DEMO_FILE = os.path.join(DATA_DIR, "demo_scenario.json")

# Initialize Review Manager
review_mgr = ReviewManager()

# Load Datasets
@st.cache_data
def load_cases():
    if os.path.exists(CASES_FILE):
        return pd.read_csv(CASES_FILE)
    return pd.DataFrame()

@st.cache_data
def load_demo():
    if os.path.exists(DEMO_FILE):
        with open(DEMO_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

cases_df = load_cases()
demo_data = load_demo()

# Initialize Session State
if "symptom" not in st.session_state:
    st.session_state["symptom"] = demo_data.get("symptom", "")
if "topology_notes" not in st.session_state:
    st.session_state["topology_notes"] = demo_data.get("topology_notes", "")
if "show_output" not in st.session_state:
    st.session_state["show_output"] = demo_data.get("show_output", "")
if "current_case_id" not in st.session_state:
    st.session_state["current_case_id"] = "DEMO-SCENARIO-01"
if "diagnosis_result" not in st.session_state:
    st.session_state["diagnosis_result"] = None

# Sidebar Navigation & Settings
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/0/08/Cisco_logo_blue_2016.svg", width=120)
st.sidebar.title("NetSage AI")
st.sidebar.markdown("**Cisco AICTE VIP 2026 Project**")
st.sidebar.markdown("---")

app_mode = st.sidebar.radio(
    "Navigation Menu",
    [
        "🔍 Troubleshooting Studio",
        "🛡️ Human-in-the-Loop Review",
        "📊 Analytics & Responsible AI",
        "🎓 Packet Tracer Demo Lab",
        "⚙️ Engine & API Settings"
    ]
)

st.sidebar.markdown("---")
engine_preference = st.sidebar.selectbox(
    "Diagnostic Engine Mode",
    ["Offline Expert Engine (Zero-Delay)", "OpenAI (GPT-4o-mini)", "Google Gemini (1.5 Flash)"],
    index=0
)

# API Keys from env or session
openai_key = os.getenv("OPENAI_API_KEY", "")
gemini_key = os.getenv("GEMINI_API_KEY", "")

# Initialize Diagnostic Engine
diag_engine = DiagnosisEngine(openai_api_key=openai_key, gemini_api_key=gemini_key)

# -------------------------------------------------------------
# TAB 1: TROUBLESHOOTING STUDIO
# -------------------------------------------------------------
if app_mode == "🔍 Troubleshooting Studio":
    st.markdown('<div class="main-header">NetSage AI – Network Troubleshooting Studio</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Automated Cisco IOS diagnostic helper combining deterministic rule checks with AI-assisted root cause analysis.</div>', unsafe_allow_html=True)

    # Quick Case Selector
    st.markdown("### 1. Select or Enter Problem Data")
    col_sel1, col_sel2 = st.columns([2, 1])

    with col_sel1:
        case_options = ["🎯 Load Preset Demo Scenario"]
        if not cases_df.empty:
            for _, row in cases_df.iterrows():
                case_options.append(f"{row['case_id']}: [{row['concept']}] {row['symptom'][:65]}...")
        case_options.append("✍️ Custom / Manual Input")

        selected_case_opt = st.selectbox("Choose a preloaded Cisco lab case or load custom show output:", case_options)

    with col_sel2:
        st.write("")
        st.write("")
        if st.button("🔄 Populate Fields with Selected Case", use_container_width=True):
            if selected_case_opt == "🎯 Load Preset Demo Scenario":
                st.session_state["symptom"] = demo_data.get("symptom", "")
                st.session_state["topology_notes"] = demo_data.get("topology_notes", "")
                st.session_state["show_output"] = demo_data.get("show_output", "")
                st.session_state["current_case_id"] = "DEMO-SCENARIO-01"
                st.session_state["diagnosis_result"] = None
                st.success("Loaded Demo Scenario into form!")
            elif selected_case_opt == "✍️ Custom / Manual Input":
                st.session_state["symptom"] = ""
                st.session_state["topology_notes"] = ""
                st.session_state["show_output"] = ""
                st.session_state["current_case_id"] = "CUSTOM-CASE"
                st.session_state["diagnosis_result"] = None
                st.info("Cleared inputs for manual entry.")
            else:
                cid = selected_case_opt.split(":")[0].strip()
                matched_row = cases_df[cases_df["case_id"] == cid].iloc[0]
                st.session_state["symptom"] = matched_row["symptom"]
                st.session_state["topology_notes"] = matched_row["topology_note"]
                st.session_state["show_output"] = matched_row["show_output"]
                st.session_state["current_case_id"] = cid
                st.session_state["diagnosis_result"] = None
                st.success(f"Loaded {cid} successfully!")

    # Input Form Fields
    with st.expander("📝 View / Edit Troubleshooting Input", expanded=True):
        col_in1, col_in2 = st.columns(2)
        with col_in1:
            sym_input = st.text_area(
                "Symptom / Problem Description:",
                value=st.session_state.get("symptom", ""),
                height=120,
                placeholder="e.g. PC1 cannot ping Corporate Server at 10.0.0.10 despite receiving IP via DHCP."
            )
            st.session_state["symptom"] = sym_input

            topo_input = st.text_area(
                "Topology Notes (Subnets, Ports, Device Roles):",
                value=st.session_state.get("topology_notes", ""),
                height=140,
                placeholder="e.g. PC1 -> SW1 (Fa0/1) -> R1 (Gi0/0: 192.168.1.1/24) -> Server (10.0.0.10/24)"
            )
            st.session_state["topology_notes"] = topo_input

        with col_in2:
            show_input = st.text_area(
                "Cisco Show Command Outputs (show ip int brief, show running-config, etc.):",
                value=st.session_state.get("show_output", ""),
                height=290,
                placeholder="Paste verbatim Cisco CLI outputs here..."
            )
            st.session_state["show_output"] = show_input

    # Execute Button
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        run_clicked = st.button("🚀 Run Dual Diagnosis", type="primary", use_container_width=True)
    with col_info:
        st.caption("⚡ Executes deterministic Python rule checks first, followed by AI-assisted synthesis.")

    if run_clicked:
        if not st.session_state["symptom"] or not st.session_state["show_output"]:
            st.warning("Please provide at least a problem symptom and Cisco show output.")
        else:
            with st.spinner("Analyzing show outputs, interface states, and routing tables..."):
                engine_key = "Auto"
                if "Offline" in engine_preference:
                    engine_key = "Offline Expert Engine"
                elif "OpenAI" in engine_preference:
                    engine_key = "OpenAI"
                elif "Gemini" in engine_preference:
                    engine_key = "Gemini"

                result = diag_engine.diagnose(
                    symptom=st.session_state["symptom"],
                    topology_note=st.session_state["topology_notes"],
                    show_output=st.session_state["show_output"],
                    force_engine=engine_key
                )
                st.session_state["diagnosis_result"] = result
                st.success("Diagnosis completed successfully!")

    # Display Results if Available
    diag = st.session_state.get("diagnosis_result")
    if diag:
        st.markdown("---")
        st.markdown("### 2. Diagnosis Results")

        # Two-column output: Deterministic Rules vs AI Synthesis
        col_res_left, col_res_right = st.columns([1, 1])

        # Left Column: Deterministic Rule Checker Results
        with col_res_left:
            st.markdown("#### ⚙️ Deterministic Rule Findings")
            rule_findings = diag.get("rule_findings", [])
            if not rule_findings:
                st.info("✅ No critical deterministic syntax or mismatch violations found by regex filters.")
            else:
                for idx, rule in enumerate(rule_findings, 1):
                    sev = rule.get("severity", "Medium")
                    sev_class = f"badge-{sev.lower()}"
                    st.markdown(f"""
                    <div class="rule-card">
                        <span class="{sev_class}">{sev}</span>
                        <strong style="margin-left: 8px; font-size: 1.05rem;">{rule.get('title')}</strong>
                        <p style="margin-top: 6px; margin-bottom: 4px;"><strong>Layer:</strong> {rule.get('osi_layer', 'L3')}</p>
                        <p style="margin-bottom: 4px;"><strong>Finding:</strong> {rule.get('finding')}</p>
                        <p style="margin-bottom: 4px; font-family: monospace; background-color: #fff; padding: 4px 8px; border-radius: 4px;">
                            <strong>Snippet:</strong> {rule.get('evidence_snippet')}
                        </p>
                        <p style="margin-bottom: 0px; color: #0d6efd;"><strong>Action:</strong> {rule.get('suggested_action')}</p>
                    </div>
                    """, unsafe_allow_html=True)

        # Right Column: AI Diagnosis Card
        with col_res_right:
            st.markdown("#### 🤖 AI Diagnosis & Recommendation")
            st.caption(f"Generated via: **{diag.get('engine', 'NetSage Engine')}**")

            # Confidence Metric & Layer
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                conf = diag.get("confidence", 0.9)
                conf_pct = int(conf * 100) if conf <= 1.0 else int(conf)
                st.metric("Diagnosis Confidence", f"{conf_pct}%")
                st.progress(conf_pct / 100.0)
            with col_m2:
                osi = diag.get("osi_layer", "Network (Layer 3)")
                st.metric("Identified OSI Layer", osi)

            # Root Cause
            st.markdown(f"**Likely Root Cause:**")
            st.warning(diag.get("root_cause", "N/A"))

            # Evidence
            st.markdown(f"**Evidence Quoted from Show Output:**")
            st.code(diag.get("evidence", "N/A"), language="text")

            # Next Command to Run
            st.markdown(f"**Recommended Next Verification Command:**")
            st.code(diag.get("next_command", "show ip interface brief"), language="bash")

            # Fix Steps
            st.markdown(f"**Recommended Cisco IOS Fix Steps:**")
            fix_steps = diag.get("fix_steps", [])
            if isinstance(fix_steps, list):
                fix_text = "\n".join(fix_steps)
            else:
                fix_text = str(fix_steps)
            st.code(fix_text, language="bash")

        # Callout to Human-in-the-Loop Tab
        st.markdown("""
        <div class="hitl-banner">
            ⚠️ <strong>Human-in-the-Loop Mandatory Check:</strong> NetSage AI provides diagnostic recommendations only. 
            Before applying fixes to Packet Tracer or physical routers, proceed to the <strong>🛡️ Human-in-the-Loop Review</strong> tab to accept, edit, or reject this recommendation.
        </div>
        """, unsafe_allow_html=True)


# -------------------------------------------------------------
# TAB 2: HUMAN-IN-THE-LOOP REVIEW WORKFLOW
# -------------------------------------------------------------
elif app_mode == "🛡️ Human-in-the-Loop Review":
    st.markdown('<div class="main-header">Human-in-the-Loop (HITL) Review Workflow</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Responsible AI safety layer ensuring human verification before any network remediation is accepted.</div>', unsafe_allow_html=True)

    diag = st.session_state.get("diagnosis_result")
    current_cid = st.session_state.get("current_case_id", "CUSTOM-CASE")
    current_sym = st.session_state.get("symptom", "No symptom specified.")

    if not diag:
        st.info("💡 No active diagnosis to review yet. Run a diagnosis in the **🔍 Troubleshooting Studio** first, or review existing logs below.")
    else:
        st.markdown("### 📋 Active Diagnosis Under Review")
        col_d1, col_d2 = st.columns([1, 1])

        with col_d1:
            st.markdown(f"**Case ID:** `{current_cid}`")
            st.markdown(f"**Symptom:** {current_sym}")
            st.markdown(f"**AI Root Cause:** {diag.get('root_cause')}")
            st.markdown(f"**AI Confidence:** `{int(diag.get('confidence', 0.9)*100)}%` | **OSI Layer:** `{diag.get('osi_layer')}`")

        with col_d2:
            st.markdown("**Evidence Snippet:**")
            st.code(diag.get("evidence"), language="text")

        st.markdown("---")
        st.markdown("### ✍️ Human Decision & Feedback")

        with st.form("human_review_form"):
            decision = st.radio(
                "Select Your Decision:",
                ["Accepted", "Edited", "Rejected"],
                index=0,
                horizontal=True,
                help="Accepted = AI is 100% correct. Edited = AI was partially correct, human provided correction. Rejected = AI hallucinated or was incorrect."
            )

            default_corrected = diag.get("root_cause", "")
            corrected_input = st.text_area(
                "Final / Corrected Diagnosis:",
                value=default_corrected,
                height=90,
                help="Modify if decision is 'Edited' or 'Rejected'."
            )

            reviewer_comment = st.text_input(
                "Reviewer Justification / Lab Notes:",
                value="Verified in Packet Tracer topology. Root cause confirmed.",
                placeholder="Explain why the diagnosis was accepted, edited, or rejected."
            )

            col_rev1, col_rev2 = st.columns(2)
            with col_rev1:
                reviewer_name = st.text_input("Reviewer Role / Name:", value="Network Administrator")

            submit_review = st.form_submit_button("💾 Commit Decision to Responsible AI Audit Log", type="primary")

            if submit_review:
                entry = review_mgr.log_review(
                    case_id=current_cid,
                    symptom=current_sym,
                    ai_root_cause=diag.get("root_cause", ""),
                    ai_confidence=float(diag.get("confidence", 0.9)),
                    ai_osi_layer=diag.get("osi_layer", "L3"),
                    human_decision=decision,
                    corrected_diagnosis=corrected_input,
                    reviewer_comment=reviewer_comment,
                    reviewer_name=reviewer_name
                )
                st.success(f"✅ Review committed successfully with Audit ID: `{entry['review_id']}`!")
                st.balloons()

    # Recent Audit Log Table
    st.markdown("---")
    st.markdown("### 📜 Recent Human Review Audit Trail")
    reviews_df = review_mgr.load_reviews()
    if not reviews_df.empty:
        st.dataframe(reviews_df.sort_values(by="timestamp", ascending=False), use_container_width=True)
    else:
        st.info("No reviews recorded yet.")


# -------------------------------------------------------------
# TAB 3: DASHBOARD & RESPONSIBLE AI ANALYTICS
# -------------------------------------------------------------
elif app_mode == "📊 Analytics & Responsible AI":
    st.markdown('<div class="main-header">Responsible AI & Network Health Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Comprehensive metrics on AI accuracy, human review agreement, and network fault distributions.</div>', unsafe_allow_html=True)

    metrics = review_mgr.get_metrics()

    # Top KPI Metrics Cards
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    with kpi1:
        st.metric("Total Lab Cases", len(cases_df))
    with kpi2:
        st.metric("Human Audits Logged", metrics["total_reviews"])
    with kpi3:
        st.metric("Accepted Fixes", metrics["accepted_count"])
    with kpi4:
        st.metric("Human Corrections", metrics["edited_count"] + metrics["rejected_count"])
    with kpi5:
        st.metric("AI-Human Agreement", f"{metrics['agreement_rate']}%")

    st.markdown("---")

    # Analytics Charts Row 1: Human Decisions & Concept Breakdown
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("#### 🛡️ Human Review Decision Distribution")
        reviews_df = review_mgr.load_reviews()
        if not reviews_df.empty:
            decision_df = reviews_df["human_decision"].value_counts().reset_index()
            decision_df.columns = ["Decision", "Count"]
            
            c1 = alt.Chart(decision_df).mark_bar().encode(
                x=alt.X("Decision:N", title="Review Decision"),
                y=alt.Y("Count:Q", title="Number of Reviews"),
                color=alt.Color("Decision:N", scale=alt.Scale(
                    domain=["Accepted", "Edited", "Rejected"],
                    range=["#28a745", "#ffc107", "#dc3545"]
                ))
            ).properties(height=280)
            st.altair_chart(c1, use_container_width=True)
        else:
            st.info("No review records available.")

    with chart_col2:
        st.markdown("#### 🌐 Troubleshooting Cases by Concept")
        if not cases_df.empty:
            concept_df = cases_df["concept"].value_counts().reset_index()
            concept_df.columns = ["Concept", "Count"]

            c2 = alt.Chart(concept_df).mark_arc(innerRadius=45).encode(
                theta=alt.Theta("Count:Q"),
                color=alt.Color("Concept:N", legend=alt.Legend(title="Network Concept")),
                tooltip=["Concept", "Count"]
            ).properties(height=280)
            st.altair_chart(c2, use_container_width=True)

    # Analytics Charts Row 2: Severity & OSI Layer Breakdown
    chart_col3, chart_col4 = st.columns(2)

    with chart_col3:
        st.markdown("#### ⚠️ Case Severity Distribution")
        if not cases_df.empty:
            sev_df = cases_df["severity"].value_counts().reset_index()
            sev_df.columns = ["Severity", "Count"]

            c3 = alt.Chart(sev_df).mark_bar().encode(
                x=alt.X("Severity:N", sort=["Critical", "High", "Medium", "Low"]),
                y=alt.Y("Count:Q", title="Cases"),
                color=alt.Color("Severity:N", scale=alt.Scale(
                    domain=["Critical", "High", "Medium", "Low"],
                    range=["#dc3545", "#fd7e14", "#ffc107", "#20c997"]
                ))
            ).properties(height=280)
            st.altair_chart(c3, use_container_width=True)

    with chart_col4:
        st.markdown("#### 📡 Fault Distribution by OSI Layer")
        if not cases_df.empty:
            osi_df = cases_df["osi_layer"].value_counts().reset_index()
            osi_df.columns = ["OSI Layer", "Count"]

            c4 = alt.Chart(osi_df).mark_bar(color="#0d6efd").encode(
                x=alt.X("Count:Q", title="Total Faults"),
                y=alt.Y("OSI Layer:N", sort="-x", title="OSI Model Layer")
            ).properties(height=280)
            st.altair_chart(c4, use_container_width=True)

    # Dataset Explorer
    st.markdown("---")
    st.markdown("### 📚 Explore All 32 Cisco Lab Troubleshooting Cases")
    st.dataframe(cases_df[["case_id", "concept", "severity", "osi_layer", "symptom", "expected_fault"]], use_container_width=True)


# -------------------------------------------------------------
# TAB 4: PACKET TRACER DEMO LAB GUIDE
# -------------------------------------------------------------
elif app_mode == "🎓 Packet Tracer Demo Lab":
    st.markdown('<div class="main-header">Cisco Packet Tracer Demo Scenario & Lab Guide</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Step-by-step instructions to replicate the demo scenario in Cisco Packet Tracer.</div>', unsafe_allow_html=True)

    pt_guide = demo_data.get("packet_tracer_lab_guide", {})

    st.markdown("### 🎯 Scenario Title: PC Gets DHCP IP Address But Cannot Reach Corporate Server")
    st.info("""
    **The Problem:** PC-1 receives IP `192.168.1.15` via DHCP, but cannot ping or access Server-01 at `10.0.0.10`.
    **The Root Cause:** The DHCP pool on Router R1 hands out Default Gateway `192.168.1.254`, but the router interface is `192.168.1.1`.
    """)

    col_pt1, col_pt2 = st.columns(2)

    with col_pt1:
        st.markdown("#### 1. Required Devices")
        for dev in pt_guide.get("devices_needed", []):
            st.markdown(f"- 📦 {dev}")

        st.markdown("#### 2. Cabling & Connections")
        for cable in pt_guide.get("cabling_steps", []):
            st.markdown(f"- 🔌 {cable}")

        st.markdown("#### 3. Server-01 Configuration")
        srv_cfg = pt_guide.get("server_config", {})
        st.json(srv_cfg)

    with col_pt2:
        st.markdown("#### 4. Router R1 Initial CLI Configuration (Inject Fault)")
        r1_cmds = "\n".join(pt_guide.get("router_r1_initial_config", []))
        st.code(r1_cmds, language="bash")

    st.markdown("---")
    st.markdown("### 5. Verification & Diagnosis Workflow in NetSage AI")

    st.markdown("""
    1. **In Packet Tracer:** Open `PC-1` -> Desktop -> Command Prompt -> Run `ipconfig /all` and `ping 10.0.0.10`. Notice that packets time out.
    2. **In NetSage AI:** Go to **🔍 Troubleshooting Studio** and click **Populate Fields with Selected Case** (Demo Scenario).
    3. **Click Run Dual Diagnosis:**
       - **Rule Checker** detects: `RULE-GW-01: Default Gateway IP Mismatch` (Host: `192.168.1.254` vs Router: `192.168.1.1`).
       - **AI Engine** diagnoses: Invalid `default-router` in DHCP pool on Router R1 with 98% confidence.
    4. **Human Review:** Switch to **🛡️ Human-in-the-Loop Review**, review the findings, and click **Accept**.
    5. **Apply Fix in Packet Tracer CLI:**
    """)

    st.code("""R1# configure terminal
R1(config)# ip dhcp pool CORP_LAN
R1(config-dhcp)# default-router 192.168.1.1
R1(config-dhcp)# end
R1# write memory""", language="bash")

    st.markdown("6. **Test PC-1 Renewal:**")
    st.code("""PC-1> ipconfig /release
PC-1> ipconfig /renew
PC-1> ping 10.0.0.10
Reply from 10.0.0.10: bytes=32 time<1ms TTL=127 (Success!)""", language="bash")


# -------------------------------------------------------------
# TAB 5: ENGINE & API SETTINGS
# -------------------------------------------------------------
elif app_mode == "⚙️ Engine & API Settings":
    st.markdown('<div class="main-header">Engine & API Settings</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Configure LLM providers, offline heuristic engines, and environment variables.</div>', unsafe_allow_html=True)

    st.markdown("""
    ### 🔌 AI Provider Selection
    NetSage AI offers dual-mode architecture:
    1. **NetSage Offline Expert Engine (Default / Recommended for Demos)**: Uses deterministic regex state parsing + deep CCNA knowledge graph heuristics. Guaranteed 0ms latency, zero token costs, and 100% reliability offline during college presentations.
    2. **OpenAI GPT-4o-mini**: Connects to OpenAI API using `OPENAI_API_KEY`.
    3. **Google Gemini 1.5 Flash**: Connects to Gemini API using `GEMINI_API_KEY`.
    """)

    with st.expander("🔑 Optional API Keys Configuration", expanded=True):
        new_openai = st.text_input("OpenAI API Key (Optional):", value=openai_key, type="password")
        new_gemini = st.text_input("Google Gemini API Key (Optional):", value=gemini_key, type="password")

        if st.button("Save API Keys for Current Session"):
            if new_openai:
                os.environ["OPENAI_API_KEY"] = new_openai
            if new_gemini:
                os.environ["GEMINI_API_KEY"] = new_gemini
            st.success("API keys updated successfully in environment!")
