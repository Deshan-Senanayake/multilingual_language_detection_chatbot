# -*- coding: utf-8 -*-
import unittest
from core.lml import load_kb

class TestSeparateKBFiles(unittest.TestCase):
    """Test that movies and TV series are loaded from separate JSON files."""
    
    def test_kb_structure(self):
        """Verify KB has both movies and tv sections."""
        kb = load_kb()
        self.assertIn("movies", kb)
        self.assertIn("tv", kb)
        self.assertIsInstance(kb["movies"], list)
        self.assertIsInstance(kb["tv"], list)
    
    def test_movies_loaded(self):
        """Verify movies are loaded correctly."""
        kb = load_kb()
        movies = kb["movies"]
        self.assertGreater(len(movies), 0)
        # Check first movie has expected structure
        self.assertIn("id", movies[0])
        self.assertIn("type", movies[0])
        self.assertEqual(movies[0]["type"], "movie")
    
    def test_tv_loaded(self):
        """Verify TV series are loaded correctly."""
        kb = load_kb()
        tv = kb["tv"]
        self.assertGreater(len(tv), 0)
        # Check first TV show has expected structure
        self.assertIn("id", tv[0])
        self.assertIn("type", tv[0])
        self.assertEqual(tv[0]["type"], "tv")
    
    def test_inception_movie(self):
        """Verify specific movie (Inception) is loaded."""
        kb = load_kb()
        inception = next((m for m in kb["movies"] if m["id"] == "inception_2010"), None)
        self.assertIsNotNone(inception)
        self.assertEqual(inception["title_en"], "Inception")
    
    def test_breaking_bad_tv(self):
        """Verify specific TV series (Breaking Bad) is loaded."""
        kb = load_kb()
        breaking_bad = next((t for t in kb["tv"] if t["id"] == "breaking_bad_2008"), None)
        self.assertIsNotNone(breaking_bad)
        self.assertEqual(breaking_bad["title_en"], "Breaking Bad")

if __name__ == "__main__":
    unittest.main()
