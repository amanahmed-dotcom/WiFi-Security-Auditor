#!/usr/bin/env python3
"""
generate_wordlist.py - Targeted wordlist generator for CTF/authorized
password audits.

Instead of relying on one giant generic list, this builds a SMALL, targeted
list from keywords you actually know are relevant (event name, team name,
year, hints from the challenge description) and applies common human
password mutation patterns to each one. This mirrors what tools like CeWL
+ hashcat rules do, and is usually far more effective for a CTF than
throwing rockyou.txt at it blind - CTF passwords are almost always
constructed from a theme, not random.

Usage:
  python3 generate_wordlist.py --keywords ctfname teamname 2026 --out custom.txt
  python3 generate_wordlist.py --keywords-file hints.txt --out custom.txt --min-len 8

Mutations applied to each keyword:
  - Case variants: lower, UPPER, Capitalized
  - Leetspeak substitutions: a->4/@, e->3, i->1, o->0, s->5/$
  - Common suffixes: 123, 1234, 12345, !, !!, 2024, 2025, 2026, 01, 007
  - Common prefixes: none, capital first letter
  - Concatenation of any two keywords (e.g. "team"+"2026" -> "team2026")
"""

import argparse
import itertools
import sys

LEET_MAP = {
    "a": ["a", "4", "@"],
    "e": ["e", "3"],
    "i": ["i", "1", "!"],
    "o": ["o", "0"],
    "s": ["s", "5", "$"],
}

COMMON_SUFFIXES = ["", "1", "12", "123", "1234", "12345", "!", "!!", "01", "007",
                   "2023", "2024", "2025", "2026", "#1"]

COMMON_PREFIXES = ["", "!"]


def case_variants(word: str) -> set:
    return {word.lower(), word.upper(), word.capitalize()}


def leet_variants(word: str, max_variants: int = 8) -> set:
    """Generate a bounded number of leetspeak substitutions (full cartesian
    product explodes fast, so we cap it for longer words)."""
    positions = [(i, c.lower()) for i, c in enumerate(word) if c.lower() in LEET_MAP]
    if not positions:
        return {word}

    variants = set()
    # Try substituting each leet-able character one at a time, plus the
    # fully-substituted version - covers the realistic human patterns
    # without a combinatorial explosion for long words.
    variants.add(word)
    for i, c in positions:
        for sub in LEET_MAP[c][1:]:
            chars = list(word)
            chars[i] = sub
            variants.add("".join(chars))
            if len(variants) >= max_variants:
                return variants

    # Fully substituted version (all leetable chars swapped to their first alt)
    full = list(word)
    for i, c in positions:
        full[i] = LEET_MAP[c][1]
    variants.add("".join(full))

    return variants


def generate_from_keyword(keyword: str) -> set:
    results = set()
    for cased in case_variants(keyword):
        for leeted in leet_variants(cased):
            for prefix in COMMON_PREFIXES:
                for suffix in COMMON_SUFFIXES:
                    results.add(f"{prefix}{leeted}{suffix}")
    return results


def generate_combinations(keywords: list) -> set:
    """Concatenate pairs of keywords (e.g. 'team' + 'name' -> 'teamname'),
    since CTF/event passwords are frequently two-word combos."""
    results = set()
    for a, b in itertools.permutations(keywords, 2):
        for suffix in ["", "123", "!", "2026"]:
            results.add(f"{a}{b}{suffix}")
            results.add(f"{a}_{b}{suffix}")
    return results


def main():
    parser = argparse.ArgumentParser(description="Generate a targeted wordlist from known keywords.")
    parser.add_argument("--keywords", nargs="*", default=[], help="Keywords to build variants from")
    parser.add_argument("--keywords-file", help="File with one keyword/hint per line")
    parser.add_argument("--out", required=True, help="Output wordlist path")
    parser.add_argument("--min-len", type=int, default=8, help="WPA2 requires 8+ chars - filters shorter results (default: 8)")
    parser.add_argument("--max-len", type=int, default=63, help="WPA2 max length is 63 chars (default: 63)")
    parser.add_argument("--no-combinations", action="store_true", help="Skip pairwise keyword concatenation")
    args = parser.parse_args()

    keywords = list(args.keywords)
    if args.keywords_file:
        with open(args.keywords_file) as f:
            keywords += [line.strip() for line in f if line.strip()]

    if not keywords:
        print("Error: provide --keywords or --keywords-file", file=sys.stderr)
        sys.exit(1)

    all_results = set()
    for kw in keywords:
        all_results |= generate_from_keyword(kw)

    if not args.no_combinations and len(keywords) > 1:
        all_results |= generate_combinations(keywords)

    filtered = sorted(w for w in all_results if args.min_len <= len(w) <= args.max_len)

    with open(args.out, "w") as f:
        for word in filtered:
            f.write(word + "\n")

    print(f"[*] Generated {len(filtered)} candidate password(s) from {len(keywords)} keyword(s).")
    print(f"[*] Written to {args.out}")


if __name__ == "__main__":
    main()
