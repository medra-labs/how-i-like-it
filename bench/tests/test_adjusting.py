import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import adjusting  # noqa: E402

FILE = "# Me\n\n## Always\n\n- A\n- B\n\n## When debugging\n\n- C\n"


def change(old, new, section="## Always"):
    return {"old": old, "new": new, "section": section}


class Adjusting(unittest.TestCase):
    def test_changes_replace_take_out_and_add_in_their_section(self):
        out = adjusting.apply(FILE, [change("- A", "- A2"), change("- B", ""), change("", "- D"), change("", "- E", "## When late")])
        self.assertEqual(out, "# Me\n\n## Always\n\n- A2\n- D\n\n## When debugging\n\n- C\n\n## When late\n\n- E\n")

    def test_what_breaks_the_instructions_is_an_error(self):
        for changes in ([change("- Z", "- A")], [change("", "- N")] * 6, [change("", "no dash")]):
            with self.assertRaises(ValueError):
                adjusting.apply(FILE, changes)
        with self.assertRaises(ValueError):
            adjusting.apply(FILE + "- x\n" * 16, [change("", f"- {n}") for n in range(3)])

    def test_most_votes_win_and_no_occasion_does_not_count(self):
        self.assertIs(adjusting.most([True, False, True]), True)
        self.assertIs(adjusting.most([False, None]), False)
        self.assertIsNone(adjusting.most([None, None]))

    def test_somebody_else_speaks_the_same_language(self):
        people = {i: {"id": i, "lang": lang} for i, lang in (("a", "en"), ("b", "en"), ("c", "es"), ("d", "es"))}
        self.assertEqual([adjusting.somebody_else(p, people) for p in people.values()], ["b", "a", "d", "c"])
