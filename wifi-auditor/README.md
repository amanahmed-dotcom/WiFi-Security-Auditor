# WiFi Security Auditor

Orchestrates the standard WPA/WPA2 penetration-testing workflow: put a
wireless adapter into monitor mode → capture a 4-way handshake → crack it
against a wordlist using hashcat or aircrack-ng. This wraps the same
industry-standard tools real pentesters use (`aircrack-ng` suite, `hashcat`,
`hcxtools`) rather than reimplementing WPA cryptography.

## ⚠️ Legal notice — read this before doing anything

**Capturing WiFi traffic, deauthenticating devices, or cracking a password
for any network you do not own or lack explicit written authorization to
test is illegal in essentially every jurisdiction** — this includes
computer misuse laws, wireless communications/radio interference
regulations, and wiretapping statutes, regardless of whether you actually
recover the password. This applies even to open/public WiFi networks you
don't personally own.

**Only ever run this against:**
- A WiFi network you personally own (your home router, a lab AP you set up)
- A network with explicit written authorization for a pentest/bug bounty engagement that specifically covers wireless testing

Deauthentication packets affect **every device connected to that AP**, not
just yours — so even on your own network, expect to briefly kick off any
other devices (phones, laptops, IoT gear) using it at the time.

The handshake capture script requires you to type an exact confirmation
phrase before it will run. Don't script around that gate.

## Hardware requirements

- A wireless adapter that supports **monitor mode** and **packet
  injection**. Most laptop built-in WiFi cards do **not** support this.
  Common chipsets that do: Atheros AR9271, Ralink RT3070/RT5370,
  Realtek RTL8812AU (via aftermarket USB adapters).
- Linux (this uses `airmon-ng`/`airodump-ng`/`aireplay-ng`, which are
  Linux-only tools).

## Setup

```bash
# Debian/Ubuntu
sudo apt install aircrack-ng hashcat hcxtools

chmod +x scripts/*.sh run_all_tests.sh

# Check everything's installed correctly before starting
./scripts/check_dependencies.sh
```

## What's new in this version

- **`scripts/check_dependencies.sh`** — verifies aircrack-ng/hashcat/hcxtools
  are installed before you get partway through a workflow and hit a missing
  binary. Also lists detected wireless interfaces.
- **`--dry-run` mode on `capture_handshake.sh`** — prints the exact commands
  that would run (including deauth) without executing anything, so you can
  audit the tool's behavior before trusting it:
  ```bash
  ./scripts/capture_handshake.sh wlan0mon AA:BB:CC:DD:EE:FF 6 11:22:33:44:55:66 --dry-run
  ```
- **Audit logging** — every run (confirmed, cancelled, dry-run, each deauth
  round) is appended to `logs/audit.log` with a UTC timestamp, so there's a
  record of what actually ran and when.
- **Deauth rate-limiting** — capped at 3 rounds, 10s apart, with early
  stopping once a handshake is detected in the capture, instead of
  hammering the target indefinitely.
- **Real unit tests** (`tests/`) covering the aircrack-ng/hashcat output
  parsing logic and the wordlist generator's edge cases (empty input,
  unicode, long words, missing tools).
- **Stubbed-tool integration test** (`tests/test_capture_handshake_integration.sh`)
  — runs the actual `capture_handshake.sh` script (the real, non-dry-run
  code path) against fake `airodump-ng`/`aireplay-ng`/`aircrack-ng` stubs in
  `tests/fixtures/fake_bin/`. This verifies the rate-limiting, early-stop-on-
  handshake, and audit logging logic actually behaves correctly when
  executed — not just that it reads correctly. It does **not** test real
  RF/wireless behavior; that still requires physical hardware.
- **CI** (`.github/workflows/tests.yml`) — runs the full suite automatically
  on every push/PR.

Run everything with:
```bash
./run_all_tests.sh
```
- **Better error messages** in `crack_handshake.py` for the failure modes
  you'll actually hit: no handshake in the capture (often means the target
  is WPA3, which isn't vulnerable to this attack), empty/corrupt capture
  files, empty wordlists.

## Workflow

### 1. Enable monitor mode

```bash
./scripts/monitor_mode.sh start wlan0
# Note the resulting interface name, often wlan0mon
```

### 2. Scan for your target network

```bash
./scripts/scan_networks.sh wlan0mon 20
# Note your network's BSSID and channel from the output
```

### 3. Capture a handshake (requires typed confirmation)

```bash
# Passive - wait for a natural handshake (a device reconnecting on its own)
./scripts/capture_handshake.sh wlan0mon AA:BB:CC:DD:EE:FF 6

# Active - also deauth a specific client to force a faster reconnect
./scripts/capture_handshake.sh wlan0mon AA:BB:CC:DD:EE:FF 6 11:22:33:44:55:66
```

You'll be prompted to type `I OWN THIS NETWORK` verbatim before anything
runs. Watch the airodump-ng window for a `WPA handshake: <BSSID>` line in
the header — that confirms capture succeeded.

### 4. Crack the captured handshake

```bash
python3 analyze/crack_handshake.py --cap captures/AABBCCDDEEFF_*/capture-01.cap --wordlist wordlists/your_wordlist.txt
```

Auto-selects hashcat (faster, GPU-accelerated) if installed, otherwise
falls back to aircrack-ng (CPU-only). Force one explicitly with
`--engine hashcat` or `--engine aircrack`.

### 5. Disable monitor mode when done

```bash
./scripts/monitor_mode.sh stop wlan0mon
```

## Wordlists

Not included — bring your own. Common choices for auditing your own
network's strength:
- `rockyou.txt` (classic, ~14M common passwords — widely available for
  security research, comes bundled with Kali Linux)
- A custom wordlist targeted at your household's likely password patterns
  (good practice: generate this the same way an attacker doing OSINT would,
  to see how guessable your real password is)

## What a result actually tells you

- **Password found**: your network's passphrase is present in the wordlist
  you used — meaning it's guessable by anyone using that same public list.
  Change to a longer, more random passphrase (WPA2/3 supports up to 63
  characters).
- **Password not found**: only means it's not in *that* wordlist — not
  proof the password is strong. A short/common passphrase might still be
  crackable with a larger list or targeted rules.

## Extending this project

- Add **WPS attack support** (`reaver`/`bully`) for APs with WPS enabled — a
  completely separate, often much weaker attack surface than WPA cracking
  itself.
- Add a **rule-based mutation layer** (hashcat rules) instead of a flat
  wordlist, to test password variants (leetspeak, appended digits, etc.)
- Add **WPA3/SAE** handling notes — WPA3 is not vulnerable to this same
  offline dictionary attack against a captured handshake, which is itself
  a good talking point in a portfolio writeup about *why* WPA3 matters.
- Automate the full workflow (scan → capture → crack) into one script for
  a "quick audit" mode, once you're comfortable with each step manually.

## Disclaimer

Provided for educational purposes and authorized security testing only.
The author(s) are not responsible for misuse. Unauthorized use against
networks you don't own or lack permission to test is illegal.
