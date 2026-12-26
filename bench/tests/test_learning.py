import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import learning  # noqa: E402


class Learning(unittest.TestCase):
    def test_sections_are_taken_out_whole(self):
        text = "# Me\n\n## Always\n- A\n\n## Learning\n- L\n\n## When debugging\n- D\n\n## Noticed\n- N\n"
        self.assertEqual(learning.without(text, "Learning", "Noticed"),
                         "# Me\n\n## Always\n- A\n\n## When debugging\n- D\n")

    def test_a_stranger_speaks_the_same_language_and_is_not_the_opposite(self):
        people = {i: {"id": i, "lang": lang, "opposite": o} for i, lang, o in (
            ("a", "en", "b"), ("b", "en", "a"), ("c", "en", "d"), ("d", "en", "c"), ("e", "es", "f"),
            ("f", "es", "e"), ("g", "es", "h"), ("h", "es", "g"))}
        for person in people.values():
            other = learning.stranger(person, people)
            self.assertEqual(other["lang"], person["lang"])
            self.assertNotIn(other["id"], (person["id"], person["opposite"]))

    def test_sign_test_leaves_ties_out(self):
        rates = {"own": {"a": 0, "b": 0, "c": 0.5}, "seven": {"a": 1, "b": 1, "c": 0.5}}
        self.assertEqual(learning.compare(rates, "own", "seven"), (2, 0, 0.25))
        self.assertAlmostEqual(learning.sign_test(10, 2), 79 / 4096)
        self.assertEqual(learning.sign_test(0, 0), 1.0)


if __name__ == "__main__":
    unittest.main()
