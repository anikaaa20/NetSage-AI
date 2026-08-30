"""
NetSage AI - Hybrid AI & Rule-Based Network Diagnosis Engine
Orchestrates deterministic rule verification and AI reasoning models (OpenAI/Gemini/Offline Heuristic).
"""

import os
import json
import re
from typing import Dict, Any, List, Optional
from .rule_checker import RuleChecker


class DiagnosisEngine:
    """
    Core diagnostic coordinator that combines deterministic Cisco rule checks
    with generative AI prompt reasoning or offline expert heuristic analysis.
    """

    def __init__(self, openai_api_key: Optional[str] = None, gemini_api_key: Optional[str] = None):
        self.rule_checker = RuleChecker()
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY", "").strip()
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY", "").strip()

    def diagnose(
        self,
        symptom: str,
        topology_note: str,
        show_output: str,
        force_engine: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main diagnosis pipeline:
        1. Executes deterministic rule checks.
        2. Queries chosen LLM provider or fallback offline expert engine.
        3. Normalizes and validates the structured output.
        """
        # Step 1: Deterministic rule check
        rule_findings = self.rule_checker.analyze(symptom, topology_note, show_output)

        # Step 2: Determine engine
        engine_choice = force_engine
        if not engine_choice or engine_choice == "Auto":
            if self.openai_api_key:
                engine_choice = "OpenAI"
            elif self.gemini_api_key:
                engine_choice = "Gemini"
            else:
                engine_choice = "Offline Expert Engine"

        diagnosis_result = None
        used_engine = engine_choice

        if engine_choice == "OpenAI" and self.openai_api_key:
            try:
                diagnosis_result = self._diagnose_with_openai(symptom, topology_note, show_output, rule_findings)
                used_engine = "OpenAI (GPT-4o-mini)"
            except Exception as e:
                diagnosis_result = self._diagnose_with_heuristic(symptom, topology_note, show_output, rule_findings, fallback_reason=f"OpenAI API Error: {str(e)}")
                used_engine = f"Offline Expert Engine (Fallback: {type(e).__name__})"
        elif engine_choice == "Gemini" and self.gemini_api_key:
            try:
                diagnosis_result = self._diagnose_with_gemini(symptom, topology_note, show_output, rule_findings)
                used_engine = "Google Gemini"
            except Exception as e:
                diagnosis_result = self._diagnose_with_heuristic(symptom, topology_note, show_output, rule_findings, fallback_reason=f"Gemini API Error: {str(e)}")
                used_engine = f"Offline Expert Engine (Fallback: {type(e).__name__})"
        else:
            diagnosis_result = self._diagnose_with_heuristic(symptom, topology_note, show_output, rule_findings)
            used_engine = "NetSage Expert Engine (Deterministic + Heuristic)"

        diagnosis_result["engine"] = used_engine
        diagnosis_result["rule_findings"] = rule_findings
        return diagnosis_result

    def _build_prompt_payload(self, symptom: str, topology_note: str, show_output: str, rule_findings: List[Dict[str, Any]]) -> str:
        """Constructs the structured LLM prompt."""
        rule_summary = ""
        if rule_findings:
            rule_summary = "\nDeterministic Rule Warnings Identified:\n" + "\n".join(
                [f"- [{f['severity']}] {f['title']}: {f['finding']}" for f in rule_findings]
            )

        prompt = f"""You are NetSage AI, a specialized Cisco CCNA network troubleshooting assistant.
Analyze the following network problem and Cisco show command output.

PROBLEM SYMPTOM:
{symptom}

TOPOLOGY NOTES:
{topology_note}

SHOW COMMAND OUTPUT:
{show_output}
{rule_summary}

INSTRUCTIONS:
1. Identify the single most likely root cause.
2. Quote exact evidence from the provided show command output.
3. Identify the OSI Layer (e.g. Physical (Layer 1), Data Link (Layer 2), Network (Layer 3), Transport (Layer 4), Application (Layer 7)).
4. Specify the next Cisco verification command to execute.
5. Provide ordered Cisco IOS CLI fix commands.
6. Return STRICT JSON with keys: root_cause, confidence, evidence, osi_layer, next_command, fix_steps.

Respond with valid JSON ONLY. No other text."""
        return prompt

    def _diagnose_with_openai(self, symptom: str, topology_note: str, show_output: str, rule_findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calls OpenAI API."""
        import urllib.request
        prompt = self._build_prompt_payload(symptom, topology_note, show_output, rule_findings)
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.openai_api_key}"
        }
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": "You are a Cisco CCNA diagnostic engine. Respond in strict JSON format."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "response_format": {"type": "json_object"}
        }

        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return self._normalize_diagnosis_dict(parsed, raw=content)

    def _diagnose_with_gemini(self, symptom: str, topology_note: str, show_output: str, rule_findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calls Google Gemini API."""
        import urllib.request
        prompt = self._build_prompt_payload(symptom, topology_note, show_output, rule_findings)
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_api_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{"parts": [{"text": prompt + "\n\nProvide JSON output only."}]}],
            "generationConfig": {"response_mime_type": "application/json", "temperature": 0.2}
        }

        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")

        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw_text)
            return self._normalize_diagnosis_dict(parsed, raw=raw_text)

    def _diagnose_with_heuristic(
        self,
        symptom: str,
        topology_note: str,
        show_output: str,
        rule_findings: List[Dict[str, Any]],
        fallback_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Robust offline diagnostic engine combining deterministic findings,
        keyword extraction, and deep Cisco knowledge bases.
        Guarantees instant, zero-failure demonstrations.
        """
        combined = f"{symptom}\n{topology_note}\n{show_output}".lower()

        # If deterministic rules produced high confidence findings, synthesize top rule
        if rule_findings:
            # Sort findings by severity and relevance
            def rule_weight(r):
                sev_weights = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
                w = sev_weights.get(r.get("severity", "Low"), 1)
                # Boost if mentioned in symptom
                if "gw" in r.get("rule_id", "").lower() and "gateway" in combined:
                    w += 2
                if "vlan" in r.get("rule_id", "").lower() and "vlan" in combined:
                    w += 2
                if "dhcp" in r.get("rule_id", "").lower() and "dhcp" in combined:
                    w += 2
                return w

            top_rule = sorted(rule_findings, key=rule_weight, reverse=True)[0]
            
            # Map rule to standard fix steps
            fix_steps = self._generate_fix_steps_for_rule(top_rule, show_output)
            next_cmd = self._generate_next_command_for_rule(top_rule)

            return {
                "root_cause": top_rule["finding"],
                "confidence": 0.98 if top_rule["severity"] == "Critical" else (0.92 if top_rule["severity"] == "High" else 0.85),
                "evidence": top_rule["evidence_snippet"],
                "osi_layer": top_rule["osi_layer"],
                "next_command": next_cmd,
                "fix_steps": fix_steps,
                "raw_response": json.dumps(top_rule, indent=2),
                "offline_fallback_note": fallback_reason or "Synthesized by NetSage Deterministic & Knowledge Graph Engine."
            }

        # Knowledge heuristics for common patterns if no direct rule fired
        if "default gateway" in combined or "gateway" in combined:
            return {
                "root_cause": "Default gateway configuration mismatch or missing route on the local gateway.",
                "confidence": 0.88,
                "evidence": "Observed routing/gateway references in symptom and show output.",
                "osi_layer": "Network (Layer 3)",
                "next_command": "show ip route",
                "fix_steps": [
                    "Verify host IP and Default Gateway configuration with 'ipconfig'",
                    "On Router: show ip interface brief",
                    "Ensure gateway IP belongs to host subnet and is active (no shutdown)"
                ],
                "raw_response": "Heuristic match: Default Gateway",
                "offline_fallback_note": fallback_reason or "Analyzed via NetSage Network Heuristics"
            }

        if "vlan" in combined or "trunk" in combined:
            return {
                "root_cause": "VLAN tagging, trunking encapsulation, or access port assignment mismatch.",
                "confidence": 0.85,
                "evidence": "VLAN/Trunking operational state mismatch detected in configuration.",
                "osi_layer": "Data Link (Layer 2)",
                "next_command": "show interfaces trunk",
                "fix_steps": [
                    "SW# show vlan brief",
                    "SW(config-if)# switchport mode access",
                    "SW(config-if)# switchport access vlan <VLAN_ID>"
                ],
                "raw_response": "Heuristic match: VLAN / Trunking",
                "offline_fallback_note": fallback_reason or "Analyzed via NetSage Network Heuristics"
            }

        # Default fallback
        return {
            "root_cause": "Network connectivity disruption due to configuration mismatch between endpoints.",
            "confidence": 0.75,
            "evidence": symptom[:100] + ("..." if len(symptom) > 100 else ""),
            "osi_layer": "Network (Layer 3)",
            "next_command": "show ip interface brief",
            "fix_steps": [
                "Verify Physical layer link status (show interfaces status)",
                "Check IP addressing and subnet masks (show ip interface brief)",
                "Test hop-by-hop reachability using 'traceroute' and 'ping'"
            ],
            "raw_response": "Standard Fallback Analysis",
            "offline_fallback_note": fallback_reason or "General Heuristic Analysis"
        }

    def _generate_fix_steps_for_rule(self, rule: Dict[str, Any], show_output: str) -> List[str]:
        """Generates contextual Cisco IOS CLI remediation steps for a given rule."""
        rule_id = rule.get("rule_id", "")
        
        if rule_id == "RULE-GW-01":
            return [
                "1. If DHCP is used: R1# configure terminal -> ip dhcp pool CORP_LAN -> default-router 192.168.1.1 -> end",
                "2. If Static IP is used: Change PC Default Gateway to 192.168.1.1 in IP Configuration",
                "3. On Host PC: ipconfig /renew",
                "4. Verify connectivity: ping 10.0.0.10"
            ]
        elif rule_id == "RULE-GW-02":
            return [
                "1. Open Host Network Configuration.",
                "2. Enter valid Default Gateway IP address corresponding to the local subnet router.",
                "3. Verify routing: traceroute <Server_IP>"
            ]
        elif rule_id == "RULE-FHRP-01":
            return [
                "R2# configure terminal",
                "R2(config)# interface GigabitEthernet0/0",
                "R2(config-if)# standby 5 ip 192.168.5.1",
                "R2(config-if)# standby 5 preempt",
                "R2(config-if)# end",
                "R2# show standby brief"
            ]
        elif rule_id == "RULE-SUBNET-01":
            return [
                "1. Check subnet mask boundaries on both host and router interface.",
                "2. On Router: interface GigabitEthernet0/0 -> ip address <IP> <Subnet_Mask>",
                "3. On Host: Correct IP address or subnet mask to match the gateway broadcast domain."
            ]
        elif rule_id == "RULE-VLAN-01":
            return [
                "SW1# configure terminal",
                "SW1(config)# interface GigabitEthernet0/1",
                "SW1(config-if)# switchport trunk allowed vlan add 10",
                "SW1(config-if)# end",
                "SW1# show interfaces trunk"
            ]
        elif rule_id == "RULE-VLAN-02":
            return [
                "SW-Floor1# configure terminal",
                "SW-Floor1(config)# interface FastEthernet0/5",
                "SW-Floor1(config-if)# switchport mode access",
                "SW-Floor1(config-if)# switchport access vlan 20",
                "SW-Floor1(config-if)# end",
                "SW-Floor1# show mac address-table interface FastEthernet0/5"
            ]
        elif rule_id == "RULE-VLAN-03":
            return [
                "Router-1# configure terminal",
                "Router-1(config)# interface GigabitEthernet0/0.10",
                "Router-1(config-subif)# encapsulation dot1Q 10",
                "Router-1(config-subif)# ip address 192.168.10.1 255.255.255.0",
                "Router-1(config-subif)# end"
            ]
        elif rule_id == "RULE-VLAN-04":
            return [
                "SW-Access# configure terminal",
                "SW-Access(config)# interface GigabitEthernet0/1",
                "SW-Access(config-if)# switchport trunk native vlan 99",
                "SW-Access(config-if)# end",
                "SW-Access# show interfaces trunk"
            ]
        elif rule_id == "RULE-DHCP-01":
            return [
                "Router-Branch# configure terminal",
                "Router-Branch(config)# interface GigabitEthernet0/0",
                "Router-Branch(config-if)# ip helper-address 10.1.1.50",
                "Router-Branch(config-if)# end",
                "Router-Branch# write memory"
            ]
        elif rule_id == "RULE-DHCP-03":
            return [
                "R1# configure terminal",
                "R1(config)# ip dhcp excluded-address 192.168.1.1",
                "R1(config)# clear ip dhcp binding *",
                "R1(config)# clear ip dhcp conflict *",
                "R1(config)# end"
            ]
        elif rule_id == "RULE-ROUTE-01":
            return [
                "Edge-R1# configure terminal",
                "Edge-R1(config)# ip route 0.0.0.0 0.0.0.0 198.51.100.1",
                "Edge-R1(config)# end",
                "Edge-R1# show ip route"
            ]
        elif rule_id == "RULE-OSPF-01":
            return [
                "R2# configure terminal",
                "R2(config)# interface GigabitEthernet0/1",
                "R2(config-if)# ip ospf hello-interval 10",
                "R2(config-if)# ip ospf dead-interval 40",
                "R2(config-if)# end",
                "R2# show ip ospf neighbor"
            ]
        elif rule_id == "RULE-ROUTE-02":
            return [
                "BR-R1# configure terminal",
                "BR-R1(config)# no ip route 10.10.10.0 255.255.255.0 172.16.0.6",
                "BR-R1(config)# ip route 10.10.10.0 255.255.255.0 172.16.0.2",
                "BR-R1(config)# end",
                "BR-R1# show ip route"
            ]
        elif rule_id == "RULE-ACL-01":
            return [
                "Border-GW# configure terminal",
                "Border-GW(config)# no access-list 10",
                "Border-GW(config)# access-list 10 permit 172.16.10.0 0.0.0.255",
                "Border-GW(config)# end",
                "Border-GW# show ip access-lists 10"
            ]
        elif rule_id == "RULE-ACL-02":
            return [
                "R1# configure terminal",
                "R1(config)# ip access-list extended 101",
                "R1(config-ext-nacl)# 15 permit tcp 192.168.20.0 0.0.0.255 host 10.1.1.10 eq 80",
                "R1(config-ext-nacl)# end",
                "R1# clear access-list counters 101"
            ]
        elif rule_id == "RULE-NAT-01":
            return [
                "R1# configure terminal",
                "R1(config)# interface GigabitEthernet0/1",
                "R1(config-if)# ip nat outside",
                "R1(config-if)# end",
                "R1# show ip nat translations"
            ]
        elif rule_id == "RULE-NAT-03":
            return [
                "R1# configure terminal",
                "R1(config)# no ip nat inside source list 1 pool PUBLIC_POOL",
                "R1(config)# ip nat inside source list 1 pool PUBLIC_POOL overload",
                "R1(config)# end",
                "R1# show ip nat translations"
            ]
        elif rule_id == "RULE-WLAN-01":
            return [
                "1. Open Laptop PC Wireless configuration profile.",
                "2. Under Security settings, enter the correct WPA2 Pre-Shared Key: 'Cisco@2026!'.",
                "3. Click Connect and verify IP address acquisition via DHCP."
            ]
        elif rule_id == "RULE-WLAN-02":
            return [
                "SW-1# configure terminal",
                "SW-1(config)# interface FastEthernet0/12",
                "SW-1(config-if)# switchport mode trunk",
                "SW-1(config-if)# switchport trunk allowed vlan 1,50",
                "SW-1(config-if)# end"
            ]
        elif rule_id == "RULE-WLAN-03":
            return [
                "AP-LivingRoom# configure terminal",
                "AP-LivingRoom(config)# dot11 ssid IoT-WiFi",
                "AP-LivingRoom(config-ssid)# no client-to-client isolation",
                "AP-LivingRoom(config-ssid)# end"
            ]
        elif rule_id.startswith("RULE-INTF"):
            return [
                "Router# configure terminal",
                "Router(config)# interface <Interface_Name>",
                "Router(config-if)# no shutdown",
                "Router(config-if)# end",
                "Router# show ip interface brief"
            ]
        
        return [
            f"1. Review {rule.get('suggested_action', 'configuration')}",
            "2. Apply Cisco IOS commands in Global Configuration mode (configure terminal)",
            "3. Verify state with show commands and save with 'write memory'"
        ]

    def _generate_next_command_for_rule(self, rule: Dict[str, Any]) -> str:
        """Determines best verification command for a given rule."""
        rule_id = rule.get("rule_id", "")
        if "GW" in rule_id or "SUBNET" in rule_id:
            return "show ip route"
        elif "VLAN" in rule_id:
            return "show interfaces trunk"
        elif "DHCP" in rule_id:
            return "show ip dhcp binding"
        elif "OSPF" in rule_id:
            return "show ip ospf neighbor"
        elif "ACL" in rule_id:
            return "show ip access-lists"
        elif "NAT" in rule_id:
            return "show ip nat translations"
        elif "WLAN" in rule_id:
            return "show dot11 associations"
        elif "INTF" in rule_id:
            return "show ip interface brief"
        return "show ip interface brief"

    def _normalize_diagnosis_dict(self, data: Dict[str, Any], raw: str = "") -> Dict[str, Any]:
        """Validates and enforces required types and schema constraints on AI output."""
        root_cause = str(data.get("root_cause", "Undetermined network fault"))
        confidence = float(data.get("confidence", 0.85))
        if confidence > 1.0:
            confidence = confidence / 100.0

        evidence = str(data.get("evidence", "Identified in configuration"))
        osi_layer = str(data.get("osi_layer", "Network (Layer 3)"))
        next_command = str(data.get("next_command", "show ip interface brief"))

        fix_steps = data.get("fix_steps", [])
        if isinstance(fix_steps, str):
            fix_steps = [s.strip() for s in fix_steps.split("\n") if s.strip()]
        elif not isinstance(fix_steps, list):
            fix_steps = [str(fix_steps)]

        return {
            "root_cause": root_cause,
            "confidence": round(confidence, 2),
            "evidence": evidence,
            "osi_layer": osi_layer,
            "next_command": next_command,
            "fix_steps": fix_steps,
            "raw_response": raw or json.dumps(data)
        }
