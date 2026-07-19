#!/usr/bin/env bash
# monitor_mode.sh - toggle a wireless interface into/out of monitor mode.
#
# Requires: aircrack-ng suite (specifically airmon-ng), a wireless adapter
# that supports monitor mode + packet injection (e.g. most Atheros/Ralink
# chipsets - onboard laptop WiFi cards usually do NOT support this).
#
# Usage:
#   ./monitor_mode.sh start wlan0
#   ./monitor_mode.sh stop wlan0mon

set -euo pipefail

if [ $# -ne 2 ]; then
    echo "Usage: $0 [start|stop] <interface>"
    exit 1
fi

ACTION="$1"
IFACE="$2"

if ! command -v airmon-ng &> /dev/null; then
    echo "Error: airmon-ng not found. Install the aircrack-ng suite:"
    echo "  Debian/Ubuntu: sudo apt install aircrack-ng"
    exit 1
fi

case "$ACTION" in
    start)
        echo "[*] Killing processes that may interfere (NetworkManager, wpa_supplicant)..."
        sudo airmon-ng check kill
        echo "[*] Enabling monitor mode on $IFACE..."
        sudo airmon-ng start "$IFACE"
        echo "[*] Done. Run 'iwconfig' to confirm the new monitor interface name (often ${IFACE}mon)."
        ;;
    stop)
        echo "[*] Disabling monitor mode on $IFACE..."
        sudo airmon-ng stop "$IFACE"
        echo "[*] Restarting NetworkManager..."
        sudo systemctl restart NetworkManager 2>/dev/null || true
        ;;
    *)
        echo "Unknown action: $ACTION (expected 'start' or 'stop')"
        exit 1
        ;;
esac
