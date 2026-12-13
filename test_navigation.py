"""Keyboard, fallback, cancellation and score tests for shared quiz prompts."""

import io
import os
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from exercices import anglais_alphabet_couleurs as alphabet
from exercices import francais_passe_compose_terminaisons as grammar
from exercices import histoire_prehistoire_neolithique as history
from exercices import logger, utils
from exercices import math_tables_multiplication as tables
from exercices import physique_proprietes_eau_liquide as water


class NavigationTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        directory = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(
            patch.object(logger, "LOG_FILE", Path(directory) / "scores")
        )
        stack.enter_context(patch.object(utils, "scroll_text"))
        self.tty = stack.enter_context(patch("sys.stdin.isatty", return_value=False))
        self.output = stack.enter_context(redirect_stdout(io.StringIO()))

    def keys(self, *keys):
        self.tty.return_value = True
        return patch.object(utils, "_read_key", side_effect=keys)

    def test_arrow_wrap_and_letter_require_confirmation(self):
        with self.keys("LEFT", "ENTER", "b", "LEFT", "ENTER"):
            self.assertEqual(utils.choose_index(["a", "b", "c"]), 2)
            self.assertEqual(utils.choose_index(["a", "b", "c"]), 0)
        self.assertIn("║ b)", self.output.getvalue())

    def test_long_choices_fit_narrow_terminal(self):
        options = ["Une longue proposition " * 4, "Faux"]
        with patch("shutil.get_terminal_size", return_value=os.terminal_size((40, 24))):
            with self.keys("DOWN", "ENTER"):
                self.assertEqual(utils.choose_index(options), 1)
        self.assertIn("▶ b) Faux", self.output.getvalue())

    def test_windows_arrow_and_enter(self):
        keyboard = Mock()
        keyboard.getwch.side_effect = ["\xe0", "M", "\r", "Q"]
        self.tty.return_value = True
        with (
            patch.object(utils, "msvcrt", keyboard),
            patch.object(utils.os, "name", "nt"),
        ):
            self.assertEqual(utils.choose_index(["Oui", "Non"]), 1)
            with self.assertRaises(utils.QuizCancelled):
                utils.choose_index(["Oui", "Non"])

    def test_invalid_fallback_retries_same_question_then_logs_once(self):
        with (
            patch("random.shuffle") as shuffle,
            patch("builtins.input", side_effect=["", "!", "0", "a", "1", "B"]),
        ):
            water.main()
        self.assertEqual(shuffle.call_count, 4)
        self.assertEqual(logger.get_scores("physique_proprietes_eau_liquide"), [100])

    def test_partial_quiz_exits_without_score(self):
        with self.keys("ENTER", "q"):
            water.main()
        self.assertFalse(logger.LOG_FILE.exists())

    def test_multiplication_accepts_products_and_retries_invalid_values(self):
        with self.keys("9", "9", "ENTER", "1", "2", "ENTER"):
            self.assertEqual(
                utils.choose_index(["10", "12", "14"], numeric_answers=True), 1
            )
        self.tty.return_value = False
        with (
            patch.object(
                tables, "_generate_question", return_value=("2 × 1", [2, 1, 3], 0)
            ),
            patch("builtins.input", side_effect=["1", "99"] + ["2"] * 20),
        ):
            tables.main()
        self.assertEqual(logger.get_scores("math_tables_multiplication"), [100])

    def test_multiple_answers_require_selection_and_keep_shuffled_mapping(self):
        with (
            patch("random.shuffle", list.reverse),
            self.keys("ENTER", " ", "DOWN", "DOWN", " ", "ENTER"),
        ):
            self.assertTrue(history.ask_multi_choice("?", ["A", "B", "C"], {0, 2}, ""))
        self.assertIn("Coche au moins", self.output.getvalue())

    def test_multiple_answer_exit_and_reset(self):
        with patch("builtins.input", side_effect=["1 2", "r", "8", "2", "v"]):
            self.assertEqual(utils.CheckboxPrompt("?", ["a", "b"]).ask(), [1])
        with (
            patch.object(
                history,
                "QUESTIONS",
                [
                    {
                        "type": "multi",
                        "prompt": "?",
                        "options": ["a", "b"],
                        "answers": {0},
                        "explanation": "",
                    }
                ],
            ),
            self.keys(" ", "q"),
        ):
            history.main()
        self.assertFalse(logger.LOG_FILE.exists())

    def test_true_false_and_single_choice_show_correct_answer(self):
        with (
            patch("random.shuffle", list.reverse),
            self.keys("RIGHT", "ENTER", "ENTER"),
        ):
            self.assertTrue(history.ask_true_false("?", True, ""))
            self.assertFalse(
                history.ask_single_choice("?", ["Paris", "Rome"], 0, "Indice")
            )
        self.assertIn("Réponse attendue : Paris", self.output.getvalue())
        self.assertIn("Indice", self.output.getvalue())

    def test_written_answer_quit_and_alphabet_q(self):
        with (
            patch("random.sample", return_value=[("Q", "test")]),
            patch("builtins.input", side_effect=["", "42", "q"]),
        ):
            self.assertEqual(alphabet.alphabet_quiz(1), (1, 1))
        with patch("builtins.input", side_effect=["e", "", "Q"]):
            grammar.main()
        self.assertFalse(logger.LOG_FILE.exists())
