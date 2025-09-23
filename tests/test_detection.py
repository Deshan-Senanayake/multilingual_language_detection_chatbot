# -*- coding: utf-8 -*-
import unittest
from core.detection import detect_language, classify_token

class TestDetection(unittest.TestCase):
    def test_si(self):
        res = detect_language("හෙලෝ ඔබට කෙසේද?")
        self.assertIn('si', res['languages'])
        self.assertEqual(res['primary'], 'si')

    def test_ta(self):
        res = detect_language("வணக்கம் நீங்கள் எப்படி இருக்கிறீர்கள்?")
        self.assertIn('ta', res['languages'])
        self.assertEqual(res['primary'], 'ta')

    def test_en(self):
        res = detect_language("Hello, how are you?")
        self.assertIn('en', res['languages'])
        self.assertEqual(res['primary'], 'en')

    def test_mixed(self):
        res = detect_language("Hi ආයුබෝවන්")
        self.assertIn('si', res['languages'])
        self.assertIn('en', res['languages'])
        self.assertEqual(res['primary'], 'en')  # 'Hi' dominates tokens here

if __name__ == "__main__":
    unittest.main()
