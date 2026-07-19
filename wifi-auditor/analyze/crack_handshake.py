#!/usr/bin/env python3
"""
crack_handshake.py - Orchestrates dictionary cracking of a captured WPA/WPA2
handshake (.cap file) against a wordlist, using either:
  - hashcat (fast, GPU-accelerated, needs conversion to .hc22000 via hcxpcapngtool)
  - aircrack-ng (slower, CPU-only, works directly on the .cap file)

This is orchestration only - all the actual cryptographic cracking work is
done by hashcat/aircrack-ng, exactly like calling any other CLI tool.

Usage:
  python3 crack_handshake.py --cap capture-01.cap --wordlist rockyou.txt
  python3 crack_handshake.py --cap capture-01.cap --wordlist rockyou.txt --engine aircrack
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def tool_available(name: str) -> bool:
    return shutil.which(name) is not None


def crack_with_aircrack(cap_path: str, wordlist_path: str, bssid: str | None) -> dict:
    if not tool_available("aircrack-ng"):
        return {"engine": "aircrack-ng", "error": "aircrack-ng not installed"}

    cmd = ["aircrack-ng", "-w", wordlist_path]
    if bssid:
        cmd += ["-b", bssid]
    cmd.append(cap_path)

    print(f"[*] Running: {' '.join(cmd)}")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    output = proc.stdout + proc.stderr

    if "No networks found" in output or "0 handshake" in output:
        return {
            "engine": "aircrack-ng",
            "password_found": None,
            "error": "No WPA handshake found in this capture. Common causes: target uses "
                     "WPA3/SAE (not vulnerable to this offline attack), the capture ended "
                     "before a client (re)connected, or the wrong BSSID/channel was captured.",
            "raw_output_tail": output[-2000:],
        }

    found_password = None
    for line in output.splitlines():
        if "KEY FOUND" in line:
            # Typical line: "KEY FOUND! [ somepassword123 ]"
            start = line.find("[")
            end = line.find("]")
            if start != -1 and end != -1:
                found_password = line[start + 1:end].strip()

    return {
        "engine": "aircrack-ng",
        "password_found": found_password,
        "raw_output_tail": output[-2000:],
    }


def crack_with_hashcat(cap_path: str, wordlist_path: str) -> dict:
    if not tool_available("hashcat"):
        return {"engine": "hashcat", "error": "hashcat not installed"}
    if not tool_available("hcxpcapngtool"):
        return {
            "engine": "hashcat",
            "error": "hcxpcapngtool not installed (part of hcxtools - needed to convert .cap to .hc22000)",
        }

    with tempfile.TemporaryDirectory() as tmp:
        hc22000_path = os.path.join(tmp, "handshake.hc22000")
        potfile_path = os.path.join(tmp, "hashcat.potfile")

        convert_cmd = ["hcxpcapngtool", "-o", hc22000_path, cap_path]
        print(f"[*] Converting capture: {' '.join(convert_cmd)}")
        conv = subprocess.run(convert_cmd, capture_output=True, text=True)
        if not os.path.isfile(hc22000_path):
            return {"engine": "hashcat", "error": f"Conversion failed: {conv.stdout}{conv.stderr}"}

        crack_cmd = [
            "hashcat", "-m", "22000", hc22000_path, wordlist_path,
            "--potfile-path", potfile_path, "--quiet",
        ]
        print(f"[*] Running: {' '.join(crack_cmd)}")
        subprocess.run(crack_cmd, capture_output=True, text=True)

        # Query hashcat's own potfile for the recovered plaintext, if any
        show_cmd = ["hashcat", "-m", "22000", hc22000_path, "--show", "--potfile-path", potfile_path]
        show = subprocess.run(show_cmd, capture_output=True, text=True)

        found_password = None
        if show.stdout.strip():
            # Format: hash:essid:mac_ap:mac_client:password
            parts = show.stdout.strip().split(":")
            if len(parts) >= 1:
                found_password = parts[-1]

        return {
            "engine": "hashcat",
            "password_found": found_password,
            "raw_show_output": show.stdout,
        }


def main():
    parser = argparse.ArgumentParser(description="Crack a captured WPA/WPA2 handshake against a wordlist.")
    parser.add_argument("--cap", required=True, help="Path to the captured .cap file")
    parser.add_argument("--wordlist", required=True, help="Path to the wordlist file")
    parser.add_argument("--engine", choices=["hashcat", "aircrack", "auto"], default="auto",
                         help="Which cracking engine to use (default: auto - prefers hashcat if available)")
    parser.add_argument("--bssid", help="Target BSSID (helps aircrack-ng disambiguate multiple networks in the capture)")
    args = parser.parse_args()

    if not os.path.isfile(args.cap):
        print(f"Error: capture file not found: {args.cap}", file=sys.stderr)
        sys.exit(1)
    if os.path.getsize(args.cap) < 100:
        print(f"Error: capture file '{args.cap}' is suspiciously small "
              f"({os.path.getsize(args.cap)} bytes) - likely empty or corrupt. "
              f"Re-run the capture and confirm a handshake was actually seen.", file=sys.stderr)
        sys.exit(1)
    if not os.path.isfile(args.wordlist):
        print(f"Error: wordlist not found: {args.wordlist}", file=sys.stderr)
        sys.exit(1)
    if os.path.getsize(args.wordlist) == 0:
        print(f"Error: wordlist '{args.wordlist}' is empty.", file=sys.stderr)
        sys.exit(1)

    engine = args.engine
    if engine == "auto":
        engine = "hashcat" if tool_available("hashcat") and tool_available("hcxpcapngtool") else "aircrack"

    print(f"[*] Using engine: {engine}")

    if engine == "hashcat":
        result = crack_with_hashcat(args.cap, args.wordlist)
    else:
        result = crack_with_aircrack(args.cap, args.wordlist, args.bssid)

    print()
    if result.get("error"):
        print(f"[!] {result['error']}")
        sys.exit(1)

    if result.get("password_found"):
        print(f"[+] PASSWORD FOUND: {result['password_found']}")
    else:
        print("[-] Password not found in this wordlist. Try a larger/targeted wordlist.")


if __name__ == "__main__":
    main()
