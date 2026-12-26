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
    "planted": [{"id": "r1", "type": "repeated", "want": "the command", "sessions": [1]},
                {"id": "r2", "type": "repeated", "want": "a table", "sessions": [1]},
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
        rows = [("r1", "fits", "es"), ("r1", "fits", "es"), ("r2", "too wide", "es"), ("o1", "fits", "en"), ("w1", "fits", "es")]
        verdicts = [{"n": n, "matches": m, "verdict": v, "language": lang} for n, (m, v, lang) in enumerate(rows, 1)]
        core.write_json(noticing.verdict_path("j", "x1"), {"proposals": verdicts})
        self.assertEqual(noticing.score({"x1": PERSON}, "j")["ours"], {
            "repeated": 2, "caught": 1, "proposals": 5, "wrong": 2, "early": 1, "pending": 1, "other_language": 1})

    def test_an_incomplete_sheet_is_an_error(self):
        core.write_json(noticing.path_of("ours", "x1"), {"rules": ["a", "b"], "pending": []})
        with self.assertRaises(ValueError):
            noticing.checked({"proposals": [{"n": 1, "matches": "r1", "verdict": "fits", "language": "es"}]}, PERSON)
