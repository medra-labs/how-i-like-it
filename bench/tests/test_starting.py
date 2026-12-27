import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import starting  # noqa: E402


class Starting(unittest.TestCase):
    def test_the_judge_sees_only_the_first_words(self):
        text = "# Title\n\n" + " ".join(f"w{n}" for n in range(100))
        self.assertEqual(len(starting.beginning(text).split()), starting.WORDS)
        self.assertTrue(text.startswith(starting.beginning(text)))
        self.assertEqual(starting.beginning("Short.\n"), "Short.\n")


if __name__ == "__main__":
    unittest.main()
