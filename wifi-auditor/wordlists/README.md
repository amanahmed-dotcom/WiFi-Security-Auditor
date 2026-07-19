# Wordlist Tooling

Two ways to get a wordlist for the cracking step, plus pointers to the
standard bigger lists the security community actually uses.

## What's included here

### 1. `generator/generate_wordlist.py` - targeted generator (recommended for CTFs)

CTF WiFi passwords are almost always theme-based, not random - built from
the event name, team name, year, or a hint in the challenge description.
This generates realistic human password patterns from keywords you give it:
case variants, leetspeak (`a`→`4`/`@`, `e`→`3`, etc.), common suffixes
(`123`, `!`, `2026`), and keyword combinations.

```bash
python3 generator/generate_wordlist.py \
  --keywords ctfname teamname 2026 \
  --out custom_ctf_wordlist.txt

# from a file of hints, one per line
python3 generator/generate_wordlist.py \
  --keywords-file hints.txt \
  --out custom_ctf_wordlist.txt
```

This is usually far more effective than a huge generic list for CTF-style
challenges, because it's actually targeted at the theme instead of hoping
the password happens to be in a random breach dump.

### 2. `common_weak_passwords.txt` - curated common/weak password list

~90 well-known weak/default passwords (the same content that shows up in
every "worst passwords of the year" list — NCSC, HaveIBeenPwned, etc.
publish these publicly every year for defensive awareness). Useful as a
quick first pass before trying anything bigger, and for testing whether a
network is using an obviously weak default.

## What's NOT included, and why

I'm not bundling a scraped/compiled mass password database ("every
password from the internet"). That would mean aggregating real leaked
credential dumps, which isn't something to build or distribute — it
crosses from "wordlist for testing your own password strength" into
compiling a breach-data corpus, regardless of stated intent.

## Where to get bigger, legitimate lists yourself

These are standard, well-known resources in the security community —
download them directly rather than expecting a bundled copy:

- **rockyou.txt** — the classic ~14M-password list, ships built into Kali
  Linux at `/usr/share/wordlists/rockyou.txt.gz` (just `gunzip` it). If
  you're not on Kali, it's mirrored on GitHub under various
  `rockyou.txt` repos — search for it directly.
- **SecLists** — https://github.com/danielmiessler/SecLists — the
  industry-standard wordlist collection used across pentesting, includes
  `Passwords/Common-Credentials/` with lists of varying size, plus
  username lists, fuzzing payloads, etc. Widely used, actively maintained.
- **Have I Been Pwned's Pwned Passwords** — https://haveibeenpwned.com/Passwords
  — instead of downloading raw leaked passwords, this offers a k-anonymity
  API/downloadable hash-ordered list specifically designed so you can check
  "has this exact password appeared in a breach" without exposing which
  password you're checking. This is the legitimate, privacy-respecting way
  to check password strength against real breach data — worth using
  directly if your goal is "is my password weak," rather than trying to
  crack a specific target.

## Practical CTF approach

1. Read the challenge description/hints carefully first — CTF organizers
   usually leave a clue about the password format (that's part of the puzzle).
2. Try `common_weak_passwords.txt` first — cheap, fast, rules out the obvious.
3. Generate a targeted list with `generate_wordlist.py` using event name,
   team names, and any hint keywords.
4. Only reach for rockyou.txt/SecLists if the above don't work and you
   suspect it's a generic weak-password challenge rather than a themed one.
