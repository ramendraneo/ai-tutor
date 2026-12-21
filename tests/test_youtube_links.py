import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tutor"))

from content.topics import ALL_TOPICS


class YouTubeLinkTests(unittest.TestCase):
    def test_sql_advanced_links_are_direct_and_match_their_labels(self):
        resources = ALL_TOPICS["sql"]["YOUTUBE_RESOURCES"]
        self.assertEqual(len(resources), 2)
        self.assertEqual(
            [resource[2] for resource in resources],
            [
                "https://www.youtube.com/watch?v=Ww71knvhQ-s",
                "https://www.youtube.com/watch?v=zAmJPdZu8Rg",
            ],
        )
        self.assertTrue(all(resource[0] == "techTFQ" for resource in resources))
        self.assertIn("RANK", resources[0][1])
        self.assertIn("Frame Clause", resources[1][1])


if __name__ == "__main__":
    unittest.main()
