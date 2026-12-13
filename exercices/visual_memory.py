"""Short observation exercise using the shared picture viewer."""

from .logger import log_result
from .utils import choose_index, quiz_session
from .randomization import shuffled, shuffled_choices
from .picture_viewer import PictureViewer

DISPLAY_NAME = "Mémoire visuelle – Les formes cachées"
SECONDS = 8
ROUNDS = (
    ("grid_1", "en haut à droite", ("le cercle", "le carré", "le triangle"), "2"),
    ("grid_2", "en bas au milieu", ("l’étoile", "la croix", "le losange"), "1"),
    ("grid_3", "en bas à gauche", ("le carré", "l’étoile", "le cercle"), "3"),
)


@quiz_session
def main():
    print(f"\n{DISPLAY_NAME}")
    print("Mémorise la place des six formes. Une question suivra chaque image.")
    print(f"Tu as {SECONDS} secondes par image. Appuie sur Entrée pour la fermer plus tôt.")
    viewer = PictureViewer()
    score = 0
    for number, (picture_id, position, options, answer) in enumerate(shuffled(ROUNDS), 1):
        options, correct = shuffled_choices(options, int(answer) - 1)
        title = f"Image {number}/{len(ROUNDS)}"
        while True:
            command = input(f"\n{title} — Entrée pour voir l’image ou Q pour quitter : ").strip().lower()
            if command in {"q", "0"}:
                return
            if not command:
                break
            print("Choix invalide. Réessaie.")
        while True:
            if not viewer.show(picture_id, seconds=SECONDS, title=title):
                print("Impossible d’afficher l’image. Vérifie l’installation et l’accès à un écran.")
                return
            print(f"Quelle forme était {position} ?")
            choice = choose_index(
                [*options, "Revoir l’image (R)"], shortcuts={"r": len(options)}, exit_keys=("q", "0")
            )
            if choice != len(options):
                break
        if choice == correct:
            score += 1
            print("Bravo !")
        else:
            print(f"C’était {options[correct]} {position}.")
    print(f"Ton score : {score}/{len(ROUNDS)}")
    log_result("visual_memory", score / len(ROUNDS) * 100)
