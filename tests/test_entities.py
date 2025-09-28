# -*- coding: utf-8 -*-
import unittest
from core.entities import resolve_title

class TestEntityResolution(unittest.TestCase):
    def test_en_exact(self):
        self.assertEqual(resolve_title("Inception", "en"), "inception_2010")

    def test_ta_translit_to_en(self):
        self.assertEqual(resolve_title("இன்செப்ஷன்", "ta"), "inception_2010")

    def test_si_title_breaking_bad(self):
        self.assertEqual(resolve_title("බ්‍රේකිං බෑඩ්", "si"), "breaking_bad_2008")

    def test_fuzzy(self):
        # small typo
        self.assertEqual(resolve_title("Incepton", "en"), "inception_2010")

if __name__ == "__main__":
    unittest.main()
