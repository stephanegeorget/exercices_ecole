"""Regression tests for completion, cancellation and score history."""

import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import Mock, patch

from exercices import (
    anglais_hello_world,
    anglais_school_uniform,
    francais_homophones_a_as_a_on_ont,
    francais_homophones_ai_es_est_et_son_sont,
    francais_journal_chat_assassin,
    geometrie_appartenance,
    geometrie_triangle_isocele_angles_image,
    hist_test,
    logger,
    utils,
    math_association_facteurs_images,
)
from exercices import francais_passe_compose_terminaisons as grammar
from exercices import math_chapitre_6_calcul_reflechi as arithmetic
from exercices import musique_notes_portee as music


class ScoreTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        directory = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(
            patch.object(logger, "LOG_FILE", Path(directory) / "scores.jsonl")
        )
        self.output = stack.enter_context(patch("builtins.print"))
        stack.enter_context(patch("exercices.utils.scroll_text"))

    def test_quit_on_first_question(self):
        for module in (
            anglais_school_uniform,
            math_association_facteurs_images,
            geometrie_triangle_isocele_angles_image,
            arithmetic,
        ):
            with (
                self.subTest(module=module.__name__),
                patch.object(
                    utils, "ask_choice_with_navigation", return_value=(None, [], True)
                ),
                patch("builtins.input", side_effect=["1", "0"]),
            ):
                module.main()
                self.assertFalse(logger.LOG_FILE.exists())

    def test_exit_during_copy_does_not_save_prior_answers(self):
        with (
            patch.object(anglais_school_uniform, "_quiz_en_from_fr", return_value=True),
            patch.object(anglais_school_uniform, "_quiz_fr_from_en", return_value=True),
            patch("builtins.input", return_value="q"),
        ):
            anglais_school_uniform.main()
        self.assertFalse(logger.LOG_FILE.exists())

    def test_completed_sections_survive_partial_attempt(self):
        for module in (
            francais_journal_chat_assassin,
            francais_homophones_a_as_a_on_ont,
            francais_homophones_ai_es_est_et_son_sont,
        ):
            sections = (
                module.CHAPTERS
                if module is francais_journal_chat_assassin
                else module.EXERCISES
            )
            section = sections[0]
            correct = []
            for question in reversed(section["questions"]):
                choices = question.get("choices") or section["choices"]
                position = len(choices) - 1 - question["answer"]
                correct.append((position, list("abcdef"), False))
            wrong = [((i + 1) % 2, letters, False) for i, letters, _ in correct]
            replies = correct + wrong + [correct[0], (None, [], True)]
            with (
                self.subTest(module=module.__name__),
                patch.object(utils, "ask_choice_with_navigation", side_effect=replies),
                patch("random.shuffle", list.reverse),
                patch("builtins.input", side_effect=["1", "1", "1", "0"]),
            ):
                module.main()
                self.assertEqual(
                    logger.get_scores(module.__name__.split(".")[-1]), [100, 0]
                )

    def test_practice_does_not_change_grade(self):
        with (
            patch.object(grammar, "BLOCK_ORDER", ["A"]),
            patch.object(
                grammar, "_ask_item", side_effect=[True] * 5 + [False] * 5 + [True] * 4
            ),
            patch("builtins.input", return_value="v"),
        ):
            grammar.main()
        self.assertEqual(logger.get_scores("francais_passe_compose_terminaisons"), [50])

    def test_unscored_activities_and_aborted_sessions(self):
        for module in (anglais_hello_world, hist_test):
            with patch.object(module, "scroll_text"):
                module.main()
        with patch.object(
            geometrie_appartenance, "choose_symbol", side_effect=KeyboardInterrupt
        ):
            geometrie_appartenance.main()
        with patch.object(
            music.curses,
            "wrapper",
            return_value={"completed": False, "solved": 2, "correct": 1, "total": 7},
        ):
            music.main()
        with patch.object(music.curses, "wrapper", side_effect=music.curses.error):
            music.main()
        self.assertFalse(logger.LOG_FILE.exists())

    def test_music_retries_count_only_once(self):
        screen = Mock()
        screen.getmaxyx.return_value = (60, 120)
        with (
            patch.object(music, "NOTES", [{"name": "Sol"}, {"name": "Fa"}]),
            patch.object(music, "TOTAL_NOTES", 2),
            patch.object(music, "_render"),
            patch.object(music, "_first_available", side_effect=[(0, 0), (0, 0), None]),
            patch.object(music.curses, "curs_set"),
            patch.object(music.curses, "wrapper", side_effect=lambda run: run(screen)),
        ):
            screen.getch.side_effect = [10, 10, music.curses.KEY_RIGHT, 10, 10, 10]
            music.main()
        self.assertEqual(logger.get_scores("musique_notes_portee"), [50])

    def test_history_skips_invalid_records_and_keeps_old_identifier(self):
        name = "anglais_alphabet_couleurs"
        logger.log_result("anglais_alphabet_presentation", 0)
        with logger.LOG_FILE.open("ab") as log:
            log.write(
                b'null\ninvalid\n\xff\n{"exercise":"anglais_alphabet_couleurs","score":true}\n'
            )
        logger.log_result(name, 100)
        self.assertEqual(logger.get_scores(name), [0, 100])
        self.assertEqual(logger.get_scores(name, limit=1), [100])
        self.assertEqual(logger.get_scores(name, limit=0), [])

    def test_write_failure_reports_unsaved_score(self):
        with patch.object(Path, "open", side_effect=PermissionError):
            logger.log_result("example", 80)
        self.output.assert_called_once()
        self.assertIn("Impossible d’enregistrer", self.output.call_args.args[0])
