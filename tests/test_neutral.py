# -*- coding: utf-8 -*-
import unittest
from core.detection import detect_language
from core.routing import choose_language

class TestNeutral(unittest.TestCase):
    def test_ok_inherits_last_lang(self):
        det = detect_language("ok")
        det["text"] = "ok"
        lang = choose_language(det, last_lang="si")
        self.assertEqual(lang, "si")

    def test_emoji_defaults_to_en_if_first(self):
        det = detect_language("👍")
        det["text"] = "👍"
        lang = choose_language(det, last_lang=None)
        self.assertEqual(lang, "en")

    def test_low_confidence_fallback(self):
        det = detect_language("hm")
        det["text"] = "hm"
        lang = choose_language(det, last_lang="ta")
        self.assertEqual(lang, "ta")

if __name__ == "__main__":
    unittest.main()
