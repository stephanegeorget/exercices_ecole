from __future__ import annotations

"""Tables de multiplication avec quiz interactif."""

# Nom lisible de l'exercice pour le menu principal
DISPLAY_NAME = "Maths : Tables de multiplication"

import random

from .logger import get_scores, log_result
from .utils import ask_scored_choice, read_answer, quiz_session, show_lesson


def multiplication_tables() -> str:
    """Return the multiplication tables from 1 to 10."""

    lines = []
    for i in range(1, 11):
        lines.append(f"Table de {i}")
        for j in range(1, 11):
            lines.append(f"{i} × {j} = {i * j}")
        lines.append("")
    return "\n".join(lines)


def _generate_choices(n: int, m: int, hard_mode: bool) -> list[int]:
    """Create answer choices for ``n × m`` respecting difficulty."""

    correct = n * m
    # Neighbouring table entries and small counting errors on either side.
    offsets = {1, 2, 3, n, m}
    candidates = {
        correct + sign * offset
        for offset in offsets
        for sign in (-1, 1)
        if correct + sign * offset >= 0
    }
    wrong = random.sample(sorted(candidates), 4 if hard_mode else 2)
    choices = [correct, *wrong]
    random.shuffle(choices)
    return choices


def _generate_question(
    hard_mode: bool, table: int | None = None
) -> tuple[str, list[int], int]:
    """Return a question, choices and index of the correct answer.

    ``table`` constrains the first operand to the chosen multiplication
    table. ``None`` keeps the existing behaviour with fully random
    operands.
    """

    if table is not None:
        n = table
        m = random.randint(2, 9) if hard_mode else random.randint(1, 10)
    else:
        if hard_mode:
            n = random.randint(2, 9)
            m = random.randint(2, 9)
        else:
            n = random.randint(1, 10)
            m = random.randint(1, 10)
    question = f"Combien font {n} × {m} ?"
    choices = _generate_choices(n, m, hard_mode)
    answer_index = choices.index(n * m)
    return question, choices, answer_index


@quiz_session
def main() -> None:
    """Affiche les tables de multiplication puis un quiz."""

    show_lesson(multiplication_tables())
    print("Choisis le mode de quiz :")
    print("  1. Toutes les tables (aléatoire)")
    print("  2. Une table en particulier")
    choice = read_answer("Votre choix (1, 2 ou Q pour quitter) : ")
    while choice not in {"1", "2"}:
        choice = read_answer("Choisis 1, 2 ou Q pour quitter : ")
    table_choice: int | None = None
    if choice == "2":
        while True:
            answer = read_answer("Quelle table veux-tu réviser (1-10) ? ").strip()
            if answer.isdigit() and 1 <= int(answer) <= 10:
                table_choice = int(answer)
                break
            print("Veuillez entrer un nombre entre 1 et 10.")

    previous = get_scores("math_tables_multiplication", limit=5)
    hard_mode = bool(previous) and sum(previous) / len(previous) > 75

    print(
        "Quiz : réponds en tapant la lettre ou le nombre de la bonne réponse."
    )
    score = 0
    total = 20
    for i in range(1, total + 1):
        question, choices, answer = _generate_question(hard_mode, table_choice)
        print(f"\nQuestion {i}: {question}")
        if ask_scored_choice(list(map(str, choices)), answer, numeric_answers=True):
            score += 1

    print(f"\nScore final : {score}/{total}")
    log_result("math_tables_multiplication", score / total * 100)


if __name__ == "__main__":
    main()
