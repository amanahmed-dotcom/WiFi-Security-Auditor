"""
test_crack_handshake.py - Unit tests for the aircrack-ng/hashcat output
parsing logic in analyze/crack_handshake.py.

Run with: python3 -m unittest tests/test_crack_handshake.py -v
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analyze"))

from crack_handshake import crack_with_aircrack, crack_with_hashcat


class TestAircrackParsing(unittest.TestCase):

    def test_key_found_extracted_correctly(self):
        fake_output = (
            "Aircrack-ng 1.7\n\n"
            "      [00:00:12] 4521/9822720 keys tested (376.58 k/s)\n\n"
            "      Time left: 7 hours, 14 minutes, 3 seconds     0.05%\n\n"
            "                        KEY FOUND! [ letmein123 ]\n\n"
            "Master Key     : 11 22 33 ...\n"
        )
        with mock.patch("shutil.which", return_value="/usr/bin/aircrack-ng"), \
             mock.patch("subprocess.run") as m:
            m.return_value = mock.Mock(stdout=fake_output, stderr="", returncode=0)
            result = crack_with_aircrack("fake.cap", "fake_wordlist.txt", None)
            self.assertEqual(result["password_found"], "letmein123")

    def test_key_found_with_special_characters(self):
        fake_output = "                        KEY FOUND! [ P@ssw0rd!! ]\n"
        with mock.patch("shutil.which", return_value="/usr/bin/aircrack-ng"), \
             mock.patch("subprocess.run") as m:
            m.return_value = mock.Mock(stdout=fake_output, stderr="", returncode=0)
            result = crack_with_aircrack("fake.cap", "fake_wordlist.txt", None)
            self.assertEqual(result["password_found"], "P@ssw0rd!!")

    def test_no_key_found_returns_none(self):
        fake_output = (
            "Aircrack-ng 1.7\n\n"
            "      [00:05:00] 9822720/9822720 keys tested (327.42 k/s)\n\n"
            "      Passphrase not in dictionary\n"
        )
        with mock.patch("shutil.which", return_value="/usr/bin/aircrack-ng"), \
             mock.patch("subprocess.run") as m:
            m.return_value = mock.Mock(stdout=fake_output, stderr="", returncode=0)
            result = crack_with_aircrack("fake.cap", "fake_wordlist.txt", None)
            self.assertIsNone(result["password_found"])

    def test_missing_tool_reports_error(self):
        with mock.patch("shutil.which", return_value=None):
            result = crack_with_aircrack("fake.cap", "fake_wordlist.txt", None)
            self.assertIn("error", result)
            self.assertIsNone(result.get("password_found"))

    def test_bssid_flag_included_when_provided(self):
        with mock.patch("shutil.which", return_value="/usr/bin/aircrack-ng"), \
             mock.patch("subprocess.run") as m:
            m.return_value = mock.Mock(stdout="", stderr="", returncode=0)
            crack_with_aircrack("fake.cap", "fake_wordlist.txt", "AA:BB:CC:DD:EE:FF")
            called_cmd = m.call_args[0][0]
            self.assertIn("-b", called_cmd)
            self.assertIn("AA:BB:CC:DD:EE:FF", called_cmd)


class TestHashcatParsing(unittest.TestCase):

    def test_missing_hashcat_reports_error(self):
        with mock.patch("shutil.which", return_value=None):
            result = crack_with_hashcat("fake.cap", "fake_wordlist.txt")
            self.assertIn("error", result)
            self.assertIn("hashcat", result["error"])

    def test_missing_hcxpcapngtool_reports_error(self):
        def fake_which(name):
            return "/usr/bin/hashcat" if name == "hashcat" else None

        with mock.patch("shutil.which", side_effect=fake_which):
            result = crack_with_hashcat("fake.cap", "fake_wordlist.txt")
            self.assertIn("error", result)
            self.assertIn("hcxpcapngtool", result["error"])

    def test_password_extracted_from_show_output(self):
        # hashcat --show format: hash:essid:mac_ap:mac_client:password
        fake_show_output = "a1b2c3...:MyWiFi:aabbccddeeff:112233445566:supersecret1\n"

        def fake_which(name):
            return f"/usr/bin/{name}"

        with mock.patch("shutil.which", side_effect=fake_which), \
             mock.patch("os.path.isfile", return_value=True), \
             mock.patch("subprocess.run") as m:
            # First call = conversion, second = crack, third = --show
            m.side_effect = [
                mock.Mock(stdout="", stderr="", returncode=0),   # hcxpcapngtool
                mock.Mock(stdout="", stderr="", returncode=0),   # hashcat crack
                mock.Mock(stdout=fake_show_output, stderr="", returncode=0),  # hashcat --show
            ]
            result = crack_with_hashcat("fake.cap", "fake_wordlist.txt")
            self.assertEqual(result["password_found"], "supersecret1")


if __name__ == "__main__":
    unittest.main()
