# -*- coding: utf-8 -*-
"""
Tests for new TV-related intents and episode detection (EN • SI • TA)
and a basic integration check via reply_movie_tv().
"""

import unittest
from core.intents import detect_intent
from core.unibot import reply_movie_tv


class TestTVIntents(unittest.TestCase):
    """Unit tests for newly added TV intents."""

    # --- English tests ---

    def test_episode_summary_en(self):
        self.assertEqual(detect_intent("episode 1 summary", "en")[0], "ask_episode_summary")
        self.assertEqual(detect_intent("S1 E2 summary", "en")[0], "ask_episode_summary")
        self.assertEqual(detect_intent("ep 3 plot", "en")[0], "ask_episode_summary")

    def test_episode_name_en(self):
        self.assertEqual(detect_intent("episode 3 name", "en")[0], "ask_episode_name")
        self.assertEqual(detect_intent("E04 title", "en")[0], "ask_episode_name")

    def test_created_by_en(self):
        self.assertEqual(detect_intent("who created Chernobyl", "en")[0], "ask_created_by")
        self.assertEqual(detect_intent("showrunner of Chernobyl", "en")[0], "ask_created_by")

    def test_episode_count_en(self):
        self.assertEqual(detect_intent("how many episodes", "en")[0], "ask_episode_count")
        self.assertEqual(detect_intent("episodes count", "en")[0], "ask_episode_count")

    # --- Sinhala tests ---
    def test_episode_si(self):
        # Sinhala: episode + number + summary/name
        self.assertEqual(detect_intent("කථාංගය 1 සාරාංශය", "si")[0], "ask_episode_summary")
        self.assertEqual(detect_intent("කථාංගය 2 නම", "si")[0], "ask_episode_name")

    # --- Tamil tests ---
    def test_episode_ta(self):
        # Tamil: episode + number + summary/name
        self.assertEqual(detect_intent("அத்தியாயம் 1 சுருக்கம்", "ta")[0], "ask_episode_summary")
        self.assertEqual(detect_intent("அத்தியாயம் 2 பெயர்", "ta")[0], "ask_episode_name")

    # --- Priority behavior ---
    def test_priority_specific_over_generic(self):
        # Ensure specific beats generic 'summary'
        self.assertEqual(detect_intent("episode 5 summary", "en")[0], "ask_episode_summary")
        # Ensure 'created by' doesn't get swallowed by director
        self.assertEqual(detect_intent("who created", "en")[0], "ask_created_by")

    # --- Integration pipeline test ---
    def test_ep_summary_pipeline_en(self):
        ans, _ = reply_movie_tv("Chernobyl episode 2 summary", last_lang="en")
        self.assertTrue(
            "Please Remain Calm" in ans or "Soviet leaders downplay the crisis" in ans,
            msg=f"Unexpected answer: {ans}"
        )


if __name__ == "__main__":
    unittest.main()
