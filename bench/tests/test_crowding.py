import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crowding  # noqa: E402


class Crowding(unittest.TestCase):
    def test_every_size_holds_the_counted_wishes_and_as_many_as_it_says(self):
        for size in crowding.plan()["sizes"]:
            lines, packed = (crowding.person_file(size, form) for form in ("lines", "packed"))
            self.assertEqual(lines.count("\n- "), size)
            self.assertEqual(packed.count("\n- "), -(-size // 4))
            for wish in crowding.plan()["counted"].values():
                self.assertIn(wish, lines)
                self.assertIn(wish, packed)

    def test_the_checks(self):
        for good in ("In short: yes.\n\nMore.\n\nConfidence: 8/10", "**In short:** yes.\n\nI am 8 out of 10 sure.", "In short: yes.\n\nI am eight out of ten sure."):
            self.assertEqual([c for c in crowding.plan()["counted"] if crowding.broken(c, good)], [])
        self.assertTrue(crowding.broken("summary", "Yes. In short: no."))
        self.assertTrue(crowding.broken("sure", "8/10 of people agree.\n\na\n\nb\n\nc"))
        self.assertTrue(crowding.broken("exclamation", "Hi!"))


if __name__ == "__main__":
    unittest.main()
