import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import fading  # noqa: E402


class Fading(unittest.TestCase):
    def test_each_question_comes_once_in_each_third(self):
        seen = {}
        for shift in range(3):
            said = fading.turns(shift)
            for n, (question, _) in enumerate(said):
                if question:
                    seen.setdefault(question, []).append(n * 3 // len(said))
        self.assertEqual({tuple(sorted(v)) for v in seen.values()}, {(0, 1, 2)})
        self.assertEqual(len(seen), 12)


if __name__ == "__main__":
    unittest.main()
