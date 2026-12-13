"""Regression tests for the update option, with no network or package changes."""

import io
import subprocess
import sys
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from exercices import __main__ as menu


class UpdateTest(unittest.TestCase):
    def setUp(self):
        self.output = io.StringIO()
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch("sys.stdout", self.output))
        stack.enter_context(patch.object(sys, "platform", "linux"))
        self.run = stack.enter_context(patch.object(menu.subprocess, "run"))
        self.restart = stack.enter_context(patch.object(menu.os, "execv"))

    def test_restart_as_package_after_checks(self):
        with patch.object(sys, "argv", [menu.__file__, "--demo"]):
            menu.update_and_restart()

        pull, install, verify = self.run.call_args_list
        root = Path(menu.__file__).resolve().parent.parent
        self.assertEqual(pull.args[0], ["git", "pull", "--ff-only"])
        self.assertEqual(pull.kwargs["cwd"], root)
        self.assertEqual(install.args[0][:4], [sys.executable, "-m", "pip", "install"])
        self.assertIn(str(root / "requirements.txt"), install.args[0])
        self.assertEqual(
            verify.args[0], [sys.executable, "-c", "import exercices.__main__"]
        )
        for step in (pull, install, verify):
            self.assertTrue(step.kwargs["check"])
        self.restart.assert_called_once_with(
            sys.executable, [sys.executable, "-m", "exercices", "--demo"]
        )

    def test_windows_waits_for_interactive_menu_then_exits(self):
        self.run.return_value = subprocess.CompletedProcess([], 0)
        with (
            patch.object(sys, "platform", "win32"),
            patch.object(sys, "argv", [menu.__file__, "--demo"]),
            patch(
                "builtins.input", side_effect=[str(len(menu.CATEGORIES) + 1)]
            ) as read,
        ):
            with self.assertRaises(SystemExit) as exit_status:
                menu.main()
        self.assertEqual(exit_status.exception.code, 0)
        read.assert_called_once()
        self.restart.assert_not_called()
        self.run.assert_called_with(
            [sys.executable, "-m", "exercices", "--demo"],
            cwd=Path(menu.__file__).resolve().parent.parent,
            check=True,
        )

    def test_windows_launch_failure_returns_to_existing_menu(self):
        self.run.side_effect = [None, None, None, OSError()]
        with (
            patch.object(sys, "platform", "win32"),
            patch(
                "builtins.input", side_effect=[str(len(menu.CATEGORIES) + 1), "0"]
            ) as read,
        ):
            menu.main()
        self.assertEqual(read.call_count, 2)
        self.assertIn("redémarrer", self.output.getvalue())
        self.restart.assert_not_called()

    def test_git_inherits_terminal_and_authentication_settings(self):
        menu.update_and_restart()
        pull = self.run.call_args_list[0]
        self.assertFalse(pull.kwargs.get("capture_output"))
        for setting in ("stdin", "stdout", "stderr", "env"):
            with self.subTest(setting=setting):
                self.assertNotIn(setting, pull.kwargs)

    def test_failed_steps_stop_and_return_to_menu(self):
        for step, error, message in (
            (1, FileNotFoundError(), "Git est introuvable"),
            (1, subprocess.CalledProcessError(1, "git"), "récupérer"),
            (2, subprocess.CalledProcessError(1, "pip"), "installer"),
            (3, subprocess.CalledProcessError(1, "python"), "charger"),
            (1, KeyboardInterrupt(), "interrompue"),
        ):
            with self.subTest(step=step, error=error):
                self.run.reset_mock()
                self.run.side_effect = [None] * (step - 1) + [error]
                with patch(
                    "builtins.input", side_effect=[str(len(menu.CATEGORIES) + 1), "0"]
                ) as read:
                    menu.main()
                self.assertEqual(read.call_count, 2)
                self.assertEqual(self.run.call_count, step)
                self.restart.assert_not_called()
                self.assertIn(message, self.output.getvalue())

    def test_failed_restart_keeps_menu_open(self):
        self.restart.side_effect = OSError()
        with patch(
            "builtins.input", side_effect=[str(len(menu.CATEGORIES) + 1), "0"]
        ) as read:
            menu.main()
        self.assertEqual(read.call_count, 2)
        self.assertIn("redémarrer", self.output.getvalue())
