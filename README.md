# Linux Fleet Health & Audit Toolkit

A system administration toolkit that audits a server fleet for the
issues a sysadmin triages daily: disk/memory capacity, patch
currency, critical service status, and uptime/reboot backlog -- plus
the live, single-host CLI check you'd actually run over SSH.

## What it does

1. **Fleet-wide audit** (`scripts/system_audit.py`) -- reads a CSV
   inventory and flags:
   - Disk usage: warning at 75%+, critical at 90%+
   - Memory usage: high severity at 85%+
   - Patches overdue by 90+ days
   - Critical services not in a `running` state
   - Uptime of 180+ days (patches may be applied but not active
     until reboot)
2. **Live host health check** (`scripts/health_check.sh`) -- a bash
   script for direct use on a Linux host via SSH or cron, using
   `df`, `free`, `uptime`, and `systemctl` to gather the same
   categories of data in real time
3. **Runbook documentation** (`docs/fleet_health_runbook.md`) -- a
   filled-out triage runbook prioritizing the sample findings by
   urgency (critical service outage first, then capacity, then
   patch/reboot backlog)

## Project structure

```
sysadmin-toolkit/
├── scripts/
│   ├── system_audit.py       # Fleet-wide CSV audit
│   └── health_check.sh       # Live single-host CLI check
├── sample_data/
│   └── server_inventory.csv  # Synthetic 9-host fleet
├── docs/
│   └── fleet_health_runbook.md  # Prioritized remediation runbook
├── tests/
│   └── test_system_audit.py  # Unit tests (pytest)
└── README.md
```

## Usage

```bash
# Fleet-wide audit, human-readable + JSON
python3 scripts/system_audit.py sample_data/server_inventory.csv --json report.json

# Live check on an actual Linux host (run directly on the server)
./scripts/health_check.sh sshd

# Run tests
python3 -m pytest tests/ -v
```

## Sample findings

Auditing the included 9-host inventory surfaces:

- 1 critical service down (`db02`)
- 3 hosts at critical disk usage (90%+), including two still on
  end-of-life CentOS 7
- 3 hosts with patches overdue 90+ days
- 3 hosts with 180+ days of uptime, meaning any already-applied
  patches aren't active until a reboot

Full triage priority and remediation steps are in
`docs/fleet_health_runbook.md`.

## Why this project

This mirrors the recurring, cross-cutting work of a system
administrator: monitoring capacity before it becomes an outage,
keeping patch levels current, verifying critical services are
actually running (not just installed), and knowing that "patched"
doesn't mean "protected" until the host is rebooted.

## Ideas for extending this

- Wire `health_check.sh` output into `system_audit.py`'s input format
  so live hosts feed the same audit pipeline as the CSV
- Add automatic ticket creation (Jira/ServiceNow API) for
  critical-severity findings
- Add historical trending (disk growth rate) to predict when a host
  will hit capacity, not just flag that it already has
- Extend to Windows Server via PowerShell equivalents
  (`Get-PSDrive`, `Get-Service`, `Get-HotFix`)
