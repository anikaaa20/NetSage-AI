"""
NetSage AI - Deterministic Network Rule Checker
Performs rule-based, deterministic analysis on Cisco CLI outputs and network configurations.
"""

import re
import ipaddress
from typing import List, Dict, Any, Optional


class RuleChecker:
    """
    Deterministic rule engine that inspects Cisco show-command outputs,
    topology notes, and symptoms to detect concrete network misconfigurations.
    """

    def __init__(self):
        self.rules = [
            self._check_duplicate_ip,
            self._check_gateway_mismatch,
            self._check_missing_gateway,
            self._check_hsrp_vrrp_mismatch,
            self._check_subnet_mismatch,
            self._check_vlan_trunk_pruning,
            self._check_access_vlan_default,
            self._check_subinterface_encapsulation,
            self._check_native_vlan_mismatch,
            self._check_dhcp_helper_missing,
            self._check_dhcp_pool_exhaustion,
            self._check_dhcp_excluded_address,
            self._check_dns_misconfiguration,
            self._check_missing_default_route,
            self._check_ospf_timer_mismatch,
            self._check_static_route_nexthop,
            self._check_acl_wildcard_mask,
            self._check_acl_deny_drop,
            self._check_nat_interface_missing,
            self._check_nat_missing_overload,
            self._check_wireless_psk_mismatch,
            self._check_wireless_ap_port_mode,
            self._check_wireless_isolation,
            self._check_interface_down,
        ]

    def analyze(self, symptom: str, topology_note: str, show_output: str) -> List[Dict[str, Any]]:
        """
        Executes all deterministic rules against provided network data.
        Returns a list of identified rule violations.
        """
        findings = []
        combined_text = f"{symptom}\n{topology_note}\n{show_output}"

        for rule in self.rules:
            try:
                result = rule(symptom, topology_note, show_output, combined_text)
                if result:
                    if isinstance(result, list):
                        findings.extend(result)
                    else:
                        findings.append(result)
            except Exception:
                continue

        return findings

    # --- RULE 1: DUPLICATE IP DETECTION ---
    def _check_duplicate_ip(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        match = re.search(r"IP address\s+([0-9.]+)\s+Gratuitous ARP|%IP-4-DUPADDR.*?([0-9.]+)|duplicate IP address.*?([0-9.]+)", show, re.IGNORECASE)
        if match:
            ip = match.group(1) or match.group(2) or match.group(3) or "detected IP"
            return {
                "rule_id": "RULE-IP-01",
                "title": "Duplicate IP Address Conflict Detected",
                "severity": "Critical",
                "osi_layer": "Network (Layer 3)",
                "finding": f"Duplicate IP address conflict identified for {ip}. A gratuitous ARP or conflict log was found.",
                "evidence_snippet": match.group(0),
                "suggested_action": f"Identify the conflicting device and exclude {ip} from DHCP pools or reconfigure static assignment."
            }
        return None

    # --- RULE 2: INTERFACE DOWN / ADMINISTRATIVELY DOWN ---
    def _check_interface_down(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        admin_down = re.findall(r"([A-Za-z0-9/._-]+)\s+([0-9.]+|unassigned)\s+\w+\s+\w+\s+(administratively down|down)\s+(down)", show, re.IGNORECASE)
        line_protocol_down = re.findall(r"([A-Za-z0-9/._-]+) is (down|administratively down), line protocol is (down)", show, re.IGNORECASE)
        
        if admin_down:
            for item in admin_down:
                intf, ip, status, proto = item[0], item[1], item[2], item[3]
                # If it's an unassigned interface (common Cisco default), mark as Low/Info unless mentioned in symptom
                is_unassigned = ip.lower() == "unassigned"
                if is_unassigned and intf.lower() not in (symptom + " " + topo).lower():
                    continue
                return {
                    "rule_id": "RULE-INTF-01",
                    "title": f"Interface {intf} is {status.upper()}",
                    "severity": "High" if not is_unassigned else "Low",
                    "osi_layer": "Physical (Layer 1)",
                    "finding": f"Interface {intf} (IP: {ip}) state is '{status}' and protocol is '{proto}'.",
                    "evidence_snippet": f"{intf} {ip} {status} {proto}",
                    "suggested_action": f"Run 'interface {intf}' followed by 'no shutdown' and verify physical cabling."
                }
        elif line_protocol_down:
            intf, status, proto = line_protocol_down[0]
            return {
                "rule_id": "RULE-INTF-02",
                "title": f"Interface {intf} Line Protocol Down",
                "severity": "High",
                "osi_layer": "Data Link (Layer 2)",
                "finding": f"Interface {intf} is {status}, line protocol is {proto}.",
                "evidence_snippet": f"{intf} is {status}, line protocol is {proto}",
                "suggested_action": f"Verify clock rate, encapsulation, duplex, and remote port status on {intf}."
            }
        return None

    # --- RULE 3: DEFAULT GATEWAY MISMATCH ---
    def _check_gateway_mismatch(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        host_gw_match = re.search(r"Default Gateway[ .:]+([0-9.]+)", show, re.IGNORECASE)
        dhcp_router_match = re.search(r"default-router\s+([0-9.]+)", show, re.IGNORECASE)
        
        router_ips = re.findall(r"(?:GigabitEthernet|FastEthernet|Ethernet|Vlan|Serial)[0-9/.]+\s+([0-9.]+)\s+YES", show, re.IGNORECASE)
        router_ip_long = re.findall(r"Internet address is ([0-9.]+)/[0-9]+", show, re.IGNORECASE)
        router_ip_run = re.findall(r"ip address ([1-9][0-9.]*)\s+255", show, re.IGNORECASE)
        
        all_router_ips = set(router_ips + router_ip_long + router_ip_run)
        all_router_ips = {y for y in all_router_ips if y not in ["0.0.0.0", "255.255.255.0"]}

        test_gw = None
        if host_gw_match:
            test_gw = host_gw_match.group(1).strip()
        elif dhcp_router_match:
            test_gw = dhcp_router_match.group(1).strip()

        if test_gw and all_router_ips:
            if test_gw != "0.0.0.0" and test_gw not in all_router_ips:
                return {
                    "rule_id": "RULE-GW-01",
                    "title": "Default Gateway IP Mismatch",
                    "severity": "Critical",
                    "osi_layer": "Network (Layer 3)",
                    "finding": f"Host/DHCP Default Gateway ({test_gw}) does not match configured Router interface IP ({', '.join(all_router_ips)}).",
                    "evidence_snippet": f"Default Gateway: {test_gw} | Configured Router Interface IPs: {', '.join(all_router_ips)}",
                    "suggested_action": f"Change host/DHCP Default Gateway to {list(all_router_ips)[0]} or reconfigure router interface."
                }
        return None

    # --- RULE 4: MISSING DEFAULT GATEWAY (0.0.0.0) ---
    def _check_missing_gateway(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if re.search(r"Default Gateway[ .:]+0\.0\.0\.0", show, re.IGNORECASE):
            return {
                "rule_id": "RULE-GW-02",
                "title": "Missing Default Gateway (0.0.0.0)",
                "severity": "High",
                "osi_layer": "Network (Layer 3)",
                "finding": "Host or server default gateway is unassigned or configured as 0.0.0.0, preventing cross-subnet communication.",
                "evidence_snippet": "Default Gateway.................: 0.0.0.0",
                "suggested_action": "Configure the correct default gateway IP address on the host network settings."
            }
        return None

    # --- RULE 5: HSRP / VRRP VIRTUAL IP MISMATCH ---
    def _check_hsrp_vrrp_mismatch(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        vips = re.findall(r"(?:Virtual IP|Virtual IP address is)\s+([0-9.]+)", show, re.IGNORECASE)
        if len(set(vips)) > 1:
            return {
                "rule_id": "RULE-FHRP-01",
                "title": "First Hop Redundancy (HSRP/VRRP) Virtual IP Mismatch",
                "severity": "Critical",
                "osi_layer": "Network (Layer 3)",
                "finding": f"Redundant routers are configured with conflicting Virtual IPs: {', '.join(set(vips))}.",
                "evidence_snippet": f"Discovered HSRP Virtual IPs: {', '.join(vips)}",
                "suggested_action": "Align 'standby <group> ip <virtual-ip>' on all peer redundancy routers."
            }
        return None

    # --- RULE 6: SUBNET MISMATCH / OUT OF BOUNDS ---
    def _check_subnet_mismatch(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        host_ip_match = re.search(r"IP Address[ .:]+([0-9.]+)", show, re.IGNORECASE)
        mask_match = re.search(r"Subnet Mask[ .:]+([0-9.]+)", show, re.IGNORECASE)
        gw_match = re.search(r"Default Gateway[ .:]+([0-9.]+)", show, re.IGNORECASE)

        if host_ip_match and mask_match and gw_match:
            try:
                ip_str = host_ip_match.group(1).strip()
                mask_str = mask_match.group(1).strip()
                gw_str = gw_match.group(1).strip()

                if gw_str != "0.0.0.0":
                    net = ipaddress.IPv4Network(f"{ip_str}/{mask_str}", strict=False)
                    gw_ip = ipaddress.IPv4Address(gw_str)
                    if gw_ip not in net:
                        return {
                            "rule_id": "RULE-SUBNET-01",
                            "title": "Host IP and Gateway Subnet Mismatch",
                            "severity": "Critical",
                            "osi_layer": "Network (Layer 3)",
                            "finding": f"Host IP {ip_str} with mask {mask_str} belongs to network {net.network_address}/{net.prefixlen}. Gateway {gw_str} is outside this subnet.",
                            "evidence_snippet": f"IP: {ip_str}, Mask: {mask_str}, Gateway: {gw_str} (Network range: {net.network_address} - {net.broadcast_address})",
                            "suggested_action": "Reconfigure either the host subnet mask, host IP, or gateway to belong to the same IP subnet."
                        }
            except Exception:
                pass
        return None

    # --- RULE 7: VLAN TRUNK PRUNING / ALLOWED VLAN ---
    def _check_vlan_trunk_pruning(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        allowed_match = re.search(r"Vlans allowed on trunk[\s\S]*?([A-Za-z0-9/]+)\s+([0-9,-]+)", show, re.IGNORECASE)
        vlan_req_match = re.search(r"VLAN\s*([0-9]+)", symptom + " " + topo, re.IGNORECASE)
        if allowed_match and vlan_req_match:
            port = allowed_match.group(1)
            allowed_range_str = allowed_match.group(2)
            target_vlan = int(vlan_req_match.group(1))

            allowed_vlans = []
            for part in allowed_range_str.split(","):
                if "-" in part:
                    s, e = part.split("-")
                    allowed_vlans.extend(range(int(s), int(e) + 1))
                elif part.isdigit():
                    allowed_vlans.append(int(part))

            if target_vlan not in allowed_vlans:
                return {
                    "rule_id": "RULE-VLAN-01",
                    "title": f"VLAN {target_vlan} Pruned/Excluded from Trunk {port}",
                    "severity": "High",
                    "osi_layer": "Data Link (Layer 2)",
                    "finding": f"Trunk port {port} allowed list ({allowed_range_str}) does not permit required VLAN {target_vlan}.",
                    "evidence_snippet": f"Port: {port}, Vlans allowed on trunk: {allowed_range_str}",
                    "suggested_action": f"Run 'interface {port}' -> 'switchport trunk allowed vlan add {target_vlan}'."
                }
        return None

    # --- RULE 8: ACCESS PORT IN DEFAULT VLAN 1 ---
    def _check_access_vlan_default(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        match_port = re.search(r"Name:\s*([A-Za-z0-9/]+)[\s\S]*?Operational Access VLAN:\s*1\s*\(default\)", show, re.IGNORECASE)
        target_vlan = re.search(r"VLAN\s*([0-9]+)", symptom + " " + topo, re.IGNORECASE)
        if match_port and target_vlan:
            v_id = target_vlan.group(1)
            if v_id != "1":
                port = match_port.group(1)
                return {
                    "rule_id": "RULE-VLAN-02",
                    "title": f"Port {port} Incorrectly Assigned to Default VLAN 1",
                    "severity": "Medium",
                    "osi_layer": "Data Link (Layer 2)",
                    "finding": f"Switchport {port} is operating in default VLAN 1 instead of target VLAN {v_id}.",
                    "evidence_snippet": f"{port} Operational Access VLAN: 1 (default) vs Target VLAN {v_id}",
                    "suggested_action": f"Run 'interface {port}' -> 'switchport access vlan {v_id}'."
                }
        return None

    # --- RULE 9: SUBINTERFACE MISSING 802.1Q ENCAPSULATION ---
    def _check_subinterface_encapsulation(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        subint_blocks = re.findall(r"interface\s+(GigabitEthernet[0-9/.]+\.[0-9]+|FastEthernet[0-9/.]+\.[0-9]+)\n(.*?)(?=\ninterface|\n!|\Z)", show, re.DOTALL | re.IGNORECASE)
        for subint_name, block in subint_blocks:
            if "ip address" in block and "encapsulation dot1q" not in block.lower():
                vlan_num = subint_name.split(".")[-1]
                return {
                    "rule_id": "RULE-VLAN-03",
                    "title": f"Subinterface {subint_name} Missing 802.1Q Encapsulation",
                    "severity": "High",
                    "osi_layer": "Network (Layer 3)",
                    "finding": f"Router subinterface {subint_name} has an IP address assigned but lacks 'encapsulation dot1Q <vlan>'.",
                    "evidence_snippet": f"interface {subint_name}\n{block.strip()}",
                    "suggested_action": f"Run 'interface {subint_name}' -> 'encapsulation dot1Q {vlan_num}'."
                }
        return None

    # --- RULE 10: NATIVE VLAN MISMATCH ---
    def _check_native_vlan_mismatch(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "%CDP-4-NATIVE_VLAN_MISMATCH" in show or "Native VLAN mismatch" in show:
            match = re.search(r"Native VLAN mismatch discovered on (\S+)\s*\(([0-9]+)\), with (\S+)\s+(\S+)\s*\(([0-9]+)\)", show, re.IGNORECASE)
            ev = match.group(0) if match else "CDP Native VLAN Mismatch log detected."
            return {
                "rule_id": "RULE-VLAN-04",
                "title": "Native VLAN Mismatch on Trunk Link",
                "severity": "Medium",
                "osi_layer": "Data Link (Layer 2)",
                "finding": "Connected switches have mismatched Native VLANs on their interconnecting trunk port, risking STP loops and traffic leaks.",
                "evidence_snippet": ev,
                "suggested_action": "Configure identical native VLAN on both sides: 'switchport trunk native vlan <id>'."
            }
        return None

    # --- RULE 11: MISSING DHCP HELPER ADDRESS ---
    def _check_dhcp_helper_missing(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "Helper address is not set" in show and ("DHCP" in symptom.upper() or "APIPA" in symptom.upper() or "169.254" in symptom):
            return {
                "rule_id": "RULE-DHCP-01",
                "title": "Missing DHCP Relay Agent (ip helper-address)",
                "severity": "High",
                "osi_layer": "Network (Layer 3)",
                "finding": "Router interface does not have an IP helper-address configured to forward DHCP discover broadcasts to the remote DHCP server.",
                "evidence_snippet": "Helper address is not set",
                "suggested_action": "Configure 'ip helper-address <DHCP_Server_IP>' under the client-facing router interface."
            }
        return None

    # --- RULE 12: DHCP POOL EXHAUSTION ---
    def _check_dhcp_pool_exhaustion(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        match = re.search(r"Total addresses\s*:\s*([0-9]+)[\s\S]*?Leased addresses\s*:\s*([0-9]+)", show, re.IGNORECASE)
        if match:
            total = int(match.group(1))
            leased = int(match.group(2))
            if total > 0 and leased >= total:
                return {
                    "rule_id": "RULE-DHCP-02",
                    "title": "DHCP Address Pool Exhaustion (100% Leased)",
                    "severity": "Medium",
                    "osi_layer": "Application (Layer 7)",
                    "finding": f"DHCP pool has 0 available addresses (Total: {total}, Leased: {leased}). New clients will be denied leases.",
                    "evidence_snippet": f"Total addresses: {total} | Leased addresses: {leased} (100% utilization)",
                    "suggested_action": "Expand DHCP network scope size or decrease DHCP lease time."
                }
        return None

    # --- RULE 13: DHCP EXCLUDED ADDRESS CONFLICT ---
    def _check_dhcp_excluded_address(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "default-router" in show and "ip dhcp conflict" in show:
            return {
                "rule_id": "RULE-DHCP-03",
                "title": "Default Gateway Not Excluded from DHCP Scope",
                "severity": "Critical",
                "osi_layer": "Network (Layer 3)",
                "finding": "The default router IP address was not reserved, causing the DHCP server to lease out the gateway IP to an end host.",
                "evidence_snippet": "DHCP Conflict logged on gateway IP.",
                "suggested_action": "Run 'ip dhcp excluded-address <gateway_ip>' and clear active bindings."
            }
        return None

    # --- RULE 14: DNS MISCONFIGURATION ---
    def _check_dns_misconfiguration(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "Translating" in show and "domain server (255.255.255.255)" in show:
            return {
                "rule_id": "RULE-DNS-01",
                "title": "Domain Name Server Not Configured on Router",
                "severity": "Low",
                "osi_layer": "Application (Layer 7)",
                "finding": "Router tried to resolve domain name via broadcast (255.255.255.255) because no 'ip name-server' is specified.",
                "evidence_snippet": 'Translating "...domain server (255.255.255.255)"',
                "suggested_action": "Configure 'ip name-server <DNS_IP>' and 'ip domain-lookup' on the router."
            }
        return None

    # --- RULE 15: MISSING DEFAULT ROUTE / ROUTE OF LAST RESORT ---
    def _check_missing_default_route(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "Gateway of last resort is not set" in show and ("internet" in symptom.lower() or "external" in symptom.lower() or "8.8.8.8" in symptom):
            return {
                "rule_id": "RULE-ROUTE-01",
                "title": "Gateway of Last Resort Not Set (Missing Default Route)",
                "severity": "High",
                "osi_layer": "Network (Layer 3)",
                "finding": "The routing table lacks a default static route (0.0.0.0/0), preventing forwarding of packets to unknown external networks.",
                "evidence_snippet": "Gateway of last resort is not set",
                "suggested_action": "Add a default route: 'ip route 0.0.0.0 0.0.0.0 <NextHop_or_ExitInterface>'."
            }
        return None

    # --- RULE 16: OSPF HELLO / DEAD TIMER MISMATCH ---
    def _check_ospf_timer_mismatch(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        timers = re.findall(r"Timer intervals configured, Hello ([0-9]+), Dead ([0-9]+)", show, re.IGNORECASE)
        if len(timers) > 1 and len(set(timers)) > 1:
            return {
                "rule_id": "RULE-OSPF-01",
                "title": "OSPF Hello/Dead Timer Mismatch Between Neighbors",
                "severity": "Critical",
                "osi_layer": "Network (Layer 3)",
                "finding": f"OSPF routers have conflicting timer intervals: {timers}. OSPF neighbor adjacency cannot form.",
                "evidence_snippet": f"Configured OSPF Timers: {timers}",
                "suggested_action": "Align OSPF timers on both interfaces: 'ip ospf hello-interval 10' and 'ip ospf dead-interval 40'."
            }
        return None

    # --- RULE 17: STATIC ROUTE UNREACHABLE NEXT-HOP ---
    def _check_static_route_nexthop(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        static_routes = re.findall(r"ip route\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)", show, re.IGNORECASE)
        connected_routes = re.findall(r"C\s+([0-9.]+)(?:/([0-9]+))?\s+is directly connected", show, re.IGNORECASE)
        
        if static_routes and connected_routes:
            for dest_net, mask, nexthop in static_routes:
                if nexthop != "0.0.0.0":
                    nh_ip = ipaddress.IPv4Address(nexthop)
                    is_reachable = False
                    for c_net_str, prefix in connected_routes:
                        try:
                            pref = prefix if prefix else "24"
                            c_net = ipaddress.IPv4Network(f"{c_net_str}/{pref}", strict=False)
                            if nh_ip in c_net:
                                is_reachable = True
                                break
                        except Exception:
                            continue
                    if not is_reachable:
                        return {
                            "rule_id": "RULE-ROUTE-02",
                            "title": f"Static Route Next-Hop {nexthop} Unreachable",
                            "severity": "High",
                            "osi_layer": "Network (Layer 3)",
                            "finding": f"Static route for {dest_net}/{mask} specifies next-hop {nexthop}, which is not in any directly connected subnet.",
                            "evidence_snippet": f"ip route {dest_net} {mask} {nexthop}",
                            "suggested_action": f"Correct the next-hop IP in the static route to the valid neighboring router interface IP."
                        }
        return None

    # --- RULE 18: ACL INVALID / INVERTED WILDCARD MASK ---
    def _check_acl_wildcard_mask(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        match = re.search(r"wildcard bits 255\.255\.255\.[0-9]+|permit [0-9.]+ 255\.255\.255\.", show, re.IGNORECASE)
        if match:
            return {
                "rule_id": "RULE-ACL-01",
                "title": "Invalid Inverted Wildcard Mask in Access Control List",
                "severity": "Critical",
                "osi_layer": "Network (Layer 3)",
                "finding": "Standard or extended ACL was configured using subnet mask format (255.255.255.x) instead of Cisco wildcard format (0.0.0.255).",
                "evidence_snippet": match.group(0),
                "suggested_action": "Replace subnet mask with wildcard mask: e.g., use '0.0.0.255' instead of '255.255.255.0'."
            }
        return None

    # --- RULE 19: ACL IMPLICIT DENY DROPS ---
    def _check_acl_deny_drop(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        match = re.search(r"(?:deny ip any any|deny any)\s*\(([0-9]+)\s+matches\)", show, re.IGNORECASE)
        if match and int(match.group(1)) > 0:
            count = match.group(1)
            return {
                "rule_id": "RULE-ACL-02",
                "title": f"ACL Implicit/Explicit Deny Active ({count} Packets Dropped)",
                "severity": "High",
                "osi_layer": "Network (Layer 3)",
                "finding": f"Traffic is actively matching the ACL deny rule ({count} matches). Desired protocol/port is likely unpermitted.",
                "evidence_snippet": match.group(0),
                "suggested_action": "Inspect the ACL sequence and insert permit statements for the required source, destination, and service port."
            }
        return None

    # --- RULE 20: MISSING NAT OUTSIDE / INSIDE INTERFACE ---
    def _check_nat_interface_missing(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "ip nat inside source" in show:
            has_inside = "ip nat inside" in show
            has_outside = "ip nat outside" in show
            if not has_outside:
                return {
                    "rule_id": "RULE-NAT-01",
                    "title": "Missing 'ip nat outside' Configuration on WAN Interface",
                    "severity": "Critical",
                    "osi_layer": "Network (Layer 3)",
                    "finding": "NAT rule is defined with inside interface configured, but the WAN/outside interface lacks the 'ip nat outside' command.",
                    "evidence_snippet": "ip nat inside source ... configured without corresponding 'ip nat outside'",
                    "suggested_action": "Enter WAN interface configuration and apply 'ip nat outside'."
                }
            elif not has_inside:
                return {
                    "rule_id": "RULE-NAT-02",
                    "title": "Missing 'ip nat inside' Configuration on LAN Interface",
                    "severity": "Critical",
                    "osi_layer": "Network (Layer 3)",
                    "finding": "NAT rule is defined without 'ip nat inside' on the client-facing LAN interface.",
                    "evidence_snippet": "Missing 'ip nat inside' statement",
                    "suggested_action": "Enter LAN interface configuration and apply 'ip nat inside'."
                }
        return None

    # --- RULE 21: MISSING OVERLOAD KEYWORD IN NAT POOL ---
    def _check_nat_missing_overload(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        match = re.search(r"ip nat inside source list \S+ pool \S+(?!\s*overload)", show, re.IGNORECASE)
        if match and "overload" not in match.group(0).lower() and ("one user" in symptom.lower() or "exhaust" in symptom.lower() or "refused" in symptom.lower()):
            return {
                "rule_id": "RULE-NAT-03",
                "title": "NAT Pool Missing 'overload' Keyword (Dynamic PAT Disabled)",
                "severity": "High",
                "osi_layer": "Network (Layer 3)",
                "finding": "NAT statement lacks the 'overload' keyword, restricting translation to 1-to-1 static/dynamic mappings instead of Port Address Translation (PAT).",
                "evidence_snippet": match.group(0),
                "suggested_action": "Re-enter NAT rule with 'overload': 'ip nat inside source list <acl> pool <pool_name> overload'."
            }
        return None

    # --- RULE 22: WIRELESS WPA2 PSK MISMATCH ---
    def _check_wireless_psk_mismatch(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        wlc_psk = re.search(r"Pre-shared Key Format.*?ASCII \((.*?)\)", show, re.IGNORECASE)
        client_psk = re.search(r"Key:\s*(\S+)", show, re.IGNORECASE)
        if wlc_psk and client_psk:
            w_key = wlc_psk.group(1).strip()
            c_key = client_psk.group(1).strip()
            if w_key != c_key:
                return {
                    "rule_id": "RULE-WLAN-01",
                    "title": "Wireless WPA2 Pre-Shared Key (PSK) Mismatch",
                    "severity": "High",
                    "osi_layer": "Data Link (Layer 2)",
                    "finding": f"Client WiFi password ('{c_key}') does not match AP/WLC configured Pre-Shared Key ('{w_key}').",
                    "evidence_snippet": f"WLC PSK: {w_key} | Client Key: {c_key}",
                    "suggested_action": "Update the wireless profile on the client device with the correct WPA2 passphrase."
                }
        return None

    # --- RULE 23: AP SWITCHPORT CONFIGURED AS ACCESS INSTEAD OF TRUNK ---
    def _check_wireless_ap_port_mode(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "Administrative Mode: static access" in show and "SSID" in show and "mapped to VLAN" in show:
            return {
                "rule_id": "RULE-WLAN-02",
                "title": "Switchport Connected to Multi-SSID AP Configured as Access Mode",
                "severity": "High",
                "osi_layer": "Data Link (Layer 2)",
                "finding": "Access Point is broadcasting multi-VLAN SSIDs, but the upstream switch port is set to static access mode instead of trunk mode.",
                "evidence_snippet": "Switchport mode: static access | AP SSID mapped to non-default VLAN",
                "suggested_action": "Reconfigure switch port: 'switchport mode trunk' and allow required wireless VLANs."
            }
        return None

    # --- RULE 24: WIRELESS CLIENT ISOLATION ---
    def _check_wireless_isolation(self, symptom, topo, show, text) -> Optional[Dict[str, Any]]:
        if "Client-to-Client Isolation: ENABLED" in show or "Station Isolation: ENABLED" in show:
            return {
                "rule_id": "RULE-WLAN-03",
                "title": "Wireless Client-to-Client Isolation Enabled",
                "severity": "Medium",
                "osi_layer": "Data Link (Layer 2)",
                "finding": "AP is enforcing station isolation, preventing wireless devices on the same SSID/VLAN from communicating with each other directly.",
                "evidence_snippet": "Client-to-Client Isolation: ENABLED",
                "suggested_action": "Disable client-to-client isolation on the SSID profile if local peer communication is required."
            }
        return None
