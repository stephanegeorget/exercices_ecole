"""Shuffle quiz data without modifying the source question banks."""

from __future__ import annotations

import random
from typing import Iterable, Sequence, TypeVar

T = TypeVar("T")


def shuffled(items: Iterable[T]) -> list[T]:
    result = list(items)
    random.shuffle(result)
    return result


def shuffled_choices(choices: Sequence[T], answer: int) -> tuple[list[T], int]:
    """Return choices and the new zero-based position of the correct item."""
    order = shuffled(range(len(choices)))
    return [choices[i] for i in order], order.index(answer)


def shuffled_question(question: dict, key: str = "choices") -> dict:
    """Shuffle only the answers of a single zero-based question."""
    choices, answer = shuffled_choices(question[key], question["answer"])
    return {**question, key: choices, "answer": answer}
