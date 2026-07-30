# 📡 WiFi Auditor

### Structured Wi-Fi Security Auditing & Network Analysis Toolkit

A modular toolkit designed for **authorized Wi-Fi security assessments, network auditing, and educational security research**.

The project combines **Bash automation scripts**, **Python analysis modules**, and an integrated **test suite** to provide a structured workflow for wireless security auditing.

> ⚠️ **Disclaimer:** This project is intended solely for **authorized security audits, penetration testing, and educational purposes**. Only use it on networks and systems that you own or have explicit permission to test.

---

# ✨ Features

* 📡 Wireless network auditing
* 🔍 Wi-Fi interface management
* 🛠️ Monitor-mode management
* 📊 Network discovery and analysis
* 📁 Capture file management
* 🐍 Python-based analysis modules
* 📝 Structured logging
* 🧪 Automated unit and integration tests
* 🤖 GitHub Actions CI testing
* 📚 Custom wordlist generation for authorized security testing
* 🧩 Modular Bash and Python architecture

---

# 🏗️ Architecture

```text
                     ┌──────────────────────┐
                     │    Wi-Fi Adapter     │
                     └──────────┬───────────┘
                                │
                                ▼
                     ┌──────────────────────┐
                     │  Interface Manager   │
                     │                      │
                     │  Monitor / Managed   │
                     └──────────┬───────────┘
                                │
                                ▼
                     ┌──────────────────────┐
                     │   Network Scanner    │
                     │                      │
                     │  Wireless Discovery  │
                     └──────────┬───────────┘
                                │
                                ▼
                     ┌──────────────────────┐
                     │    Capture Module    │
                     │                      │
                     │ Authorized Testing   │
                     └──────────┬───────────┘
                                │
                                ▼
              ┌─────────────────┴─────────────────┐
              │                                   │
              ▼                                   ▼
      ┌───────────────┐                   ┌───────────────┐
      │ Python Modules│                   │     Logs      │
      │               │                   │               │
      │ Analysis      │                   │ Scan Results  │
      │ Processing    │                   │ Test Results  │
      └───────┬───────┘                   └───────────────┘
              │
              ▼
      ┌─────────────────┐
      │ Security Report │
      └─────────────────┘
```

---

# 📁 Repository Structure

```text
wifi-auditor/
│
├── analyze/
│   └── crack_handshake.py
│       # Python module for authorized analysis
│
├── captures/
│   # Stores authorized capture files
│
├── logs/
│   # Stores execution and scan logs
│
├── scripts/
│   ├── check_dependencies.sh
│   │   # Checks required dependencies
│   │
│   ├── monitor_mode.sh
│   │   # Manages wireless interface modes
│   │
│   ├── scan_networks.sh
│   │   # Performs wireless network discovery
│   │
│   └── capture_handshake.sh
│       # Automates authorized capture workflows
│
├── tests/
│   ├── fixtures/
│   │   # Mock binaries for isolated testing
│   │
│   ├── test_capture_handshake_integration.sh
│   │   # Capture workflow integration tests
│   │
│   ├── test_crack_handshake.py
│   │   # Analysis module tests
│   │
│   └── test_generate_wordlist.py
│       # Wordlist generator tests
│
├── wordlists/
│   ├── generator/
│   │   └── generate_wordlist.py
│   │       # Generates targeted test data
│   │
│   ├── common_weak_passwords.txt
│   │   # Common password test dataset
│   │
│   └── README.md
│       # Wordlist documentation
│
├── .github/
│   └── workflows/
│       └── tests.yml
│           # Automated CI testing
│
├── run_all_tests.sh
│   # Master test runner
│
├── LICENSE
│
└── README.md
```

---

# 🛠️ Requirements

The project is designed for a Linux environment.

You will need:

* Linux
* Python 3
* Python `pip`
* Git
* `aircrack-ng` suite
* `iw`
* `wireless-tools`
* A compatible wireless adapter for authorized wireless testing

---

# 🚀 Installation

## Step 1 — Update Package Lists

**What it does:** Refreshes your Linux system's package information.

```bash
sudo apt update
```

---

## Step 2 — Install Dependencies

**What it does:** Installs the tools required by the project.

```bash
sudo apt install -y aircrack-ng iw wireless-tools python3 python3-pip git
```

These packages provide:

| Package          | Purpose                             |
| ---------------- | ----------------------------------- |
| `aircrack-ng`    | Wireless security auditing toolkit  |
| `iw`             | Linux wireless interface management |
| `wireless-tools` | Legacy wireless utilities           |
| `python3`        | Runs Python analysis modules        |
| `python3-pip`    | Installs Python packages            |
| `git`            | Downloads the project repository    |

---

## Step 3 — Clone the Repository

**What it does:** Downloads the project from GitHub and enters the project directory.

```bash
git clone <YOUR_REPOSITORY_URL>
cd wifi-auditor
```

---

## Step 4 — Make Scripts Executable

**What it does:** Gives execution permission to the project's shell scripts and test runner.

```bash
chmod +x scripts/*.sh run_all_tests.sh
```

---

# ✅ Verify Installation

## Check Dependencies

**What it does:** Runs the built-in dependency checker to verify that required tools are available.

```bash
./scripts/check_dependencies.sh
```

If everything is installed correctly, the dependency checker should report the required tools as available.

---

# 🧪 Run the Test Suite

The project includes unit tests, integration tests, and test fixtures.

## Run All Tests

**What it does:** Executes the complete automated test suite.

```bash
./run_all_tests.sh
```

The test suite is designed to verify:

* 🐍 Python modules
* 🐚 Shell scripts
* 🔗 Integration workflows
* 🧩 Test fixtures
* 📚 Wordlist generation logic

---

# 🧩 Testing Architecture

The project uses multiple levels of testing.

```text
                    Test Suite
                        │
             ┌──────────┴──────────┐
             │                     │
             ▼                     ▼
       Python Tests          Shell Tests
             │                     │
             ▼                     ▼
     Module Validation      Script Validation
             │                     │
             └──────────┬──────────┘
                        │
                        ▼
               Integration Tests
                        │
                        ▼
                  CI Pipeline
```

The GitHub Actions workflow automatically runs the project's tests when changes are pushed to the repository.

---

# 📊 Logging

The project stores execution information in:

```text
logs/
```

Logs can be useful for:

* Reviewing test execution
* Troubleshooting scripts
* Auditing authorized assessments
* Investigating unexpected behavior

---

# 📡 Capture Management

Authorized capture files are stored in:

```text
captures/
```

Keep capture files secure because they may contain sensitive information about wireless networks.

Do not commit sensitive captures to a public GitHub repository.

Consider adding sensitive files to `.gitignore`:

```gitignore
captures/*
logs/*
*.cap
*.pcap
```

---

# 🔐 Security & Privacy

When working with wireless security data:

* Only test networks you own or have explicit permission to assess.
* Do not publish captured network data.
* Do not commit credentials or sensitive information.
* Keep test captures in private storage.
* Remove sensitive data before sharing project examples.
* Use dedicated test networks for development whenever possible.

---

# 🧪 Recommended Development Workflow

For contributors and developers, the recommended workflow is:

```text
1. Clone Repository
        │
        ▼
2. Install Dependencies
        │
        ▼
3. Check Dependencies
        │
        ▼
4. Run Test Suite
        │
        ▼
5. Develop / Modify Code
        │
        ▼
6. Run Tests Again
        │
        ▼
7. Review Logs
        │
        ▼
8. Submit Changes
```

---

# 🤖 Continuous Integration

The project includes GitHub Actions:

```text
.github/workflows/tests.yml
```

The CI pipeline helps ensure that changes do not break existing functionality.

A typical workflow is:

```text
Git Push
   │
   ▼
GitHub Actions
   │
   ▼
Install Dependencies
   │
   ▼
Run Tests
   │
   ▼
Test Results
```

---

# 🔮 Future Improvements

Potential improvements include:

* [ ] Improved wireless adapter detection
* [ ] Better error handling
* [ ] Structured JSON logging
* [ ] HTML security reports
* [ ] Automated audit summaries
* [ ] Better test coverage
* [ ] More CI platforms
* [ ] Configuration file support
* [ ] Interactive CLI interface
* [ ] Improved documentation
* [ ] Safer test-environment automation
* [ ] Integration with defensive security reporting tools

---

# 🎯 Learning Objectives

This project can help developers and security students learn about:

* Linux wireless interfaces
* Wi-Fi security concepts
* Bash scripting
* Python automation
* Network auditing workflows
* Modular security tooling
* Automated testing
* CI/CD for security projects
* Defensive wireless security

---

# ⚠️ Responsible Use

This software is intended for:

✅ Authorized security assessments
✅ Educational labs
✅ Personal test networks
✅ Defensive security research
✅ Controlled penetration-testing environments

Do **not** use this project against networks or systems without explicit authorization.

Unauthorized access to wireless networks may be illegal and can cause serious harm.

---

# 📄 License

See the `LICENSE` file for the terms under which this project is distributed.

---

# ⭐ Contributing

Contributions are welcome.

Before submitting changes:

```bash
./run_all_tests.sh
```

Please ensure that tests pass before opening a pull request.

---

# 🛡️ Final Note

**WiFi Auditor** is built to provide a structured foundation for learning and performing authorized wireless security assessments.

Use it responsibly, test only with permission, and always follow applicable laws and security policies.

**Learn. Audit. Secure. 🔐**
