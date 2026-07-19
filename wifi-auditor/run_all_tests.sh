#!/usr/bin/env bash
# run_all_tests.sh - runs every unit test in tests/ from the project root.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

echo "[*] Running crack_handshake.py tests..."
python3 -m unittest tests.test_crack_handshake -v

echo ""
echo "[*] Running generate_wordlist.py tests..."
python3 -m unittest tests.test_generate_wordlist -v

echo ""
echo "[*] Running capture_handshake.sh integration test (stubbed tools, no real hardware needed)..."
chmod +x tests/test_capture_handshake_integration.sh tests/fixtures/fake_bin/*
./tests/test_capture_handshake_integration.sh

echo ""
echo "[*] All tests completed."
