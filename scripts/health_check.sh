#!/bin/bash
#
# health_check.sh
#
# Local server health check, meant to run directly on a Linux host
# (via cron or manually) to gather the same metrics system_audit.py
# analyzes from a fleet-wide CSV. Demonstrates the shell/CLI side of
# system administration: disk, memory, service status, and last
# reboot, using standard Linux utilities.
#
# Usage: ./health_check.sh [service_name]
#   Optional service_name defaults to 'ssh'

set -euo pipefail

SERVICE="${1:-ssh}"

echo "=== Health check: $(hostname) -- $(date) ==="
echo

echo "-- Disk usage --"
df -h --output=target,pcent | tail -n +2

echo
echo "-- Memory usage --"
free -h

echo
echo "-- Uptime --"
uptime -p 2>/dev/null || uptime

echo
echo "-- Status of critical service: $SERVICE --"
if command -v systemctl >/dev/null 2>&1; then
    systemctl is-active "$SERVICE" || true
else
    echo "systemctl not available on this system; check manually with 'service $SERVICE status'"
fi

echo
echo "-- Last 5 failed login attempts (if auth.log is readable) --"
if [[ -r /var/log/auth.log ]]; then
    grep "Failed password" /var/log/auth.log | tail -5 || echo "None found"
else
    echo "auth.log not readable or not present on this system"
fi

echo
echo "Health check complete."
