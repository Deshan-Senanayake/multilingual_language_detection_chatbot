# -*- coding: utf-8 -*-
import unittest
from core.unibot import reply_movie_tv

class TestIntegration(unittest.TestCase):
    def test_director_en(self):
        ans, _ = reply_movie_tv("Who directed Inception?", None)
        self.assertIn("Christopher Nolan", ans)

    def test_summary_ta(self):
        ans, _ = reply_movie_tv("இன்செப்ஷன் கதை சொல்லுங்கள்", None)
        self.assertTrue(len(ans) > 0)

    def test_tv_seasons_en(self):
        ans, _ = reply_movie_tv("Breaking Bad seasons", None)
        self.assertIn("Seasons", ans)

if __name__ == "__main__":
    unittest.main()
