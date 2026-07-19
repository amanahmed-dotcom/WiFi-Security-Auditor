#!/usr/bin/env bash
# scan_networks.sh - list nearby WiFi networks (BSSID, channel, signal, encryption)
# so you can identify YOUR OWN network's BSSID/channel for the capture step.
#
# Usage: ./scan_networks.sh wlan0mon [scan_seconds]

set -euo pipefail

if [ $# -lt 1 ]; then
    echo "Usage: $0 <monitor_interface> [scan_seconds]"
    exit 1
fi

IFACE="$1"
DURATION="${2:-20}"
OUT_PREFIX="/tmp/wifi_scan_$$"

if ! command -v airodump-ng &> /dev/null; then
    echo "Error: airodump-ng not found. Install the aircrack-ng suite."
    exit 1
fi

echo "[*] Scanning for ${DURATION}s on $IFACE. Press Ctrl+C early if you've found your target."
echo "[*] Look for YOUR network's BSSID (MAC) and CH (channel) in the output below."
echo ""

timeout "$DURATION" sudo airodump-ng --write "$OUT_PREFIX" --output-format csv "$IFACE" || true

echo ""
echo "[*] Scan complete. Full results (if you want to review again): ${OUT_PREFIX}-01.csv"
echo "[*] Note the BSSID and channel of YOUR network, then run capture_handshake.sh."
