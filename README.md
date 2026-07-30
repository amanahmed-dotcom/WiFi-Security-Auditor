# 📶 WiFi Auditor

A structured toolkit for Wi-Fi security auditing, network scanning, handshake capture, and automated cracking analysis. Designed with modular shell scripts, Python analysis modules, and an integrated test suite.

> ⚠️ **Disclaimer:** This tool is intended solely for authorized security audits, penetration testing, and educational purposes. Do not run this against networks without explicit permission.

---

## 📁 Repository Structure

```text
wifi-auditor/
├── analyze/
│   └── crack_handshake.py        # Python script for analyzing & cracking handshakes
├── captures/                      # Directory storing captured target handshakes (.cap/.pcap)
├── logs/                          # Execution and scan log outputs
├── scripts/
│   ├── check_dependencies.sh    # Pre-flight check for required tools (aircrack-ng suite, etc.)
│   ├── monitor_mode.sh          # Toggles network interface into Monitor / Managed mode
│   ├── scan_networks.sh         # Scans surrounding Wi-Fi networks and target APs
│   └── capture_handshake.sh     # Automates target deauth & WPA/WPA2 handshake capture
├── tests/                         # Full integration and unit test suite
│   ├── fixtures/                # Mock binaries for isolated testing
│   ├── test_capture_handshake_integration.sh
│   ├── test_crack_handshake.py
│   └── test_generate_wordlist.py
├── wordlists/
│   ├── generator/
│   │   └── generate_wordlist.py  # Custom targeted wordlist generator
│   ├── common_weak_passwords.txt
│   └── README.md
├── .github/workflows/
│   └── tests.yml                # CI pipeline for automated testing
├── run_all_tests.sh             # Master test runner script
├── LICENSE
└── README.md
