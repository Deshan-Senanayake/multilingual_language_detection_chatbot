# -*- coding: utf-8 -*-
import unittest
from core.intents import detect_intent, detect_intent_any_lang, list_intents

class TestIntents(unittest.TestCase):
    def test_registry_contains_all(self):
        expected = {
            "ask_summary","ask_director","ask_cast","ask_genre","ask_runtime",
            "ask_release_date","ask_ratings","ask_awards","ask_production",
            "ask_seasons","ask_episodes"
        }
        self.assertTrue(expected.issubset(set(list_intents())))

    # ---------- EN ----------
    def test_en_director(self):
        intent, pat = detect_intent("Who directed Inception?", "en")
        self.assertEqual(intent, "ask_director")
        self.assertIsNotNone(pat)

    def test_en_cast(self):
        intent, _ = detect_intent("Show me the cast of Breaking Bad", "en")
        self.assertEqual(intent, "ask_cast")

    def test_en_summary(self):
        intent, _ = detect_intent("Tell me the plot / summary", "en")
        self.assertEqual(intent, "ask_summary")

    def test_en_runtime(self):
        intent, _ = detect_intent("What's the runtime?", "en")
        self.assertEqual(intent, "ask_runtime")

    def test_en_release(self):
        intent, _ = detect_intent("When did it release? Give release date.", "en")
        self.assertEqual(intent, "ask_release_date")

    def test_en_ratings(self):
        intent, _ = detect_intent("IMDB rating & Rotten Tomatoes score?", "en")
        self.assertEqual(intent, "ask_ratings")

    def test_en_awards(self):
        intent, _ = detect_intent("What awards / Oscars did it win?", "en")
        self.assertEqual(intent, "ask_awards")

    def test_en_production(self):
        intent, _ = detect_intent("Which studio produced this?", "en")
        self.assertEqual(intent, "ask_production")

    # ---------- SI ----------
    def test_si_director(self):
        intent, _ = detect_intent("අධ්‍යක්ෂණය කවුද?", "si")
        self.assertEqual(intent, "ask_director")

    def test_si_cast(self):
        intent, _ = detect_intent("කාස්ට් පෙන්වන්න. නළුවන් කවුද?", "si")
        self.assertEqual(intent, "ask_cast")

    def test_si_summary(self):
        intent, _ = detect_intent("කතාව කියන්න. කථා සාරාංශය?", "si")
        self.assertEqual(intent, "ask_summary")

    def test_si_runtime(self):
        intent, _ = detect_intent("කාලය කීයද? runtime?", "si")
        self.assertEqual(intent, "ask_runtime")

    def test_si_release(self):
        intent, _ = detect_intent("නිකුත් කළ දිනය කවදාද?", "si")
        self.assertEqual(intent, "ask_release_date")

    def test_si_ratings_variants(self):
        from core.intents import detect_intent
        self.assertEqual(detect_intent("Inception IMDB ඇගයීම කීයද?", "si")[0], "ask_ratings")
        self.assertEqual(detect_intent("Inception අයි එම් ඩි බී ඇගයීම කීයද?", "si")[0], "ask_ratings")
        self.assertEqual(detect_intent("Inception ඇගයීම් මොනවද?", "si")[0], "ask_ratings")


    def test_si_awards(self):
        intent, _ = detect_intent("සම්මාන කුමක්ද? ඔස්කාර් ද?", "si")
        self.assertEqual(intent, "ask_awards")

    def test_si_production(self):
        intent, _ = detect_intent("නිෂ්පාදන සමාගම / ස්ටූඩියෝ?", "si")
        self.assertEqual(intent, "ask_production")

    # ---------- TA ----------
    def test_ta_director(self):
        intent, _ = detect_intent("யார் இயக்கினார்?", "ta")
        self.assertEqual(intent, "ask_director")

    def test_ta_cast(self):
        intent, _ = detect_intent("நடிகர்கள் யார் யார்?", "ta")
        self.assertEqual(intent, "ask_cast")

    def test_ta_summary(self):
        intent, _ = detect_intent("கதை சுருக்கம் சொல்லுங்கள்", "ta")
        self.assertEqual(intent, "ask_summary")

    def test_ta_runtime(self):
        intent, _ = detect_intent("runtime என்ன? எவ்வளவு நீளம்?", "ta")
        self.assertEqual(intent, "ask_runtime")

    def test_ta_release(self):
        intent, _ = detect_intent("வெளியீட்டு தேதி எப்போது?", "ta")
        self.assertEqual(intent, "ask_release_date")

    def test_ta_ratings(self):
        intent, _ = detect_intent("imdb மதிப்பீடு மற்றும் rotten tomatoes?", "ta")
        self.assertEqual(intent, "ask_ratings")

    def test_ta_awards(self):
        intent, _ = detect_intent("விருதுகள் / ஆஸ்கார்?", "ta")
        self.assertEqual(intent, "ask_awards")

    def test_ta_production(self):
        intent, _ = detect_intent("தயாரிப்பு நிறுவனம் எது? ஸ்டுடியோ?", "ta")
        self.assertEqual(intent, "ask_production")

    # ---------- Any-lang fallback (code-mix safety) ----------
    def test_any_lang_detection(self):
        from core.intents import detect_intent_any_lang
        intent, pat, lang = detect_intent_any_lang("இயக்குனர் of Inception", ["ta","si","en"])
        self.assertEqual(intent, "ask_director")
        self.assertIn(lang, ("ta","en"))  # could match via TA or EN keyword

    # ---------- Negative (no intent) ----------
    def test_no_intent(self):
        intent, _ = detect_intent("This is unrelated small talk.", "en")
        self.assertIsNone(intent)

if __name__ == "__main__":
    unittest.main()
