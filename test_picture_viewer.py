"""Tests for picture lookup, keyboard handling, and visual memory rounds."""

import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from exercices import logger, visual_memory
from exercices.picture_viewer import PictureViewer


class PictureViewerTest(unittest.TestCase):
    def test_missing_and_external_ids_do_not_open_windows(self):
        with tempfile.TemporaryDirectory() as folder:
            viewer = PictureViewer(Path(folder) / "missing")
            self.assertFalse(viewer.show("missing"))
            self.assertFalse(PictureViewer().show("../grid_1"))

    def test_duplicate_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("Map.png", "map.JPG"):
                (Path(folder) / name).touch()
            with self.assertRaisesRegex(ValueError, "Duplicate picture ID"):
                PictureViewer(Path(folder))

    def test_invalid_duration(self):
        for duration in (-1, 0, float("nan"), float("inf")):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                PictureViewer().show("grid_1", seconds=duration)

    def test_windows_console_only_reads_when_a_key_is_available(self):
        keyboard, window = Mock(), Mock()
        keyboard.kbhit.side_effect = [False, True]
        keyboard.getwch.return_value = "\r"
        with patch.object(sys, "platform", "win32"), patch.dict(sys.modules, msvcrt=keyboard):
            viewer = PictureViewer()
            viewer._poll_console(window)
            keyboard.getwch.assert_not_called()
            window.after.assert_called_once()
            viewer._poll_console(window)
            window.quit.assert_called_once_with()

    @unittest.skipUnless(os.environ.get("TEST_PICTURE_WINDOWS"), "requires a desktop")
    def test_real_windows_close_on_timeout(self):
        viewer = PictureViewer()
        for key, *_ in visual_memory.ROUNDS:
            self.assertTrue(viewer.show(key.upper(), seconds=0.15))


class VisualMemoryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        log = patch.object(logger, "LOG_FILE", Path(folder.name) / "scores.jsonl")
        log.start()
        self.addCleanup(log.stop)

    def run_rounds(self, replies, available=True):
        with patch.object(PictureViewer, "show", return_value=available) as show, \
             patch("builtins.input", side_effect=replies), \
             patch("random.shuffle", list.reverse), \
             patch("sys.stdout", new=io.StringIO()) as output:
            visual_memory.main()
        return show, output.getvalue()

    def test_replay_and_invalid_input_preserve_score(self):
        show, output = self.run_rounds(["", "R", "9", "1", "", "3", "", "2"])
        self.assertEqual([c.args[0] for c in show.call_args_list],
                         ["grid_3", "grid_3", "grid_2", "grid_1"])
        self.assertIn("Choix invalide.", output)
        self.assertIn("Ton score : 3/3", output)
        self.assertEqual(logger.get_scores("visual_memory"), [100.0])

    def test_feedback_and_exit(self):
        _, output = self.run_rounds(["", "2", "0"])
        self.assertIn("le cercle en bas à gauche", output)
        self.assertNotIn("Ton score", output)
        self.assertFalse(logger.LOG_FILE.exists())

    def test_no_display_no_question(self):
        _, output = self.run_rounds([""], available=False)
        self.assertIn("Impossible d’afficher", output)
        self.assertNotIn("Quelle forme", output)
        self.assertFalse(logger.LOG_FILE.exists())
