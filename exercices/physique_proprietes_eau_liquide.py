"""Liquid water lesson and quiz."""

from .quiz import Question, Quiz, QuizSession
from .utils import BOLD, CYAN, RESET, show_lesson

DISPLAY_NAME = "Physique : Propriétés de l'eau liquide"
GREEN = "\033[92m"
RED = "\033[91m"

QUIZ = Quiz(
    (
        Question(
            "Quelle est la surface de l'eau dans un récipient ?",
            choices=("Horizontale", "Inclinée", "Courbée"),
            answer="Horizontale",
        ),
        Question(
            "L'eau prend-elle la forme du récipient ?",
            choices=("Oui", "Non"),
            answer="Oui",
        ),
        Question(
            "Quel est l'état étudié dans cette leçon ?",
            choices=("Solide", "Liquide", "Gazeux"),
            answer="Liquide",
        ),
    )
)


def main() -> None:
    lesson = rf"""
{CYAN}{BOLD}Activité 2 : Quelques propriétés de l'eau liquide{RESET}

Les propriétés de la matière peuvent dépendre de l'état physique dans lequel elle se trouve.
Problématique : {BOLD}Quelles sont les propriétés de l'eau à l'état liquide ?{RESET}

Hypothèse : {BOLD}L'eau prend la forme du récipient qui la contient.{RESET}

{BOLD}1) Représenter de l'eau à l'état liquide dans chaque récipient :{RESET}
a) Bécher :
       __
      /  \
     /~~~~\
    /      \
   /________\

b) Verre à pied :
       ____
      /    \
     /~~~~~~\
     \      /
      \____/
        ||
        ||

c) Éprouvette graduée :
      ____
     |    |
     |~~~~|
     |    |
     |____|

{BOLD}Observation :{RESET} la surface de l'eau est plane, quel que soit le récipient.

{BOLD}Conclusion :{RESET}
  a) La surface de l'eau est horizontale.
  b) L'eau prend la forme du récipient qui la contient.
"""

    show_lesson(lesson)

    print("Quiz : choisis la bonne réponse.")
    result = QuizSession("physique_proprietes_eau_liquide", QUIZ).run()
    if result is None:
        return
    if result.correct == result.total:
        print(
            f"{GREEN}Excellent travail ! Tu maîtrises parfaitement ces propriétés. 🥳{RESET}"
        )
    elif result.correct >= result.total / 2:
        print(f"{CYAN}Bravo ! Continue à réviser pour progresser encore. 👍{RESET}")
    else:
        print(f"{RED}Courage, relis la leçon et essaie à nouveau ! 💪{RESET}")


if __name__ == "__main__":
    main()
