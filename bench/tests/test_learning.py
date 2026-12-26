import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import learning  # noqa: E402
import learning_checks as checks  # noqa: E402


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

    def test_the_program_sees_the_form_of_an_answer(self):
        see = {name: check for name, check in checks.CHECKS.items()}
        self.assertTrue(see["has_list"]("One:\n  1. first"))
        self.assertFalse(see["has_list"]("It costs 3. Then *this*"))
        self.assertTrue(see["starts_with_code"]("```sh\nls\n```"))
        self.assertTrue(see["ends_with_question"]("Done. **Shall I?**\n"))
        self.assertTrue(see["in_spanish"]("La página tarda porque lee cada fila de la tabla"))
        self.assertFalse(see["in_spanish"]("The page is slow for the rows of the table"))

    def test_judges_are_set_against_the_program_and_length(self):
        row = {"judge": "j", "arm": "own", "person": "p", "item": "i"}
        rows = [{**row, "taste": "t1", "against": True, "text": "- a", "words": 2},
                {**row, "taste": "t1", "against": True, "text": "a", "words": 9},
                {**row, "taste": "t2", "against": True, "text": "a", "words": 9},
                {**row, "taste": "t2", "against": False, "text": "a", "words": 2}]
        links = {"p": {"t1": {"check": "has_list", "expect": False}, "t2": {"check": "words", "expect": "fewer"}}}
        self.assertIn("| j | 2 | 50.0% | 0 | 1 | 1/1 |", checks.against_program(rows, links))
        self.assertIn("| j | 0 | 0 |", checks.by_length(rows, links))
        links["p"]["t2"] = None
        self.assertIn("| j | 1 | 0 |", checks.by_length(rows, links))


if __name__ == "__main__":
    unittest.main()
