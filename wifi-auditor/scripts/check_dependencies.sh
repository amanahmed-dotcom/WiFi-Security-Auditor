#!/usr/bin/env bash
# check_dependencies.sh - verifies all required tools are installed before
# you get partway through a workflow and hit a missing-binary error.
#
# Usage: ./check_dependencies.sh

set -uo pipefail

REQUIRED_TOOLS=("airmon-ng" "airodump-ng" "aireplay-ng" "aircrack-ng")
OPTIONAL_TOOLS=("hashcat" "hcxpcapngtool")

MISSING_REQUIRED=()
MISSING_OPTIONAL=()

echo "[*] Checking required tools (aircrack-ng suite)..."
for tool in "${REQUIRED_TOOLS[@]}"; do
    if command -v "$tool" &> /dev/null; then
        echo "  [OK] $tool"
    else
        echo "  [MISSING] $tool"
        MISSING_REQUIRED+=("$tool")
    fi
done

echo ""
echo "[*] Checking optional tools (for faster hashcat-based cracking)..."
for tool in "${OPTIONAL_TOOLS[@]}"; do
    if command -v "$tool" &> /dev/null; then
        echo "  [OK] $tool"
    else
        echo "  [MISSING] $tool (will fall back to aircrack-ng)"
        MISSING_OPTIONAL+=("$tool")
    fi
done

echo ""

if [ ${#MISSING_REQUIRED[@]} -gt 0 ]; then
    echo "======================================================================"
    echo " MISSING REQUIRED TOOLS: ${MISSING_REQUIRED[*]}"
    echo "======================================================================"
    echo "Install on Debian/Ubuntu:"
    echo "  sudo apt update && sudo apt install aircrack-ng"
    echo ""
    echo "Install optional (faster cracking) tools:"
    echo "  sudo apt install hashcat hcxtools"
    exit 1
fi

if [ ${#MISSING_OPTIONAL[@]} -gt 0 ]; then
    echo "[*] All required tools present. Optional tools missing: ${MISSING_OPTIONAL[*]}"
    echo "    Install with: sudo apt install hashcat hcxtools"
    echo "[*] You're good to go (will use aircrack-ng for cracking)."
else
    echo "[*] All tools present, including optional hashcat pipeline. You're fully set up."
fi

# Wireless adapter monitor-mode capability check (best-effort, informational only)
echo ""
echo "[*] Wireless interfaces detected:"
if command -v iwconfig &> /dev/null; then
    iwconfig 2>/dev/null | grep -E "^[a-zA-Z0-9]+" | awk '{print "  - " $1}'
    echo "[*] Note: this only lists interfaces - it can't confirm monitor-mode/injection"
    echo "    support from here. Check your adapter's chipset against known-compatible"
    echo "    lists (e.g. Atheros AR9271, Ralink RT3070/RT5370, Realtek RTL8812AU)."
else
    echo "  iwconfig not found - install 'wireless-tools' to list interfaces."
fi
