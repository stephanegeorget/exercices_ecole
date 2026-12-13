"""Leçon et quiz sur les changements d'état de la matière."""

# Nom lisible de l'exercice pour le menu principal
DISPLAY_NAME = "Physique : Changements d'état"

from .utils import ask_scored_choice, quiz_session, show_lesson
from .logger import log_result
from .randomization import shuffled, shuffled_question


GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


@quiz_session
def main() -> None:
    """Présente la leçon puis un quiz corrigé."""

    lesson = f"""
{CYAN}{BOLD}🌡️  Changements d'état de la matière  🌡️{RESET}

1. ❄️  {BOLD}Fusion{RESET}            →  solide  →  liquide
   Exemple : la glace qui devient de l'eau.

2. 🧊  {BOLD}Solidification{RESET}    →  liquide  →  solide
   Exemple : l'eau qui gèle dans le congélateur 🧊.

3. 💧  {BOLD}Vaporisation{RESET}      →  liquide  →  gaz
   Exemple : l'eau qui bout devient de la vapeur.

4. ☁️  {BOLD}Condensation{RESET}      →  gaz     →  liquide
   Exemple : la vapeur d'eau qui forme des gouttes sur une vitre froide.

5. 🎈  {BOLD}Sublimation{RESET}       →  solide  →  gaz
   Exemple : la glace sèche qui disparaît en fumée.

6. ✨  {BOLD}Condensation solide{RESET} →  gaz     →  solide
   Exemple : le givre qui se forme sur une fenêtre en hiver.
"""

    show_lesson(lesson)

    # Définition des questions du quiz
    questions = [
        {
            "question": "Le passage de l'état solide 🧊 à l'état liquide 💧 s'appelle...",
            "choices": ["la fusion", "la solidification", "la vaporisation"],
            "answer": 0,
        },
        {
            "question": "Le passage de l'état liquide 💧 à l'état solide 🧊 s'appelle...",
            "choices": ["la fusion", "la condensation", "la solidification"],
            "answer": 2,
        },
        {
            "question": "Le passage de l'état liquide 💧 à l'état gazeux ☁️ s'appelle...",
            "choices": ["la sublimation", "la vaporisation", "la condensation"],
            "answer": 1,
        },
        {
            "question": "Le passage de l'état gazeux ☁️ à l'état liquide 💧 s'appelle...",
            "choices": ["la condensation", "la solidification", "la fusion"],
            "answer": 0,
        },
        {
            "question": "Le passage direct du solide 🧊 au gaz ☁️ s'appelle...",
            "choices": ["la condensation", "la vaporisation", "la sublimation"],
            "answer": 2,
        },
        {
            "question": "Le passage direct du gaz ☁️ au solide 🧊 s'appelle...",
            "choices": ["la fusion", "la condensation solide", "la sublimation"],
            "answer": 1,
        },
        {
            "question": "La glace 🧊 qui fond dans un verre d'eau est un exemple de...",
            "choices": ["fusion", "condensation solide", "vaporisation"],
            "answer": 0,
        },
        {
            "question": "La buée 💧 qui se forme sur un miroir après une douche est due à...",
            "choices": ["la condensation", "la sublimation", "la fusion"],
            "answer": 0,
        },
        {
            "question": "Quand on met de l'eau 💧 au congélateur, l'eau subit...",
            "choices": ["la vaporisation", "la solidification", "la sublimation"],
            "answer": 1,
        },
        {
            "question": "La formation de givre ❄️ sur un pare-brise par temps froid est un exemple de...",
            "choices": ["condensation solide", "vaporisation", "fusion", "condensation"],
            "answer": 0,
        },
    ]

    print("Quiz : choisis la bonne réponse.")
    score = 0
    for i, q in enumerate(shuffled(questions), start=1):
        q = shuffled_question(q)
        print(f"\nQuestion {i}: {q['question']}")
        if ask_scored_choice(q["choices"], q["answer"]):
            score += 1

    total = len(questions)
    print(f"\n{BOLD}Score final : {score}/{total}{RESET}")
    if score == total:
        print(f"{GREEN}Excellent travail ! Tu maîtrises parfaitement les changements d'état. 🥳{RESET}")
    elif score >= total / 2:
        print(f"{CYAN}Bravo ! Continue à réviser pour progresser encore. 👍{RESET}")
    else:
        print(f"{RED}Courage, relis la leçon et essaie à nouveau ! 💪{RESET}")
    log_result("physique_changements_etats", score / total * 100)


if __name__ == "__main__":
    main()
