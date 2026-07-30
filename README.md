# 📶 WiFi Auditor

A structured toolkit for Wi-Fi security auditing, network scanning, handshake capture, and automated cracking analysis. Designed with modular shell scripts, Python analysis modules, and an integrated test suite.

> ⚠️ **Disclaimer:** This tool is intended solely for authorized security audits, penetration testing, and educational purposes. Do not run this against networks without explicit permission.


Step 1: Update your package list

```Bash
sudo apt update```

Step 2: Install required system tools and dependencies
What it does: Installs aircrack-ng (the suite used by your scripts for wireless auditing), iw and wireless-tools (for managing Wi-Fi interfaces and monitor mode), Python 3 (to run your analysis scripts), and git (to clone the repo).

```Bash
sudo apt install -y aircrack-ng iw wireless-tools python3 python3-pip git```

Step 3: Clone your repository and enter the directory
What it does: Downloads your wifi-auditor project files from GitHub onto your machine and moves your terminal inside the project folder. 

```Bash
git clone https://github.com/your-username/wifi-auditor.git
cd wifi-auditor```

Step 4: Make the scripts executable
What it does: Gives Linux permission to run all .sh scripts inside the scripts/ folder and the run_all_tests.sh test runner as executable programs.

```Bash
chmod +x scripts/*.sh run_all_tests.sh```

Step 5: Verify the installation
What it does: Executes your project's built-in dependency checker to verify that all required tools (aircrack-ng, airodump-ng, etc.) are installed correctly and ready to use.

```Bash
./scripts/check_dependencies.sh```

Optional Step: Run all tests
What it does: Runs your integrated test suite to ensure the Python modules and shell integration scripts are working properly on your machine.

```Bash
./run_all_tests.sh```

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
