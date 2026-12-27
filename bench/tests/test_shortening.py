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
