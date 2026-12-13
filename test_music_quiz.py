"""Regression tests for the introductory music quiz."""

import io
import tempfile
from contextlib import ExitStack
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from exercices import logger, musique_cest_quoi as music, utils


class MusicQuizTest(TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        directory = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(
            patch.object(logger, "LOG_FILE", Path(directory) / "scores.jsonl")
        )
        self.output = stack.enter_context(patch("sys.stdout", new=io.StringIO()))
        stack.enter_context(patch.object(music, "show_lesson"))

    def test_rhythm_values_and_rests(self):
        for name, duration, rest in (
            ("Ronde", "4 temps", "Pause"),
            ("Blanche", "2 temps", "Demi-pause"),
            ("Noire", "1 temps", "Soupir"),
            ("Croche", "1/2 temps", "Demi-soupir"),
        ):
            row = next(
                line
                for line in music.LESSON.splitlines()
                if line.strip().startswith(name)
            )
            self.assertTrue(" ".join(row.split()).endswith(f"{duration} {rest}"))
        for symbol in ("♪", "♫"):
            self.assertNotIn(symbol, music.LESSON)

    def test_reversed_choices_and_invalid_input(self):
        questions = music.QUESTIONS[::-1]
        with (
            patch("sys.stdin.isatty", return_value=False),
            patch.object(music.random, "sample", return_value=questions),
            patch.object(music.random, "shuffle", side_effect=list.reverse),
            patch("builtins.input", side_effect=["?", "a"] + ["c"] * 9),
        ):
            music.main()
        output = self.output.getvalue()
        self.assertIn("Choix invalide", output)
        self.assertIn("Deux croches", output)
        self.assertIn("Score final : 9/10", output)
        self.assertEqual(logger.get_scores("musique_cest_quoi"), [90])

    def test_arrow_highlight_then_quit_without_saving(self):
        with (
            patch("sys.stdin.isatty", return_value=True),
            patch.object(utils, "_pick_layout", return_value="horizontal"),
            patch.object(utils, "_read_key", side_effect=["RIGHT", "ENTER", "q"]),
        ):
            music.main()
        self.assertIn("║ b)", self.output.getvalue())
        self.assertIn("Question 2/10", self.output.getvalue())
        self.assertFalse(logger.LOG_FILE.exists())
