from collections import Counter

from parsing.nmap_parser import parse_nmap_hosts

from security.analyzer import analyze_findings
from security.attack_paths import defensive_guidance
from security.action_plan import create_action_plan
from security.management_intelligence import calculate_infralens_security_index
from security.executive_actions import create_executive_actions

from infrastructure.network_analysis import analyze_network
from infrastructure.host_inventory import create_host_inventory
from infrastructure.topology import generate_topology_notes
from infrastructure.asset_discovery import discover_assets
from infrastructure.asset_inventory import create_asset_inventory
from infrastructure.scan_context import filter_scanner_from_assets

from compliance.nis2_mapper import (
    map_findings_to_nis2,
    calculate_nis2_statistics
)


def run_analysis(input_path, scan_context, enable_nis2: bool = True, *, snapshot: str | None = None):
    parsed = parse_nmap_hosts(input_path, snapshot=snapshot)
    hosts = filter_scanner_from_assets(parsed, scan_context)
    if not hosts:
        return None

    excluded = len(hosts) != len(parsed)
    context = {
        **scan_context,
        "exclude_from_inventory": excluded,
        "note": ("Bestätigtes Prüfgerät aus dem Prüfumfang ausgeschlossen."
                 if excluded else "Kein Host aus dem Prüfumfang ausgeschlossen."),
    }

    addresses = Counter(host["ip"] for host in hosts)
    findings = []
    analyzed_findings = []
    guidance = []
    hosts_with_open_services = []
    nis2_mapping = {} if enable_nis2 else None

    # Hostblöcke getrennt verarbeiten, auch wenn Dienste oder Adressen gleich sind.
    for index, host in enumerate(hosts):
        info = {key: host[key] for key in ("hostname", "ip", "os", "mac")}
        ip = host["ip"]
        host_id = ip if addresses[ip] == 1 else f"{ip} [Block {index + 1}]"
        host["host_id"] = host_id
        observations = [
            {**service, "host_ip": ip, "host_id": host_id, "evidence_type": "observation"}
            for service in host["services"]
        ]
        findings.extend(observations)
        analyzed = analyze_findings([
            item.copy() for item in observations if item["state"] == "open"
        ])
        hosts_with_open_services.append({**host, "services": analyzed})
        analyzed_findings.extend(analyzed)
        paths = defensive_guidance(analyzed)
        guidance.extend({**path, "host_ip": ip, "host_id": host_id} for path in paths)

        network = analyze_network(info)
        inventory = create_host_inventory(info, analyzed)
        inventory["host_id"] = host_id
        if index == 0:
            if host_id != ip:
                info["host_id"] = host_id
            target_info = info
            network_analysis = network
            host_inventory = inventory

        if enable_nis2:
            mapping = map_findings_to_nis2(analyzed, paths, network, inventory)
            for category, items in mapping.items():
                nis2_mapping.setdefault(category, []).extend(items)

    # Die Rohbeobachtungen einschließlich geschlossener Ports stehen in findings.
    assets = [
        {**asset, "host_id": host["host_id"]}
        for host in hosts_with_open_services
        for asset in discover_assets(host["services"], host)
    ]

    asset_inventory = create_asset_inventory(hosts_with_open_services)

    action_plan = create_action_plan(asset_inventory)

    executive_actions = create_executive_actions(action_plan)

    management_intelligence = calculate_infralens_security_index(
        asset_inventory,
        action_plan
    )

    if any(host.get("limited") for host in hosts):
        limit = ("Importgrenze: Nicht unterstützte Protokolle, unvollständige Portzeilen "
                 "oder unklare Zustände wurden nicht bewertet.")
        context["import_limit"] = limit
        management_intelligence["summary"] += " " + limit

    topology_notes = generate_topology_notes(
        target_info,
        host_inventory
    )

    nis2_statistics = calculate_nis2_statistics(nis2_mapping) if enable_nis2 else None

    return {
        "scan_context": context,
        "findings": findings,
        "confirmed_findings": [],
        "analyzed_findings": analyzed_findings,
        "target_info": target_info,
        "attack_paths": guidance,  # Bestehender Schlüssel, ausschließlich Sollmaßnahmen.
        "network_analysis": network_analysis,
        "host_inventory": host_inventory,
        "assets": assets,
        "asset_inventory": asset_inventory,
        "action_plan": action_plan,
        "executive_actions": executive_actions,
        "management_intelligence": management_intelligence,
        "topology_notes": topology_notes,
        "nis2_mapping": nis2_mapping,
        "nis2_statistics": nis2_statistics
    }
