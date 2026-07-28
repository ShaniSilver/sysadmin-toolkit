#!/usr/bin/env python3
"""
system_audit.py

A Linux fleet health/audit tool modeling the routine checks a system
administrator runs across a server inventory: disk and memory
thresholds, patch currency, critical service status, and uptime
(reboot/patch backlog risk).

Usage:
    python3 system_audit.py ../sample_data/server_inventory.csv
    python3 system_audit.py ../sample_data/server_inventory.csv --json report.json
"""

import argparse
import csv
import json
from datetime import datetime

DISK_WARN_PCT = 75
DISK_CRIT_PCT = 90
MEM_CRIT_PCT = 85
PATCH_STALE_DAYS = 90
UPTIME_REBOOT_FLAG_DAYS = 180
REFERENCE_DATE = datetime(2026, 7, 27)


def load_inventory(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def check_disk_usage(servers):
    findings = []
    for s in servers:
        pct = int(s["disk_used_pct"])
        if pct >= DISK_CRIT_PCT:
            findings.append({"type": "disk_critical", "hostname": s["hostname"], "disk_used_pct": pct, "severity": "critical"})
        elif pct >= DISK_WARN_PCT:
            findings.append({"type": "disk_warning", "hostname": s["hostname"], "disk_used_pct": pct, "severity": "medium"})
    return findings


def check_memory_usage(servers):
    findings = []
    for s in servers:
        pct = int(s["mem_used_pct"])
        if pct >= MEM_CRIT_PCT:
            findings.append({"type": "memory_critical", "hostname": s["hostname"], "mem_used_pct": pct, "severity": "high"})
    return findings


def check_patch_currency(servers):
    findings = []
    for s in servers:
        last_patched = datetime.strptime(s["last_patched"], "%Y-%m-%d")
        days_since = (REFERENCE_DATE - last_patched).days
        if days_since >= PATCH_STALE_DAYS:
            findings.append(
                {
                    "type": "patch_overdue",
                    "hostname": s["hostname"],
                    "last_patched": s["last_patched"],
                    "days_since_patch": days_since,
                    "severity": "high",
                }
            )
    return findings


def check_service_status(servers):
    findings = []
    for s in servers:
        if s["critical_service_status"] != "running":
            findings.append(
                {
                    "type": "service_down",
                    "hostname": s["hostname"],
                    "status": s["critical_service_status"],
                    "severity": "critical",
                }
            )
    return findings


def check_uptime(servers):
    findings = []
    for s in servers:
        uptime = int(s["uptime_days"])
        if uptime >= UPTIME_REBOOT_FLAG_DAYS:
            findings.append(
                {
                    "type": "reboot_recommended",
                    "hostname": s["hostname"],
                    "uptime_days": uptime,
                    "severity": "medium",
                }
            )
    return findings


def build_report(path):
    servers = load_inventory(path)
    report = {
        "total_servers_reviewed": len(servers),
        "disk_findings": check_disk_usage(servers),
        "memory_findings": check_memory_usage(servers),
        "patch_findings": check_patch_currency(servers),
        "service_findings": check_service_status(servers),
        "uptime_findings": check_uptime(servers),
    }
    report["total_findings"] = sum(
        len(report[k])
        for k in ("disk_findings", "memory_findings", "patch_findings", "service_findings", "uptime_findings")
    )
    return report


def print_human_readable(report):
    print(f"\n=== System Audit Report ===")
    print(f"Servers reviewed: {report['total_servers_reviewed']}")
    print(f"Total findings: {report['total_findings']}\n")

    if report["service_findings"]:
        print("[CRITICAL] Critical services not running:")
        for f in report["service_findings"]:
            print(f"  - {f['hostname']}: status={f['status']}")

    if report["disk_findings"]:
        print("\n[CRITICAL/MEDIUM] Disk usage:")
        for f in report["disk_findings"]:
            print(f"  - {f['hostname']}: {f['disk_used_pct']}% used ({f['severity']})")

    if report["memory_findings"]:
        print("\n[HIGH] Memory usage:")
        for f in report["memory_findings"]:
            print(f"  - {f['hostname']}: {f['mem_used_pct']}% used")

    if report["patch_findings"]:
        print("\n[HIGH] Patch overdue (90+ days):")
        for f in report["patch_findings"]:
            print(f"  - {f['hostname']}: last patched {f['last_patched']} ({f['days_since_patch']} days ago)")

    if report["uptime_findings"]:
        print("\n[MEDIUM] Reboot recommended (180+ days uptime -- patch backlog risk):")
        for f in report["uptime_findings"]:
            print(f"  - {f['hostname']}: {f['uptime_days']} days uptime")

    if report["total_findings"] == 0:
        print("No findings. Fleet is healthy.")
    print()


def main():
    parser = argparse.ArgumentParser(description="Audit a server inventory CSV for common sysadmin risk indicators.")
    parser.add_argument("inventory_csv", help="Path to server_inventory.csv")
    parser.add_argument("--json", help="Optional path to write JSON report", default=None)
    args = parser.parse_args()

    report = build_report(args.inventory_csv)
    print_human_readable(report)

    if args.json:
        with open(args.json, "w") as f:
            json.dump(report, f, indent=2, default=str)
        print(f"JSON report written to {args.json}")


if __name__ == "__main__":
    main()
