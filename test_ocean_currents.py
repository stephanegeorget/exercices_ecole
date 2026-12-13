"""Check the investigation through the application menus."""

from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from exercices import __main__ as app
from exercices import ocean_currents as currents


class OceanCurrentsTest(TestCase):
    answers = "VFVVV" "VFFFV" "VFVVF"

    def run_activity(self, *inputs):
        with patch("builtins.input", side_effect=inputs), patch("sys.stdout", new=StringIO()) as output:
            currents.main()
        return output.getvalue()

    def test_lesson_and_perfect_score(self):
        output = self.run_activity("1", "", "", "", "2", "?", *self.answers, "0")
        for title, lesson in currents.LESSONS:
            self.assertIn(title, output)
            self.assertIn(lesson, output)
        self.assertIn("Écris V", output)
        self.assertIn("Score du premier essai : 15/15", output)

    def test_retry_only_missed_question(self):
        output = self.run_activity("2", "faux", *self.answers[1:], "oui", "vrai", "0")
        self.assertIn("Score du premier essai : 14/15", output)
        self.assertIn("Réponses corrigées : 1/1", output)
        self.assertEqual(output.count(currents.QUESTIONS[0][0][0]), 2)

    def test_exit_early_from_science_menu(self):
        modules = dict(app.CATEGORIES)["Sciences"]
        index = str(modules.index(currents) + 1)
        category = str(list(dict(app.CATEGORIES)).index("Sciences") + 1)
        with patch("builtins.input", side_effect=[category, index, "2", "0", "0", "0", "0"]), \
             patch("sys.stdout", new=StringIO()) as output:
            app.main()
        self.assertIn(currents.STORY, output.getvalue())
        self.assertNotIn("Score du premier essai", output.getvalue())
