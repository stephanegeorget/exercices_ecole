"""Standard quiz rounds, persistence and pilot exercises."""

import io
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from exercices import geometrie_cercles_disques as circles
from exercices import logger, utils
from exercices import physique_proprietes_eau_liquide as water
from exercices.quiz import Question, Quiz, QuizSession


class QuizTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        directory = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(
            patch.object(logger, "LOG_FILE", Path(directory) / "scores")
        )
        stack.enter_context(patch.object(utils, "scroll_text"))
        stack.enter_context(patch("sys.stdin.isatty", return_value=False))
        self.output = stack.enter_context(redirect_stdout(io.StringIO()))

    def test_reject_invalid_banks(self):
        with self.assertRaises(ValueError):
            Quiz(())
        for choices in [("A",), ("A", "A"), ("B", "C")]:
            with self.subTest(choices=choices), self.assertRaises(ValueError):
                Question("?", choices, "A")

    def test_reversed_session_and_ungraded_retry(self):
        first = Question("Premier", ("1", "2"), "1")
        second = Question("Second", ("3", "4"), "4")
        quiz = Quiz((first, second))
        with (
            patch("random.shuffle", list.reverse),
            patch("builtins.input", side_effect=["?", "a", "a"]),
        ):
            result = QuizSession("example", quiz).run()
        self.assertIn("Question 1 : Second", self.output.getvalue())
        self.assertEqual(result.missed, (first,))
        self.assertEqual((result.correct, result.total, result.percentage), (1, 2, 50))
        with patch("random.shuffle"), patch("builtins.input", return_value="a"):
            retry = Quiz(result.missed).run()
        self.assertEqual(retry.percentage, 100)
        self.assertEqual(logger.get_scores("example"), [50])
        self.assertEqual(quiz.questions, (first, second))
        self.assertEqual(first.choices, ("1", "2"))

    def test_cancel_after_answer_preserves_existing_history(self):
        logger.log_result("example", 75)
        with patch("builtins.input", side_effect=["a", "Q"]):
            self.assertIsNone(QuizSession("example", water.QUIZ).run())
        self.assertNotIn("Score final", self.output.getvalue())
        self.assertEqual(logger.get_scores("example"), [75])

    def test_circles_explains_only_missed_answer(self):
        with (
            patch("random.shuffle"),
            patch("builtins.input", side_effect=["a", "a", "b", "b", "a", "a"]),
        ):
            circles.main()
        output = self.output.getvalue()
        self.assertEqual(output.count("Rappel :"), 1)
        self.assertIn("Le diamètre vaut deux fois le rayon", output)
        self.assertIn("Score final : 5/6", output)
        self.assertEqual(logger.get_scores("geometrie_cercles_disques"), [5 / 6 * 100])

    def test_water_keyboard_navigation_and_encouragement(self):
        with (
            patch("random.shuffle"),
            patch("sys.stdin.isatty", return_value=True),
            patch.object(
                utils, "_read_key", side_effect=["ENTER", "ENTER", "RIGHT", "ENTER"]
            ),
        ):
            water.main()
        self.assertIn("Excellent travail", self.output.getvalue())
        self.assertEqual(logger.get_scores("physique_proprietes_eau_liquide"), [100])
