"""
test_generate_wordlist.py - Unit tests for wordlists/generator/generate_wordlist.py

Run with: python3 -m unittest tests/test_generate_wordlist.py -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "wordlists", "generator"
))

from generate_wordlist import (
    case_variants, leet_variants, generate_from_keyword, generate_combinations,
)


class TestCaseVariants(unittest.TestCase):

    def test_basic_case_variants(self):
        result = case_variants("hello")
        self.assertIn("hello", result)
        self.assertIn("HELLO", result)
        self.assertIn("Hello", result)

    def test_already_uppercase_input(self):
        result = case_variants("HELLO")
        self.assertIn("hello", result)
        self.assertIn("HELLO", result)


class TestLeetVariants(unittest.TestCase):

    def test_word_with_no_leetable_chars(self):
        # 'xyz' has no letters in LEET_MAP - should just return itself
        result = leet_variants("xyz")
        self.assertEqual(result, {"xyz"})

    def test_word_with_leetable_chars_produces_substitutions(self):
        result = leet_variants("password")
        self.assertIn("password", result)
        # Expect at least one substitution to have occurred
        self.assertGreater(len(result), 1)

    def test_bounded_variant_count_for_long_words(self):
        # Long word with many leetable chars shouldn't explode combinatorially
        long_word = "aeiosaeiosaeiosaeios"
        result = leet_variants(long_word, max_variants=8)
        self.assertLessEqual(len(result), 9)  # max_variants + the fully-substituted version

    def test_empty_string_handled(self):
        result = leet_variants("")
        self.assertEqual(result, {""})


class TestGenerateFromKeyword(unittest.TestCase):

    def test_single_char_keyword(self):
        # Shouldn't crash on a degenerate 1-character keyword
        result = generate_from_keyword("a")
        self.assertTrue(len(result) > 0)

    def test_numeric_keyword(self):
        # Pure digits - no letters to case-vary or leet-substitute
        result = generate_from_keyword("2026")
        self.assertIn("2026", result)

    def test_output_includes_suffixes(self):
        result = generate_from_keyword("test")
        self.assertTrue(any(w.endswith("123") for w in result))
        self.assertTrue(any(w.endswith("2026") for w in result))

    def test_unicode_keyword_does_not_crash(self):
        # Non-ASCII input shouldn't raise - just won't get leet substitutions
        result = generate_from_keyword("café")
        self.assertTrue(len(result) > 0)


class TestGenerateCombinations(unittest.TestCase):

    def test_combines_pairs_of_keywords(self):
        result = generate_combinations(["team", "2026"])
        self.assertTrue(any("team2026" in w for w in result))
        self.assertTrue(any("2026team" in w for w in result))

    def test_single_keyword_produces_no_combinations(self):
        # itertools.permutations of a 1-element list with r=2 -> empty
        result = generate_combinations(["onlyone"])
        self.assertEqual(result, set())

    def test_empty_keyword_list(self):
        result = generate_combinations([])
        self.assertEqual(result, set())


if __name__ == "__main__":
    unittest.main()
