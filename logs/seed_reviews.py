import csv

reviews = [
    {
        "review_id": "REV-001",
        "timestamp": "2026-08-28T09:15:22",
        "case_id": "CASE-001",
        "symptom": "PC1 in Engineering (VLAN 10) cannot ping PC2 in Engineering (VLAN 10) connected to Switch2.",
        "ai_root_cause": "VLAN 10 is missing from the allowed VLAN list on trunk port Gi0/1 on SW1.",
        "ai_confidence": 0.96,
        "ai_osi_layer": "Data Link (Layer 2)",
        "human_decision": "Accepted",
        "corrected_diagnosis": "VLAN 10 is missing from the allowed VLAN list on trunk port Gi0/1 on SW1.",
        "reviewer_comment": "Accurate finding. Verified SW1 trunk allowed list excludes VLAN 10. Fix executed safely in lab.",
        "reviewer_name": "Senior Network Admin (Cisco Certified)",
        "review_status": "Validated (Demo Scenario)"
    },
    {
        "review_id": "REV-002",
        "timestamp": "2026-08-28T10:42:05",
        "case_id": "CASE-003",
        "symptom": "Inter-VLAN routing fails between VLAN 10 (Sales) and VLAN 30 (HR). Router subinterface does not route packets.",
        "ai_root_cause": "Subinterface IP address assignment is incorrect on Router-1.",
        "ai_confidence": 0.82,
        "ai_osi_layer": "Network (Layer 3)",
        "human_decision": "Edited",
        "corrected_diagnosis": "Subinterface GigabitEthernet0/0.10 is missing 802.1Q encapsulation ('encapsulation dot1Q 10').",
        "reviewer_comment": "AI identified layer correctly but missed that Cisco IOS requires encapsulation dot1q before subinterface IP can bind properly.",
        "reviewer_name": "Lead Lab Instructor",
        "review_status": "Corrected (Validation Example)"
    },
    {
        "review_id": "REV-003",
        "timestamp": "2026-08-28T14:10:50",
        "case_id": "CASE-005",
        "symptom": "Workstation PC-101 can ping local subnet devices but cannot access the Internet (8.8.8.8) or Corporate Server (10.0.0.50).",
        "ai_root_cause": "Host PC-101 has an incorrect Default Gateway configured (192.168.1.254 instead of Router R1 IP 192.168.1.1).",
        "ai_confidence": 0.95,
        "ai_osi_layer": "Network (Layer 3)",
        "human_decision": "Accepted",
        "corrected_diagnosis": "Host PC-101 has an incorrect Default Gateway configured (192.168.1.254 instead of Router R1 IP 192.168.1.1).",
        "reviewer_comment": "Spot on. Verified via PC ipconfig and R1 show ip int brief. Changing gateway to 192.168.1.1 restored connectivity.",
        "reviewer_name": "Network Engineer II",
        "review_status": "Validated (Demo Scenario)"
    },
    {
        "review_id": "REV-004",
        "timestamp": "2026-08-28T16:30:12",
        "case_id": "CASE-009",
        "symptom": "Branch PCs fail to receive IP addresses automatically and fall back to 169.254.x.x (APIPA).",
        "ai_root_cause": "DHCP Server is offline or out of leases.",
        "ai_confidence": 0.74,
        "ai_osi_layer": "Application (Layer 7)",
        "human_decision": "Edited",
        "corrected_diagnosis": "Missing 'ip helper-address 10.1.1.50' relay configuration on branch router interface GigabitEthernet0/0.",
        "reviewer_comment": "AI assumed DHCP server error, but show output proves 'Helper address is not set' on the default gateway for cross-WAN relay.",
        "reviewer_name": "Cisco Student Lead",
        "review_status": "Corrected (Validation Example)"
    },
    {
        "review_id": "REV-005",
        "timestamp": "2026-08-29T11:05:44",
        "case_id": "CASE-022",
        "symptom": "All outbound internet traffic from subnet 172.16.10.0/24 is blocked unexpectedly after applying security ACL.",
        "ai_root_cause": "Physical link failure or router hardware fault on Border-GW interface.",
        "ai_confidence": 0.60,
        "ai_osi_layer": "Physical (Layer 1)",
        "human_decision": "Rejected",
        "corrected_diagnosis": "Incorrect wildcard mask used in ACL 10: '255.255.255.0' configured instead of inverse wildcard mask '0.0.0.255'.",
        "reviewer_comment": "Rejected AI diagnosis entirely. The AI hallucinated a physical fault. The actual issue was inverted wildcard mask syntax in Cisco ACL.",
        "reviewer_name": "Quality Assurance Specialist",
        "review_status": "Rejected/Overridden (Validation Example)"
    },
    {
        "review_id": "REV-006",
        "timestamp": "2026-08-29T13:20:18",
        "case_id": "CASE-025",
        "symptom": "Internal LAN hosts (192.168.1.0/24) cannot browse the public Internet; NAT translations table is empty.",
        "ai_root_cause": "Interface GigabitEthernet0/1 (WAN/outside interface) is missing the 'ip nat outside' configuration command.",
        "ai_confidence": 0.97,
        "ai_osi_layer": "Network (Layer 3)",
        "human_decision": "Accepted",
        "corrected_diagnosis": "Interface GigabitEthernet0/1 (WAN/outside interface) is missing the 'ip nat outside' configuration command.",
        "reviewer_comment": "Flawless diagnosis. Verified inside NAT configured on Gi0/0 but outside NAT omitted on Gi0/1.",
        "reviewer_name": "Lab Demonstrator",
        "review_status": "Validated (Demo Scenario)"
    },
    {
        "review_id": "REV-007",
        "timestamp": "2026-08-29T15:10:30",
        "case_id": "CASE-018",
        "symptom": "Branch LAN (192.168.50.0/24) cannot reach Headquarters LAN (10.10.10.0/24); router drops packets.",
        "ai_root_cause": "Dynamic routing protocol OSPF failure between Branch and HQ.",
        "ai_confidence": 0.68,
        "ai_osi_layer": "Network (Layer 3)",
        "human_decision": "Edited",
        "corrected_diagnosis": "Static route on BR-R1 points to unreachable next-hop IP 172.16.0.6 (actual serial IP is 172.16.0.2).",
        "reviewer_comment": "AI assumed OSPF, but show ip route shows a static route was configured with a non-connected next-hop address.",
        "reviewer_name": "Senior Network Admin",
        "review_status": "Corrected (Validation Example)"
    },
    {
        "review_id": "REV-008",
        "timestamp": "2026-08-29T16:45:11",
        "case_id": "CASE-026",
        "symptom": "Only one internal user can access the internet at a time; other users get connection refused.",
        "ai_root_cause": "Public IP pool exhaustion on ISP upstream link.",
        "ai_confidence": 0.72,
        "ai_osi_layer": "Network (Layer 3)",
        "human_decision": "Edited",
        "corrected_diagnosis": "Missing 'overload' keyword in NAT pool statement ('ip nat inside source list 1 pool PUBLIC_POOL overload'), disabling dynamic PAT.",
        "reviewer_comment": "Show running-config confirms NAT pool was created without the overload parameter, causing static 1:1 NAT mapping instead of PAT.",
        "reviewer_name": "Lead Lab Instructor",
        "review_status": "Corrected (Validation Example)"
    },
    {
        "review_id": "REV-009",
        "timestamp": "2026-08-30T10:12:04",
        "case_id": "CASE-029",
        "symptom": "Wireless clients connecting to 'Corporate-WiFi' fail to associate and prompt for password again.",
        "ai_root_cause": "Access Point radio frequency interference or WLC hardware disconnect.",
        "ai_confidence": 0.55,
        "ai_osi_layer": "Physical (Layer 1)",
        "human_decision": "Rejected",
        "corrected_diagnosis": "WPA2 Pre-Shared Key (PSK) password mismatch on client laptop ('Cisco@2025!' vs WLC configured 'Cisco@2026!').",
        "reviewer_comment": "Rejected AI physical layer diagnosis. Show output explicitly indicates client security profile key differs from WLC WLAN 1 PSK.",
        "reviewer_name": "Quality Assurance Specialist",
        "review_status": "Rejected/Overridden (Validation Example)"
    },
    {
        "review_id": "REV-010",
        "timestamp": "2026-08-30T11:40:00",
        "case_id": "DEMO-SCENARIO-01",
        "symptom": "Host PC-1 receives an IP address (192.168.1.15) via DHCP, but cannot ping or browse corporate server at 10.0.0.10.",
        "ai_root_cause": "The DHCP pool 'CORP_LAN' on Router R1 is configured with an invalid default-router IP (192.168.1.254) while router Gi0/0 is 192.168.1.1.",
        "ai_confidence": 0.98,
        "ai_osi_layer": "Network (Layer 3)",
        "human_decision": "Accepted",
        "corrected_diagnosis": "The DHCP pool 'CORP_LAN' on Router R1 is configured with an invalid default-router IP (192.168.1.254) while router Gi0/0 is 192.168.1.1.",
        "reviewer_comment": "Perfect diagnosis. Validated with dual deterministic and AI engines. Applied fix default-router 192.168.1.1 and verified end-to-end ping.",
        "reviewer_name": "Candidate / Student Lead",
        "review_status": "Validated (Capstone Demo)"
    }
]

target_file = r"C:\Users\ANIKA\.gemini\antigravity\scratch\netsage-ai\logs\responsible_ai.csv"
fieldnames = [
    "review_id",
    "timestamp",
    "case_id",
    "symptom",
    "ai_root_cause",
    "ai_confidence",
    "ai_osi_layer",
    "human_decision",
    "corrected_diagnosis",
    "reviewer_comment",
    "reviewer_name",
    "review_status"
]

with open(target_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for row in reviews:
        writer.writerow(row)

print(f"Successfully populated {target_file} with {len(reviews)} validated audit records.")
