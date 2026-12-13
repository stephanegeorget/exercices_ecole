"""Introduction to pitch, note values and rests."""

import random

from .logger import log_result
from .utils import BOLD, CYAN, RESET, ask_choice_with_navigation, show_lesson

DISPLAY_NAME = "Musique : C'est quoi la musique ?"

LESSON = f"""{BOLD}C'EST QUOI LA MUSIQUE ?{RESET}

{CYAN}{BOLD}1. La hauteur : du grave à l’aigu{RESET}

Une portée a 5 lignes et 4 espaces appelés interlignes.
On compte les lignes de bas en haut. En clé de sol, la deuxième ligne
porte le sol. Suis les notes de gauche à droite pour monter la gamme.

    5 ───────────────────────────────────────────────

    4 ───────────────────────────────────────────────
                                                 Do
    3 ─────────────────────────────────────Si────────
                                     La
    2 ─────────────────────────Sol───────────────────
                         Fa
    1 ─────────────Mi────────────────────────────────
             Ré
     ──Do──

Le do grave se pose sur une petite ligne supplémentaire sous la portée.
Le do aigu se trouve dans le troisième interligne.

{CYAN}{BOLD}2. Le rythme : combien de temps dure le son ?{RESET}

Ici, la noire vaut un temps. La tige d’une note s’appelle la hampe.
Chaque figure de note a un silence de même durée.

    Figure    Aspect                         Durée       Silence
    ───────────────────────────────────────────────────────────────
    Ronde     Tête vide, sans hampe          4 temps     Pause
    Blanche   Tête vide avec hampe           2 temps     Demi-pause
    Noire     Tête pleine avec hampe         1 temps     Soupir
    Croche    Tête pleine, hampe et crochet  1/2 temps   Demi-soupir

Quand plusieurs croches sont reliées, une barre remplace leurs crochets.

{BOLD}À toi de jouer !{RESET}
Compte « un, deux, trois, quatre » à vitesse régulière.
Chante « la » sur les deux premiers temps (une blanche), garde le silence
au troisième (un soupir), puis chante deux « la » égaux au quatrième
(deux croches). Le tout dure quatre temps.
"""

# Store the correct text independently of its position on screen.
QUESTIONS = (
    (
        "Combien de lignes a une portée ?",
        "5 lignes",
        ("4 lignes", "6 lignes"),
        "On les numérote de 1 à 5 en partant du bas.",
    ),
    (
        "Combien d’interlignes y a-t-il dans une portée ?",
        "4 interlignes",
        ("3 interlignes", "5 interlignes"),
        "Les cinq lignes délimitent quatre espaces.",
    ),
    (
        "En clé de sol, quelle ligne porte le sol ?",
        "La deuxième",
        ("La première", "La cinquième"),
        "Compte deux lignes en partant du bas.",
    ),
    (
        "Quelle gamme monte du grave à l’aigu ?",
        "Do Ré Mi Fa Sol La Si Do",
        ("Do Mi Ré Fa Sol Si La Do", "Do Si La Sol Fa Mi Ré Do"),
        "En montant, on passe du ré au mi, puis du mi au fa.",
    ),
    (
        "Quelle figure dure quatre temps ?",
        "La ronde",
        ("La blanche", "La noire"),
        "Une ronde dure autant que deux blanches ou quatre noires.",
    ),
    (
        "Quel silence dure autant qu’une noire ?",
        "Le soupir",
        ("La pause", "La demi-pause"),
        "Le soupir marque un temps de silence.",
    ),
    (
        "Combien de temps dure une croche ?",
        "Un demi-temps",
        ("Un temps", "Deux temps"),
        "Deux croches de même durée occupent ensemble un temps.",
    ),
    (
        "Une note a une tête vide et une hampe. Quelle est cette figure ?",
        "La blanche",
        ("La ronde", "La noire"),
        "La ronde a aussi une tête vide, mais elle n’a pas de hampe.",
    ),
    (
        "Comment reconnaît-on une croche isolée par rapport à une noire ?",
        "Elle a un crochet",
        ("Elle a une tête vide", "Elle n’a pas de hampe"),
        "Les deux ont une tête pleine et une hampe. La croche isolée a aussi un crochet.",
    ),
    (
        "Une blanche et un soupir occupent trois temps. Que peut-on jouer\n"
        "pour compléter une mesure de quatre temps ?",
        "Deux croches",
        ("Une croche", "Deux noires"),
        "Il reste un temps, soit deux demi-temps.",
    ),
)


def main() -> None:
    show_lesson(LESSON)
    print(f"\n{BOLD}Quiz de musique{RESET} — Dans ce quiz, la noire vaut un temps.")
    score = 0
    total = len(QUESTIONS)
    for i, (prompt, correct, alternatives, explanation) in enumerate(
        random.sample(QUESTIONS, total), 1
    ):
        print(f"\n{BOLD}Question {i}/{total}{RESET}\n{prompt}")
        choices = [correct, *alternatives]
        random.shuffle(choices)
        while True:
            selected, _, quit_requested = ask_choice_with_navigation(choices)
            if quit_requested:
                return
            if selected is not None and 0 <= selected < len(choices):
                break
            print("Choix invalide. Réessaie.")

        if choices[selected] == correct:
            score += 1
            print(f"{BOLD}Bravo !{RESET}", explanation)
        else:
            print(f"Réponse attendue : {BOLD}{correct}{RESET}.", explanation)

    print(f"\n{BOLD}Score final : {score}/{total}{RESET}")
    log_result("musique_cest_quoi", score / total * 100)


if __name__ == "__main__":
    main()
