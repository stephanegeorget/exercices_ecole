"""Check the investigation through the shared console controls and score log."""

from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from exercices import __main__ as app
from exercices import logger, utils
from exercices import ocean_currents as currents


class OceanCurrentsTest(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        log = patch.object(logger, "LOG_FILE", Path(directory.name) / "scores.jsonl")
        log.start()
        self.addCleanup(log.stop)
        self.output = StringIO()
        stdout = patch("sys.stdout", self.output)
        stdout.start()
        self.addCleanup(stdout.stop)

    def test_arrow_highlight_and_lesson(self):
        with patch("sys.stdin.isatty", return_value=True), \
             patch.object(utils, "_pick_layout", return_value="horizontal"), \
             patch.object(utils, "_read_key", side_effect=["RIGHT", "LEFT", "ENTER", "q"]), \
             patch.object(currents, "scroll_text") as pager:
            currents.main()
        self.assertIn("║ b) Vrai ou faux ║", self.output.getvalue())
        for title, lesson in currents.LESSONS:
            self.assertIn(title, pager.call_args.args[0])
            self.assertIn(lesson, pager.call_args.args[0])
        self.assertFalse(logger.LOG_FILE.exists())

    def test_shuffled_questions_and_answers(self):
        questions = [item for group in currents.QUESTIONS for item in group]
        reverse_order = questions[::-1]
        # With reversed options, B means true and A means false.
        answers = ["b" if item[1] else "a" for item in reverse_order]
        with patch("sys.stdin.isatty", return_value=False), \
             patch("builtins.input", side_effect=["b", "?", *answers, "q"]), \
             patch.object(currents.random, "sample", return_value=reverse_order) as sample, \
             patch.object(currents.random, "shuffle", side_effect=list.reverse) as shuffle:
            currents.main()
        sample.assert_called_once_with(questions, 15)
        self.assertEqual(shuffle.call_count, 15)
        output = self.output.getvalue()
        self.assertIn("Choix invalide", output)
        self.assertIn("a) Faux\nb) Vrai", output)
        self.assertLess(output.index(questions[-1][0]), output.index(questions[0][0]))
        self.assertIn("Score du premier essai : 15/15", output)
        self.assertEqual(logger.get_scores("ocean_currents"), [100.0])

    def test_retry_reshuffles_without_overwriting_score(self):
        # Miss the first true statement, retry it with the choices reversed.
        questions = currents.QUESTIONS[0][:2]
        with patch.object(currents, "QUESTIONS", (questions,)), \
             patch("sys.stdin.isatty", return_value=False), \
             patch("builtins.input", side_effect=["b", "b", "a", "b"]), \
             patch.object(currents.random, "sample", side_effect=lambda items, n: items[:n]), \
             patch.object(currents.random, "shuffle") as shuffle:
            shuffle.side_effect = lambda options: options.reverse() if shuffle.call_count == 3 else None
            currents.quiz()
        output = self.output.getvalue()
        self.assertIn("Score du premier essai : 1/2", output)
        self.assertIn("Réponses corrigées : 1/1", output)
        self.assertEqual(output.count(questions[0][0]), 2)
        self.assertEqual(logger.get_scores("ocean_currents"), [50.0])

    def test_exit_early_from_science_menu(self):
        modules = dict(app.CATEGORIES)["Sciences"]
        index = str(modules.index(currents) + 1)
        category = str(list(dict(app.CATEGORIES)).index("Sciences") + 1)
        with patch("sys.stdin.isatty", return_value=False), \
             patch("builtins.input", side_effect=[category, index, "b", "q", "0", "0", "0"]):
            app.main()
        self.assertIn(currents.STORY, self.output.getvalue())
        self.assertNotIn("Score du premier essai", self.output.getvalue())
        self.assertFalse(logger.LOG_FILE.exists())
