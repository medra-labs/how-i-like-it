import unittest

import shortening


class Files(unittest.TestCase):
    def test_nothing_is_an_empty_file(self):
        self.assertEqual(shortening.person_file("nothing", "en"), "")

    def test_each_line_is_in_the_language_of_the_person(self):
        self.assertIn("- Keep it short.\n", shortening.person_file("short", "en"))
        self.assertIn("- Respóndeme corto.\n", shortening.person_file("short", "es"))

    def test_there_are_requests_in_both_languages(self):
        languages = [language for _, language, _ in shortening.requests()]
        self.assertEqual((len(languages), set(languages)), (48, {"en", "es"}))

    def test_a_program_finds_figures_and_names(self):
        fact = "The total is 29.250 and `move_and_slide` is used in 40 days."
        self.assertTrue(shortening.has_figures(fact, "29,250 after 40 days with move_and_slide()"))
        self.assertFalse(shortening.has_figures(fact, "29250 after 400 days with move_and_slide"))
        self.assertEqual(shortening.figures("No figures here."), [])

    def test_header_is_the_head_of_the_installed_file_without_its_rules(self):
        for language, words in (("en", "keep every fact, warning and step I need"), ("es", "conserva todos los datos, avisos y pasos")):
            text = shortening.person_file("header", language)
            self.assertIn(words, text)
            self.assertEqual([line for line in text.splitlines() if line.startswith("- ")], [f"- {shortening.LINES['short'][language]}"])
