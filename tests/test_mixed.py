# -*- coding: utf-8 -*-
import unittest
from core.detection import detect_language
from core.routing import choose_language

class TestMixedDominance(unittest.TestCase):
    def test_hi_ayubowan_prefers_si(self):
        det = detect_language("Hi ආයුබෝවන්")
        lang = choose_language(det, last_lang=None)
        self.assertEqual(lang, "si")

    def test_vanakkam_good_morning_prefers_ta(self):
        det = detect_language("vanakkam Good morning")
        lang = choose_language(det, last_lang=None)
        self.assertEqual(lang, "ta")

    def test_tie_uses_last_lang(self):
        # simulate ambiguous tie: no local scripts, but last_lang persists
        det = detect_language("ok")  # english only
        lang = choose_language(det, last_lang="si")
        self.assertEqual(lang, "si")

if __name__ == "__main__":
    unittest.main()
