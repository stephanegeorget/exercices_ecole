"""Regression tests for shuffled choices, feedback, and score history."""

import io
import random
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from copy import deepcopy
from math import prod
from pathlib import Path
from unittest.mock import patch

from exercices import francais_imparfait_passe_simple as verbs
from exercices import francais_passe_compose_terminaisons as grammar
from exercices import logger, star_wars_quiz, utils
from exercices import math_association_facteurs_images as factors
from exercices import math_chapitre_6_calcul_reflechi as arithmetic
from exercices import math_tables_multiplication as tables
from exercices.randomization import shuffled_question


class RandomizationTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        directory = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(
            patch.object(logger, "LOG_FILE", Path(directory) / "scores")
        )
        self.output = stack.enter_context(redirect_stdout(io.StringIO()))
        stack.enter_context(patch("exercices.utils.scroll_text"))
        stack.enter_context(patch("random.shuffle", list.reverse))

    def test_question_copy_preserves_source_and_correct_text(self):
        question = {"choices": ["oui", "non"], "answer": 0}
        original = deepcopy(question)
        result = shuffled_question(question)
        self.assertEqual(result, {"choices": ["non", "oui"], "answer": 1})
        self.assertEqual(question, original)

    def test_reversed_quiz_order_feedback_and_grade(self):
        bank = deepcopy(star_wars_quiz.QUESTIONS)
        replies = [str(len(q["options"]) - q["answer"]) for q in reversed(bank)]
        replies[0] = "2" if replies[0] == "1" else "1"
        with patch("builtins.input", side_effect=replies):
            star_wars_quiz.main()
        first = bank[-1]
        output = self.output.getvalue()
        self.assertTrue(output.startswith("1. " + first["question"]))
        self.assertIn("Réponse attendue : " + first["options"][first["answer"]], output)
        self.assertEqual(
            logger.get_scores("star_wars_quiz"), [(len(bank) - 1) / len(bank) * 100]
        )
        self.assertEqual(star_wars_quiz.QUESTIONS, bank)

    def test_verbs_keep_their_tenses(self):
        replies = []
        for question in reversed(verbs.QUESTIONS):
            remaining = list(reversed(verbs.TENSE_LABELS))
            for tense in reversed(question["tenses"]):
                replies.append(str(remaining.index(tense) + 1))
                remaining.remove(tense)
            replies.append(
                verbs.LETTERS[len(question["options"]) - 1 - question["answer"]]
            )
        with patch("builtins.input", side_effect=replies):
            verbs.main()
        self.assertEqual(logger.get_scores("francais_imparfait_passe_simple"), [100])

    def test_one_based_retry_uses_fresh_choices(self):
        item = grammar.FORMAT_ITEMS["qcm"][0]
        original = deepcopy(item)
        with patch("builtins.input", side_effect=["3", "1"]):
            self.assertTrue(grammar._ask_item(item))
            with patch("random.shuffle"):
                self.assertTrue(grammar._ask_item(item))
        self.assertEqual(item, original)

    def test_guided_steps_keep_order_with_reversed_choices(self):
        questions = [
            {"question": "Début", "choices": ["1", "2"], "answer": 0, "explain": ""},
            {"question": "Suite", "choices": ["3", "4"], "answer": 1, "explain": ""},
        ]
        with patch.object(
            utils,
            "ask_choice_with_navigation",
            side_effect=[(1, [], False), (0, [], False)],
        ) as ask:
            arithmetic._run_guided_quiz("test", "", "", questions)
        self.assertEqual(
            [c.args[0] for c in ask.call_args_list], [["2", "1"], ["4", "3"]]
        )
        self.assertEqual(logger.get_scores("math_chapitre_6_test"), [100])


class MultiplicationTest(unittest.TestCase):
    def test_tables_have_unique_answers_and_no_smallest_answer_shortcut(self):
        self.addCleanup(random.setstate, random.getstate())
        random.seed(41)
        for hard, count in [(False, 3), (True, 5)]:
            positions = set()
            ranks = set()
            for n in range(1, 11):
                for m in range(1, 11):
                    choices = tables._generate_choices(n, m, hard)
                    self.assertEqual(len(choices), count)
                    self.assertEqual(len(set(choices)), count)
                    self.assertGreaterEqual(min(choices), 0)
                    self.assertEqual(choices.count(n * m), 1)
                    positions.add(choices.index(n * m))
                    ranks.add(sorted(choices).index(n * m))
            self.assertEqual(positions, set(range(count)))
            self.assertGreater(len(ranks), 1)

    def test_factor_groups_have_one_solution_and_preserve_every_factor(self):
        for item in factors.MULTIPLICATIONS:
            values, group = item["factors"], item["group"]
            alternatives = factors._alternative_groups(values, group)
            keys = {tuple(sorted(other)) for other in alternatives}
            self.assertGreaterEqual(len(keys), 2)
            self.assertEqual(len(keys), len(alternatives))
            for other in alternatives:
                self.assertNotEqual(
                    prod(map(factors._value, other)),
                    factors._value(item["group_result"]),
                )
                expression = factors._rearrangement(values, other).split("→")[1].strip()
                terms = expression.replace("(", "").replace(")", "").split(" × ")
                self.assertCountEqual(terms, values)
