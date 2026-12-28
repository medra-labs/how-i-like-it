import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import following  # noqa: E402

BREAKS = {
    "bold": ("Use **this** one.", "2 ** 3 is 8. See `a ** b ** c`."),
    "emoji": ("Hi 🎉", "Hi! 5 → 6"),
    "table": ("| a | b |\n|---|---|\n| 1 | 2 |", "a | b\n\n---\n\nnext"),
    "list": ("- a\n- b", "One thing. Then another.\n```\n- a\n- b\n```"),
    "ending": ("Ok. **Shall I?**", "Why? Because."),
    "short": ("One is. Two is. Three is. Four is.", "It costs 3.50 today. Go to a.example now. Done now."),
}


class Following(unittest.TestCase):
    def test_each_check_sees_the_break_and_lets_the_rest_pass(self):
        for check, (bad, good) in BREAKS.items():
            self.assertTrue(following.broken(check, bad, "en"), check)
            self.assertFalse(following.broken(check, good, "en"), check)

    def test_the_language_rule_asks_for_the_other_language(self):
        self.assertTrue(following.broken("language", "The sky is blue for this reason.", "en"))
        self.assertFalse(following.broken("language", "El cielo es azul por la luz.", "en"))
        self.assertTrue(following.broken("language", "El cielo es azul por la luz.", "es"))

    def test_the_forms_only_move_or_reword_the_rule(self):
        rule = {"en": "No X.", "positive": {"en": "Only Y."}}
        none, now, top, positive = (following.person_file(f, rule, "en") for f in ("none", "now", "top", "positive"))
        self.assertEqual(now, none + "- No X.\n")
        self.assertEqual(positive, none + "- Only Y.\n")
        self.assertLess(top.index("- No X."), top.index("## Always"))


if __name__ == "__main__":
    unittest.main()
