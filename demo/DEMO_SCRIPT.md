# NetSage AI – 5 to 10-Minute Video Demonstration Script & Shot List
### Cisco AICTE Virtual Internship Program (VIP 2026) – Individual Project Submission

**Project Title:** NetSage AI – Applied AI + Network Troubleshooting  
**Candidate Name:** [Your Name]  
**Internship ID:** [Your Cisco/AICTE VIP Student ID]  
**Target Duration:** 6 – 8 Minutes  
**Demonstration Scope:** Cisco Packet Tracer Simulation + Streamlit Application Live Walkthrough

---

## 🎬 Video Overview & Production Guidelines

- **Recording Resolution:** 1080p (1920x1080) at 30/60 fps.
- **Audio Quality:** Clear narration using microphone, minimal background noise.
- **Screen Layout:** Dual-window or split-screen showing **Streamlit Web UI (`http://localhost:8501`)** on the right and **Cisco Packet Tracer** on the left.
- **Key Message:** NetSage AI is an **individual** project combining **deterministic Python rule verification** with **generative AI reasoning** and a **mandatory Human-in-the-Loop (HITL) review gate** for safe, evidence-anchored network remediation.

---

## ⏱️ Scene-by-Scene Storyboard & Narration Script

### [00:00 – 00:45] Scene 1: Introduction & Project Objective
- **Visual on Screen:** Streamlit Dashboard homepage / Title slide showing "NetSage AI – Cisco AICTE VIP 2026".
- **Action:** Introduce yourself, project title, and the core problem statement.
- **Spoken Script:**
  > *"Hello evaluators and mentors. My name is [Your Name], and this is my individual capstone project for the Cisco AICTE Virtual Internship Program 2026: **NetSage AI – Applied AI + Network Troubleshooting**.*  
  > *In computer networking labs and enterprise environments, misconfigurations like DHCP scope errors, trunk pruning, subnet mismatches, and ACL drops frequently cause subtle reachability failures. Fully autonomous AI in networking is dangerous because hallucinated commands can bring down production links. NetSage AI solves this through a hybrid architecture: pairing deterministic rule checks with structured AI reasoning, protected by a mandatory Human-in-the-Loop review gate."*

---

### [00:45 – 01:45] Scene 2: The Broken Network Scenario (Packet Tracer Setup)
- **Visual on Screen:** Cisco Packet Tracer showing Topology (`PC-1` -> `SW1` -> `Router R1` -> `Server-01`).
- **Action:** Open PC-1 Command Prompt and demonstrate the active failure.
- **Spoken Script:**
  > *"Let's look at our demonstration lab. Here we have an enterprise branch topology: PC-1 connected via Switch SW1 to Router R1 on interface GigabitEthernet0/0 with IP 192.168.1.1. Across the router on GigabitEthernet0/1 is Corporate Server-01 with IP 10.0.0.10.*  
  > *On PC-1, when we run `ipconfig /all`, notice that PC-1 successfully received an IP address 192.168.1.15 from DHCP. However, when we attempt to ping the server (`ping 10.0.0.10`), every packet times out with 100% loss!*  
  > *Let's collect the show command outputs from PC-1 and Router R1 and feed them into NetSage AI."*

---

### [01:45 – 03:00] Scene 3: Input Symptoms, Evidence, & Dual Diagnosis
- **Visual on Screen:** Streamlit UI -> **🔍 Troubleshooting Studio**.
- **Action:** Select "🎯 Load Preset Demo Scenario", show the populated fields, and click **"🚀 Run Dual Diagnosis"**.
- **Spoken Script:**
  > *"In NetSage AI, we navigate to the **Troubleshooting Studio**. Here we input the symptom, the topology architecture notes, and verbatim Cisco CLI show command outputs—including `ipconfig /all`, `show ip interface brief`, and `show running-config | section dhcp`.*  
  > *When we click **Run Dual Diagnosis**, NetSage AI immediately executes two parallel evaluation engines:*  
  > *1. On the left: Our **Deterministic Rule Checker** inspects interface states and IP boundaries. It instantly flags `RULE-GW-01: Default Gateway IP Mismatch` with Critical severity.*  
  > *2. On the right: Our **AI Diagnostic Engine** parses the complete configuration and localizes the root cause at **Layer 3 (Network Layer)** with **98% confidence**, quoting verbatim evidence that the DHCP pool `CORP_LAN` configured `default-router 192.168.1.254`, whereas the active router interface is `192.168.1.1`!"*

---

### [03:00 – 04:15] Scene 4: Deterministic Rule Checker & Multi-Layer Coverage
- **Visual on Screen:** Highlight the Rule Checker panel and show sample outputs from `reports/rule_checker_sample_output.txt` or choose a second case (e.g. VLAN trunk pruning `CASE-001`).
- **Action:** Briefly switch dropdown to `CASE-001` to demonstrate Layer 2 VLAN pruning detection.
- **Spoken Script:**
  > *"Notice how the deterministic rule engine operates. It uses strict regex parsing and IPv4 network containment mathematics. Whether it is a duplicate IP conflict, an inverted ACL wildcard mask, or a VLAN trunk pruning issue where VLAN 10 is omitted from `allowed vlan on trunk`, NetSage AI catches deterministic violations with zero latency before recommending safe Cisco IOS CLI fixes."*

---

### [04:15 – 05:30] Scene 5: Human-in-the-Loop Review & Audit Logging
- **Visual on Screen:** Streamlit UI -> **🛡️ Human-in-the-Loop Review** tab.
- **Action:** Walk through the HITL interface. Review the AI diagnosis, choose **Accepted**, enter reviewer notes, and submit.
- **Spoken Script:**
  > *"Now we enter the most critical safety layer of our project: **Human-in-the-Loop Review**.*  
  > *NetSage AI never pushes commands directly to devices. Instead, the network engineer reviews the AI's diagnosis, confidence, and quoted evidence. The reviewer can choose to **Accept**, **Edit** (correcting partial inaccuracies), or **Reject** the recommendation.*  
  > *Here, we verify the DHCP gateway finding, select **Accepted**, write our justification, and commit the decision to our persistent audit trail in `logs/responsible_ai.csv`.*  
  > *Notice the live balloon animation confirming our audit record is committed."*

---

### [05:30 – 06:30] Scene 6: Applying the Fix & Packet Tracer Verification
- **Visual on Screen:** Cisco Packet Tracer -> Router R1 CLI and PC-1 Command Prompt.
- **Action:** Paste the remediation commands into R1, renew DHCP on PC-1, and ping 10.0.0.10.
- **Spoken Script:**
  > *"Now, following the exact Cisco IOS commands recommended by NetSage AI, we enter Global Configuration mode on Router R1:*  
  > ```bash
  > R1# configure terminal
  > R1(config)# ip dhcp pool CORP_LAN
  > R1(config-dhcp)# default-router 192.168.1.1
  > R1(config-dhcp)# end
  > ```  
  > *Now we return to PC-1 Command Prompt and run `ipconfig /renew`. Notice that PC-1 now receives the correct default gateway: `192.168.1.1`!*  
  > *When we execute `ping 10.0.0.10`, we receive instantaneous ICMP replies with 0% packet loss! If we open PC-1 Web Browser and navigate to `http://10.0.0.10`, the Cisco Packet Tracer welcome webpage loads seamlessly!"*

---

### [06:30 – 07:30] Scene 7: Dashboard, Analytics, & Responsible AI Governance
- **Visual on Screen:** Streamlit UI -> **📊 Analytics & Responsible AI** tab + show `dashboard/dashboard.png` and `dashboard/dashboard.xlsx`.
- **Action:** Highlight KPI cards, agreement rate chart, concept breakdown donut chart, and audit log table.
- **Spoken Script:**
  > *"Finally, let's look at our **Responsible AI Analytics Dashboard**.*  
  > *Our system tracks all 32 curated lab cases across 8 core networking domains: VLANs, Default Gateways, DHCP, DNS, Routing, ACLs, NAT, and Wireless.*  
  > *The dashboard displays our real-time AI-Human agreement rate, severity distributions, and an audit table showcasing historical cases where human engineers corrected draft AI diagnoses (such as catching inverted ACL wildcard masks or subinterface dot1Q omissions).*  
  > *We also export this as an executive Excel workbook (`dashboard.xlsx`) and high-resolution visual report (`dashboard.png`)."*

---

### [07:30 – 08:00] Scene 8: Conclusion & Individual Sign-off
- **Visual on Screen:** Project Summary / GitHub / Folder view showing clean submission structure.
- **Action:** Concluding statement.
- **Spoken Script:**
  > *"In conclusion, NetSage AI bridges the gap between modern generative AI and robust network engineering principles. It proves that AI is most powerful when combined with deterministic rules and human oversight.*  
  > *This completes my individual project demonstration for the Cisco AICTE VIP 2026 internship. Thank you for your time and guidance!"*

---

## 📋 Pre-Recording Checklist

1. [ ] Start Streamlit application in terminal: `python -m streamlit run app.py`
2. [ ] Open Cisco Packet Tracer with demo topology loaded (or build in 2 minutes using `data/demo_scenario.json` CLI instructions).
3. [ ] Set screen resolution to 1920x1080 and adjust font scaling to 100% or 110% for crisp readability.
4. [ ] Test microphone audio levels.
5. [ ] Perform one dry run of the copy-paste commands to ensure smooth video recording.
