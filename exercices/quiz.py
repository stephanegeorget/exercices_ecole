"""Standard quizzes with independent, equally weighted single-choice questions."""

from __future__ import annotations

from dataclasses import dataclass

from . import logger, utils
from .randomization import shuffled, shuffled_choices


@dataclass(frozen=True)
class Question:
    prompt: str
    choices: tuple[str, ...]
    answer: str
    explanation: str = ""

    def __post_init__(self) -> None:
        if len(self.choices) < 2 or len(set(self.choices)) != len(self.choices):
            raise ValueError("A question needs at least two distinct choices")
        if self.answer not in self.choices:
            raise ValueError("The answer must be one of the choices")

    def ask(self) -> bool:
        choices, correct = shuffled_choices(
            self.choices, self.choices.index(self.answer)
        )
        success = utils.ask_scored_choice(choices, correct)
        if not success and self.explanation:
            print(f"{utils.CYAN}Rappel : {self.explanation}{utils.RESET}")
        return success


@dataclass(frozen=True)
class QuizResult:
    total: int
    missed: tuple[Question, ...]

    @property
    def correct(self) -> int:
        return self.total - len(self.missed)

    @property
    def percentage(self) -> float:
        return self.correct / self.total * 100


@dataclass(frozen=True)
class Quiz:
    questions: tuple[Question, ...]

    def __post_init__(self) -> None:
        if not self.questions:
            raise ValueError("A quiz needs at least one question")

    def run(self) -> QuizResult:
        """Run one round without saving it, including when used for practice."""
        missed = []
        for number, question in enumerate(shuffled(self.questions), 1):
            print(f"\nQuestion {number} : {question.prompt}")
            if not question.ask():
                missed.append(question)
        return QuizResult(len(self.questions), tuple(missed))


@dataclass(frozen=True)
class QuizSession:
    exercise: str
    quiz: Quiz

    @utils.quiz_session
    def run(self) -> QuizResult | None:
        """Save one completed attempt. Q returns to the menu without a grade."""
        result = self.quiz.run()
        logger.log_result(self.exercise, result.percentage)
        print(
            f"\n{utils.BOLD}Score final : {result.correct}/{result.total}{utils.RESET}"
        )
        return result
