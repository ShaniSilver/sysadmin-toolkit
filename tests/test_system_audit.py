"""
test_system_audit.py
Run with: python3 -m pytest tests/ (from project root)
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from system_audit import build_report  # noqa: E402

INVENTORY_CSV = os.path.join(os.path.dirname(__file__), "..", "sample_data", "server_inventory.csv")


def test_total_servers_reviewed():
    report = build_report(INVENTORY_CSV)
    assert report["total_servers_reviewed"] == 9


def test_service_down_detected():
    report = build_report(INVENTORY_CSV)
    flagged = {f["hostname"] for f in report["service_findings"]}
    assert flagged == {"db02"}


def test_disk_critical_vs_warning():
    report = build_report(INVENTORY_CSV)
    critical = {f["hostname"] for f in report["disk_findings"] if f["severity"] == "critical"}
    warning = {f["hostname"] for f in report["disk_findings"] if f["severity"] == "medium"}
    assert "app01" in critical
    assert "backup01" in critical
    assert "web01" in warning
    # lb01 at 40% should not appear at all
    all_flagged = critical | warning
    assert "lb01" not in all_flagged


def test_patch_overdue_detected():
    report = build_report(INVENTORY_CSV)
    flagged = {f["hostname"] for f in report["patch_findings"]}
    assert "app01" in flagged
    assert "backup01" in flagged
    # web01 patched recently, should not be flagged
    assert "web01" not in flagged


def test_reboot_recommended_detected():
    report = build_report(INVENTORY_CSV)
    flagged = {f["hostname"] for f in report["uptime_findings"]}
    assert "app01" in flagged
    # lb01 uptime 12 days, should not be flagged
    assert "lb01" not in flagged
