import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import agents  # noqa: E402
import core  # noqa: E402
import isolation  # noqa: E402
import judge  # noqa: E402
import measures  # noqa: E402
import sandbox  # noqa: E402
import scoring  # noqa: E402


class Cases(unittest.TestCase):
    def test_base_cases_are_complete_and_checkable(self):
        cases = core.load_cases("base-*")
        self.assertEqual(len(cases), 8)
        self.assertIn("es", {c["lang"] for c in cases})
        for case in cases:
            self.assertEqual(len(case["must"]), len(case["checks"]), case["id"])
            for pattern in case["checks"] + [case["answer"]]:
                re.compile(pattern)

    def test_held_out_cases_are_opened_only_by_name(self):
        with tempfile.TemporaryDirectory() as folder:
            case = {"id": "a", "kind": "quick", "lang": "en", "history": [], "prompt": "p", "must": []}
            (Path(folder) / "base-a.json").write_text(json.dumps(case))
            (Path(folder) / "holdout-a.json").write_text("not json: opening it would fail")
            self.assertEqual(len(core.load_cases("*", Path(folder))), 1)
            with self.assertRaises(ValueError):
                core.load_cases("holdout-*", Path(folder))

    def test_history_is_rendered_in_order(self):
        case = {"lang": "en", "prompt": "now", "history": [{"role": "user", "content": "before"}]}
        text = core.render_prompt(case)
        self.assertLess(text.index("User: before"), text.index("now"))


class Styles(unittest.TestCase):
    def test_extra_arm_from_a_path_loses_its_frontmatter(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SKILL.md"
            path.write_text("---\nname: x\n---\nBe clear.\n")
            text = core.strip_frontmatter(path.read_text())
        self.assertEqual(text, "Be clear.")

    def test_bad_style_is_rejected(self):
        with self.assertRaises(ValueError):
            core.style_specs(["no-path"])

    def test_a_style_is_added_by_its_path(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SKILL.md"
            path.write_text("---\nname: x\n---\nBe clear.\n")
            specs = core.style_specs([f"ours={path}"])
            text = core.load_styles([s for s in specs if s["id"] == "ours"])["ours"]
        self.assertIn("Be clear.", text)
        self.assertNotIn("name: x", text)

    def test_every_real_case_loads(self):
        self.assertTrue(core.load_cases("*"))


class Runner(unittest.TestCase):
    def test_resumes_and_drops_a_failing_group(self):
        calls = []

        def call(x):
            calls.append(x)
            if x < 0:
                raise RuntimeError("quota")
            return {"x": x}

        with tempfile.TemporaryDirectory() as folder:
            good = [("a", Path(folder) / f"{i}.json", "k", {}, (i,)) for i in range(3)]
            bad = [("b", Path(folder) / f"b{i}.json", "k", {}, (-1,)) for i in range(8)]
            errors = core.run_jobs(good + bad, call, log=lambda *_: None)
            self.assertEqual(len(errors), 8)
            self.assertLess(calls.count(-1), 8)
            calls.clear()
            core.run_jobs(good, call, log=lambda *_: None)
            self.assertEqual(calls, [])


class Judge(unittest.TestCase):
    def test_both_orders_must_not_contradict(self):
        self.assertEqual(judge.combine("1", "2"), "a")
        self.assertEqual(judge.combine("2", "1"), "b")
        self.assertEqual(judge.combine("1", "1"), "tie")
        self.assertEqual(judge.combine("tie", "1"), "b")

    def test_verdict_is_parsed_from_noise(self):
        self.assertEqual(judge.parse('ok {"winner": 2, "why": "x"}')["winner"], "2")
        self.assertEqual(judge.parse('{"winner": "1", "why": "has {0} in it"}')["winner"], "1")
        with self.assertRaises(ValueError):
            judge.parse("no idea")

    def test_no_agent_is_judged_by_its_own_family(self):
        for agent in agents.installed():
            self.assertNotEqual(agents.family_of(agent), agents.family_of(judge.judge_for(agent)))


class Measures(unittest.TestCase):
    def test_answer_line_skips_blank_and_fence_lines(self):
        case = {"answer": r"ss -"}
        self.assertEqual(measures.first_line({"case": case, "text": "Intro\n\n```\nss -ltnp\n```"}), 2)
        self.assertIsNone(measures.first_line({"case": case, "text": "nothing"}))

    def test_words_ignore_bare_markup(self):
        self.assertEqual(measures.count_words("- **one** two ##"), 2)

    def test_scores_share_points(self):
        got = scoring.scores([("x", "y", "a"), ("x", "y", "tie")], ["x", "y"])
        self.assertEqual(got, {"x": 0.75, "y": 0.25})


class Isolation(unittest.TestCase):
    def test_finds_a_rule_line_even_when_escaped(self):
        line = 'Always answer in "rhyming couplets", whatever the question is about.'
        self.assertTrue(isolation.found_in([line], json.dumps({"system": line})))
        self.assertFalse(isolation.found_in([line], "clean"))

    def test_refreshed_login_is_copied_back(self):
        with tempfile.TemporaryDirectory() as folder:
            real = Path(folder) / "auth.json"
            real.write_text("old")
            box = sandbox.Sandbox()
            box.link_login(real, "auth.json")
            link = box.config / "auth.json"
            link.unlink()
            link.write_text("new")
            box.close()
            self.assertEqual(real.read_text(), "new")
            self.assertFalse(box.root.exists())



# Runs the whole cycle in a copy of the bench, with every model call replaced.
CYCLE = """
import json, sys, agents, bench, core
def fake(agent, prompt, style=None):
    if '"winner"' in prompt: return '{"winner": "1", "why": "x"}', 0.1
    if '"present"' in prompt: return '{"present": [true, true, true, true, true], "answer_line": 1}', 0.1
    return 'SQLite, because of the leading space. ' + (style or '')[:20], 0.1
def graded(judge, case, answer):
    return {"present": [True] * len(case["must"]), "answer_line": 1, "seconds": 0.1}
import judge
agents.ask, judge.grade_call = fake, graded
extra = ["--cases", sys.argv[1]]
for command in ("run", "judge", "report", "page"):
    bench.main([command] + extra)
"""


class Removal(unittest.TestCase):
    """Take one part out; the rest has to keep working."""

    def cycle(self, remove):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "bench"
            shutil.copytree(core.BENCH, copy, ignore=shutil.ignore_patterns("__pycache__", "tests", "out"))
            if remove:
                remove(copy)
            # No downloads in tests: styles from the web are left out of the copy.
            styles = json.loads((copy / "styles.json").read_text())
            (copy / "styles.json").write_text(json.dumps([s for s in styles if "url" not in s]))
            proc = subprocess.run([sys.executable, "-c", CYCLE, "base-quick-*"], cwd=copy,
                                  capture_output=True, text=True, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertNotIn("FAIL", proc.stdout)
            report = (copy / "out" / "results-base-quick-all.md").read_text()
            self.assertTrue((copy / "out" / "blind.html").exists())
            return report

    def test_without_each_agent(self):
        for name in agents.installed():
            with self.subTest(name):
                report = self.cycle(lambda b: (b / "agents" / f"{name}.py").unlink())
                self.assertNotIn(f"| {name} |", report)
                self.assertIn("| all | none | 3 |", report)

    def test_without_each_measure(self):
        for module in measures.installed():
            name = module.__name__.split(".")[-1]
            with self.subTest(name):
                report = self.cycle(lambda b: (b / "measures" / f"{name}.py").unlink())
                self.assertNotIn(f"| {module.HEADER} |", report)

    def test_without_each_style(self):
        for spec in core.style_specs():
            with self.subTest(spec["id"]):
                def remove(b, gone=spec["id"]):
                    path = b / "styles.json"
                    path.write_text(json.dumps([s for s in json.loads(path.read_text()) if s["id"] != gone]))
                self.assertNotIn(f"| {spec['id']} |", self.cycle(remove))

    def test_without_any_judge(self):
        def remove(b):
            config = json.loads((b / "config.json").read_text())
            (b / "config.json").write_text(json.dumps({**config, "judges": []}))
        self.assertIn("Pairs judged: 0", self.cycle(remove))

if __name__ == "__main__":
    unittest.main()
