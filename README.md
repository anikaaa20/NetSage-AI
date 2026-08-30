# 🌐 NetSage AI – Applied AI + Network Troubleshooting

**Cisco AICTE Virtual Internship Program (VIP 2026) – Individual Capstone Project**  
*An AI-assisted diagnostic co-pilot with deterministic rule verification and Human-in-the-Loop (HITL) governance for Cisco Packet Tracer lab networks.*

---

## 📌 1. Project Overview & Objective

### The Problem
Troubleshooting Cisco-style computer networks (spanning VLANs, DHCP, routing protocols, NAT, and ACLs) is a critical yet time-consuming challenge for students, network technicians, and junior engineers. Misconfigurations such as omitted `ip helper-address` commands, mismatched wildcard masks, omitted default routes, and trunk pruning errors cause subtle reachability failures.

At the same time, deploying fully autonomous AI directly to networking equipment introduces severe operational hazards—an unverified or hallucinated command from an LLM can trigger cascading routing loops, drop active trunks, or isolate mission-critical subnets.

### The NetSage AI Solution
**NetSage AI** is a specialized, human-in-the-loop diagnostic assistant tailored for Cisco Packet Tracer lab topologies. It ingests:
1. **Network symptom / problem description**
2. **Topology notes (subnets, interfaces, device roles)**
3. **Verbatim Cisco `show` command outputs**

It provides:
- **Deterministic Rule Verification**: 24 instant regex & mathematical checks for duplicate IPs, subnet containment errors, gateway mismatches, interface states, trunk pruning, routing omissions, and ACL syntax.
- **AI-Assisted Root Cause Diagnosis**: Deep multi-layer reasoning providing root cause, confidence score (0–100%), quoted evidence from show outputs, OSI layer localization, and next inspection commands.
- **Ordered Cisco IOS Remediation Steps**: Copy-pasteable CLI commands to remediate the network in Packet Tracer.
- **Mandatory Human-in-the-Loop (HITL) Review**: A structured review gate where engineers accept, edit, or reject fixes before remediation is applied, recording every decision in an immutable audit trail (`logs/responsible_ai.csv`).

---

## 📁 2. Project Folder Structure

```
NetSage_AI_Cisco_AICTE_VIP_2026/
├── project_summary.docx         # Comprehensive Project Summary Report (Microsoft Word)
├── project_summary.pdf          # Professional PDF Export of Project Summary
├── cases.csv                    # 32 Curated Cisco Troubleshooting Cases across 8 Concepts
├── app.py                       # Main Streamlit Web Application (Studio, Review, Dashboard, Lab Guide)
├── requirements.txt             # Minimal, essential Python dependencies
├── test_netsage.py              # Automated verification test suite
├── README.md                    # Complete project documentation & replication guide
├── FINAL_SUBMISSION_CHECKLIST.md# Requirement-by-requirement Cisco submission audit
├── data/
│   ├── cases.csv                # Primary Dataset (32 cases)
│   └── demo_scenario.json       # Dedicated "PC gets IP via DHCP but cannot reach Server" Scenario
├── prompts/
│   ├── diagnose_prompt.md       # Standardized prompt specification with 3 worked examples
│   └── helper_prompts.md        # Companion prompts (Evidence extraction, Safety check, Viva mentor)
├── src/
│   ├── __init__.py              # Python package initialization
│   ├── rule_checker.py          # Deterministic Regex & IPv4 State Engine (24 Cisco rules)
│   ├── diagnosis.py             # Hybrid AI Engine (OpenAI / Gemini / NetSage Local Expert Engine)
│   └── review_manager.py        # Responsible AI logger & human-in-the-loop metrics calculator
├── dashboard/
│   ├── dashboard.xlsx           # Executive Excel Workbook with KPI metrics & audit sheets
│   ├── dashboard.png            # High-resolution multi-panel visual analytics report
│   └── generate_dashboard.py    # Python script to regenerate dashboard artifacts
├── logs/
│   ├── responsible_ai.csv       # Persistent Audit Trail pre-seeded with 10 validation records
│   └── seed_reviews.py          # Script for audit trail initialization
├── reports/
│   ├── rule_checker_sample_output.txt # Clear sample execution report of deterministic checks
│   └── generate_sample_report.py      # Script to regenerate rule checker sample report
└── demo/
    └── DEMO_SCRIPT.md           # Complete 5–10 minute video demonstration script & shot list
```

---

## ⚡ 3. Technologies Used

- **Python 3.10+**: Core programming language.
- **Streamlit**: Web interface, troubleshooting studio, and real-time dashboard.
- **Pandas & OpenPyXL**: Dataset management, audit trail logging, and Excel report generation.
- **Altair & Matplotlib**: Interactive and high-resolution data visualization charts.
- **ReportLab & Python-Docx**: Document generation for professional submission reports.
- **Cisco IOS CLI**: Standard switch, router, and host command syntax.
- **Python Standard Library (`ipaddress`, `re`, `json`, `csv`, `urllib`)**: Zero-dependency offline execution.

---

## 🚀 4. Installation & Setup

### Step 1: Clone or Navigate to Project Directory
```powershell
cd C:\Users\ANIKA\.gemini\antigravity\scratch\netsage-ai
```

### Step 2: Install Dependencies
```powershell
python -m pip install -r requirements.txt
```

### Step 3 (Optional): Configure AI API Keys
> **Note**: NetSage AI includes a built-in **NetSage Local Expert Engine** enabled by default, which works 100% offline without API keys or internet connection.
> If you wish to use OpenAI or Gemini models, you can optionally set environment variables:

```powershell
# Optional OpenAI API Key
$env:OPENAI_API_KEY="your-openai-api-key"

# Optional Google Gemini API Key
$env:GEMINI_API_KEY="your-gemini-api-key"
```

---

## 💻 5. Running the Application

Launch the Streamlit web application:
```powershell
python -m streamlit run app.py
```
Open your browser and navigate to: **`http://localhost:8501`**

---

## 🧪 6. Testing & Automated Verification

To execute the automated verification suite covering dataset validation, deterministic rule execution, hybrid diagnosis, and audit logging:

```powershell
python test_netsage.py
```

All test assertions will execute and output a summary report.

---

## 📦 7. Deliverables Summary

| Deliverable | Location | Description |
| :--- | :--- | :--- |
| **Cases Dataset** | `cases.csv` & `data/cases.csv` | 32 realistic Cisco cases covering VLAN, Gateway, DHCP, DNS, Routing, ACL, NAT, Wireless. |
| **Diagnostic Prompts** | `prompts/diagnose_prompt.md` & `prompts/helper_prompts.md` | Strict JSON schema prompt with 3 worked examples and companion helper prompts. |
| **Deterministic Checker** | `src/rule_checker.py` & `reports/rule_checker_sample_output.txt` | 24 rule state analyzer + full execution report across test scenarios. |
| **Dashboard Artifacts** | `dashboard/dashboard.xlsx` & `dashboard/dashboard.png` | Executive Excel workbook & 300 DPI multi-panel analytics graphic. |
| **Responsible AI Log** | `logs/responsible_ai.csv` | Audit trail with 10 validation records (including 6 human corrections). |
| **Project Summary** | `project_summary.docx` & `project_summary.pdf` | Comprehensive 22-section formal project documentation. |
| **Demo Video Script** | `demo/DEMO_SCRIPT.md` | Complete timed 5–10 minute demonstration recording script and shot list. |
| **Checklist** | `FINAL_SUBMISSION_CHECKLIST.md` | Complete Cisco requirement-by-requirement verification audit. |

---

## 🎯 8. Cisco Packet Tracer Demo Instructions

### Scenario: PC Gets DHCP IP Address But Cannot Reach Corporate Server
1. **Topology:** `PC-1` (Fa0) ── `SW1` (Fa0/2, Fa0/1) ── `R1` (Gi0/0: `192.168.1.1/24`, Gi0/1: `10.0.0.1/24`) ── `Server-01` (`10.0.0.10/24`).
2. **Fault Injection:** On Router R1, DHCP pool `CORP_LAN` is configured with `default-router 192.168.1.254` (typo).
3. **Observation:** PC-1 receives IP `192.168.1.15`, but `ping 10.0.0.10` fails with 100% loss.
4. **Diagnosis in NetSage AI:**
   - Go to **🔍 Troubleshooting Studio** -> Select **🎯 Load Preset Demo Scenario** -> Click **🚀 Run Dual Diagnosis**.
   - **Deterministic Rule Checker:** Flags `RULE-GW-01: Default Gateway IP Mismatch`.
   - **AI Diagnosis:** Identifies DHCP pool `CORP_LAN` default-router typo with 98% confidence.
5. **Human Review:** Switch to **🛡️ Human-in-the-Loop Review**, select **Accepted**, and commit to audit log.
6. **Remediation in Packet Tracer CLI:**
   ```bash
   R1# configure terminal
   R1(config)# ip dhcp pool CORP_LAN
   R1(config-dhcp)# default-router 192.168.1.1
   R1(config-dhcp)# end
   R1# write memory
   ```
7. **Verification:** On PC-1 Command Prompt:
   ```cmd
   ipconfig /release
   ipconfig /renew
   ping 10.0.0.10
   ```
   *Result:* Ping succeeds with 0% packet loss, and `http://10.0.0.10` loads in PC web browser.

---

## 🛡️ 9. Responsible AI & Individual Declaration

- **Individual Submission:** This project is an individual work developed exclusively by the candidate for the Cisco AICTE Virtual Internship Program 2026.
- **Advisory AI Design:** NetSage AI never modifies network equipment directly; all remediation commands require human review.
- **Evidence-Anchored:** AI reasoning must cite verbatim text from show command outputs.
- **No Packet Tracer `.pkt` files are included** in the repository per submission guidelines.
