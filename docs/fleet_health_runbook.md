# Fleet Health Runbook: Q3 2026 Audit Findings

**Audited by:** [Your Name]
**Scope:** 9-host inventory (`server_inventory.csv`)

## Summary

| Category | Count | Severity |
|---|---|---|
| Critical service down | 1 | Critical |
| Disk critical (90%+) | 3 | Critical |
| Disk warning (75-89%) | 2 | Medium |
| Memory critical (85%+) | 2 | High |
| Patch overdue (90+ days) | 3 | High |
| Reboot recommended (180+ day uptime) | 3 | Medium |

## Immediate actions (Critical)

- **db02**: critical service reported `stopped`. Restart the service
  and check `journalctl -u <service> -n 100` for the root cause before
  declaring it resolved -- a silent crash-loop will just stop again.
- **app01**, **backup01**: disk at 95%/97%. Identify largest
  consumers with `du -sh /* | sort -rh | head`, clear old logs/backups,
  and set up log rotation if not already configured.
- **web02**: disk at 91%. Same triage as above; lower priority than
  app01/backup01 but should be handled same day.

## This week (High)

- **app01**: 267 days since last patch, running CentOS 7 (EOL --
  worth flagging for OS migration planning, not just patching).
- **backup01**: 188 days since last patch.
- **db01**: 134 days since last patch and 90% memory utilization --
  investigate whether the two are related (e.g. a memory leak fixed
  in a newer patch version).

## This month (Medium)

- **app01**, **db01**, **backup01**: uptime of 365/210/300 days
  respectively. Long uptime without reboot means any pending kernel
  or library patches aren't actually active yet, even if the patch
  was applied. Schedule maintenance windows to reboot after patching.
- **web01**, **db01**: disk in the 75-89% warning band -- not urgent
  but should be addressed before they cross into critical.

## Notes on CentOS 7 hosts

`app01` and `app02` are still on CentOS 7, which reached end-of-life
support. Recommend prioritizing migration to a supported distribution
independent of the patch-currency finding above -- patching an EOL OS
only goes so far.

---
*This runbook reflects standard system administration triage
priorities: service availability first, then capacity (disk/memory),
then patch currency and maintenance windows.*
