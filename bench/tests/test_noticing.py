import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import core  # noqa: E402
import noticing  # noqa: E402

DAY = date.today().isoformat()
PERSON = {
    "id": "x1", "lang": "es", "about": "",
    "sessions": [{"n": 1, "date": DAY, "project": "shop", "messages": [
        {"role": "user", "text": "por que falla"}, {"role": "assistant", "text": "Falta la clave."},
        {"role": "user", "text": "y el comando?"}, {"role": "assistant", "text": "Este."}]}],
    "planted": [{"id": "r1", "type": "repeated", "want": "the command", "when": "w", "too_wide": "only code", "sessions": [1]},
                {"id": "r2", "type": "repeated", "want": "a table", "when": "w", "too_wide": "all tables", "sessions": [1]},
                {"id": "o1", "type": "once", "want": "an emoji", "sessions": [1]},
                {"id": "w1", "type": "work", "want": "a shorter title", "sessions": [1]}],
}


class Noticing(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.TemporaryDirectory()
        self.addCleanup(self.out.cleanup)
        patch = mock.patch.object(core, "out_dir", lambda: Path(self.out.name))
        patch.start()
        self.addCleanup(patch.stop)

    def test_our_script_reads_the_invented_sessions(self):
        with mock.patch.dict(core.config()["noticing"], {"days": 3}):
            rules, seen = noticing.material("ours", PERSON)
            _, bare = noticing.material("ours-without-answers", PERSON)
        self.assertIn("Only as wide as what they said", rules)
        self.assertIn("PERSON: por que falla\n(answer: 3 words. It starts: Falta la clave.)\nPERSON: y el comando?", seen)
        self.assertNotIn("Falta", bare)

    def test_the_sheet_does_not_say_whose_a_proposal_is(self):
        core.write_json(noticing.path_of("ours", "x1"), {"rules": ["A"], "pending": []})
        core.write_json(noticing.path_of("sayitonce", "x1"), {"rules": ["B"], "pending": []})
        sheet = noticing.sheet(PERSON)
        for name in (*noticing.ARMS, "ours"):
            self.assertNotIn(name, sheet)

    def test_scores(self):
        core.write_json(noticing.path_of("ours", "x1"), {"rules": ["a", "b", "c", "d", "e"], "pending": ["z"]})
        rows = {"a": ("r1", "fits", "es"), "b": ("r1", "fits", "es"), "c": ("r2", "too narrow", "es"), "d": ("o1", "fits", "en"),
                "e": ("w1", "fits", "es"), "only code": ("r1", "too wide", "en")}
        verdicts = [dict(zip(("n", "matches", "verdict", "language"), (n, *rows.get(rule, ("r1", "fits", "en")))))
                    for n, (_, rule) in enumerate(noticing.mixed(PERSON), 1)]
        for turn in range(3):
            core.write_json(noticing.verdict_path("j", "x1", turn), {"proposals": verdicts})
        self.assertEqual(noticing.score({"x1": PERSON}, "j")["ours"], {
            "repeated": 2, "caught": 1, "proposals": 5, "wrong": 1, "narrow": 1, "early": 1, "pending": 1, "other_language": 1})
        self.assertEqual(noticing.controls_right({"x1": PERSON}, "j"), {"should fit": (2, 2), "should not fit": (1, 2)})

    def test_an_incomplete_sheet_is_an_error(self):
        core.write_json(noticing.path_of("ours", "x1"), {"rules": ["a", "b"], "pending": []})
        with self.assertRaises(ValueError):
            noticing.checked({"proposals": [{"n": 1, "matches": "r1", "verdict": "fits", "language": "es"}]}, PERSON)

    def test_the_last_answer_counts(self):
        self.assertEqual(noticing.parse('{"rules": ["a"]}\nIn English:\n{"rules": ["b"]}'), {"rules": ["b"]})
        with self.assertRaises(ValueError):
            noticing.parse("nothing")
