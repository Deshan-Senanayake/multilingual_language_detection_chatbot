# -*- coding: utf-8 -*-
import unittest
from core.detection import detect_language

class TestTransliteration(unittest.TestCase):
    def test_tamil_vanakkam(self):
        res = detect_language("vanakkam")
        self.assertEqual(res["primary"], "ta")

    def test_sinhala_kohomada(self):
        res = detect_language("kohomada")
        self.assertEqual(res["primary"], "si")

    def test_ambiguous_hello(self):
        res = detect_language("hello")
        # stays en
        self.assertEqual(res["primary"], "en")

if __name__ == "__main__":
    unittest.main()
