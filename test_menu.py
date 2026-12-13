"""Tests de navigation dans les menus."""

import unittest
from unittest.mock import Mock, patch

from exercices import __main__ as menu


class MenuTest(unittest.TestCase):
    def test_invalid_choices_then_valid_exercise(self):
        exercise = Mock(DISPLAY_NAME="Exercice")
        categories = [("A", [exercise, exercise]), ("B", [exercise])]
        choices = ["-1", "00", "3x", "4", "1", "-1", "00", "3", "1", "0", "0"]
        with patch.object(menu, "CATEGORIES", categories), \
             patch("builtins.input", side_effect=choices), \
             patch("builtins.print") as output:
            menu.main()
        exercise.main.assert_called_once_with()
        errors = [c for c in output.call_args_list if c.args == ("Choix invalide\n",)]
        self.assertEqual(len(errors), 7)
