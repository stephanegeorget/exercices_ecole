"""Point d'entrée pour le programme exercices."""

import os
import sys
import subprocess
from pathlib import Path

from . import (
    anglais_alphabet_couleurs,
    anglais_big_test_inside_out,
    anglais_hello_world,
    anglais_jours_semaine,
    anglais_pets_animals,
    anglais_school_uniform,
    anglais_sports_arts_actions,
    anglais_spelling_bee_contest,
    francais_cloze_dictations,
    francais_grilles_mystere,
    francais_homophones_a_as_a_on_ont,
    francais_homophones_ai_es_est_et_son_sont,
    francais_futur_simple_terminaisons,
    francais_present_indicatif,
    francais_present_imperatif,
    francais_imparfait_indicatif,
    francais_imparfait_passe_simple,
    francais_journal_chat_assassin,
    francais_passe_compose_terminaisons,
    francais_plus_que_parfait_quizz,
    francais_passe_simple_terminaisons,
    geometrie_appartenance,
    geometrie_cercles_disques,
    geometrie_notation,
    geometrie_triangle_isocele_angles_image,
    geographie_habiter_espaces_agricoles,
    visual_memory,
    hist_test,
    histoire_prehistoire_neolithique,
    histoire_premiers_etats_premieres_ecritures,
    histoire_rome_du_mythe_a_larcheologie,
    math_comparaison_encadrement_decimaux,
    math_association_facteurs_images,
    math_chapitre_6_calcul_reflechi,
    math_exercices_2_3_4_recettes,
    math_nombres_entiers_et_decimaux,
    math_nombres_decimaux,
    math_eucl_div,
    math_multiplication_1chiffre,
    math_tables_multiplication,
    musique_cest_quoi,
    musique_notes_portee,
    physique_changements_etats,
    physique_proprietes_eau_liquide,
    sciences_vivant_non_vivant,
    ocean_currents,
    star_wars_quiz,
)

# Les modules d'exercices sont listés ici pour apparaître dans le menu.
# Chaque module définit sa propre chaîne ``DISPLAY_NAME`` utilisée pour
# afficher un intitulé lisible par un humain.
CATEGORIES = [
    (
        "Anglais",
        [
            anglais_hello_world,
            anglais_jours_semaine,
            anglais_alphabet_couleurs,
            anglais_spelling_bee_contest,
            anglais_pets_animals,
            anglais_school_uniform,
            anglais_sports_arts_actions,
            anglais_big_test_inside_out,
        ],
    ),
    (
        "Français",
        [
            francais_cloze_dictations,
            francais_imparfait_indicatif,
            francais_imparfait_passe_simple,
            francais_journal_chat_assassin,
            francais_futur_simple_terminaisons,
            francais_present_indicatif,
            francais_present_imperatif,
            francais_passe_compose_terminaisons,
            francais_plus_que_parfait_quizz,
            francais_passe_simple_terminaisons,
            francais_grilles_mystere,
            francais_homophones_a_as_a_on_ont,
            francais_homophones_ai_es_est_et_son_sont,
        ],
    ),
    (
        "Mathématiques",
        [
            math_eucl_div,
            math_multiplication_1chiffre,
            math_tables_multiplication,
            math_nombres_decimaux,
            math_comparaison_encadrement_decimaux,
            math_nombres_entiers_et_decimaux,
            math_exercices_2_3_4_recettes,
            math_association_facteurs_images,
            math_chapitre_6_calcul_reflechi,
            geometrie_appartenance,
            geometrie_cercles_disques,
            geometrie_notation,
            geometrie_triangle_isocele_angles_image,
        ],
    ),
    (
        "Sciences",
        [
            physique_changements_etats,
            physique_proprietes_eau_liquide,
            sciences_vivant_non_vivant,
            ocean_currents,
        ],
    ),
    (
        "Musique",
        [
            musique_notes_portee,
            musique_cest_quoi,
        ],
    ),
    (
        "Histoire",
        [
            hist_test,
            histoire_prehistoire_neolithique,
            histoire_premiers_etats_premieres_ecritures,
            histoire_rome_du_mythe_a_larcheologie,
        ],
    ),
    (
        "Géographie",
        [
            geographie_habiter_espaces_agricoles,
        ],
    ),
    (
        "Autres",
        [
            star_wars_quiz,
            visual_memory,
        ],
    ),
]


def update_and_restart() -> None:
    """Replace the running menu only after the updated package imports successfully."""
    repo_dir = Path(__file__).resolve().parent.parent
    requirements = repo_dir / "requirements.txt"
    try:
        print("Recherche des mises à jour…", flush=True)
        error = "Impossible de récupérer la mise à jour. Consultez le message de Git ci-dessus."
        try:
            # Git and SSH must be able to prompt directly in the user's terminal.
            subprocess.run(["git", "pull", "--ff-only"], cwd=repo_dir, check=True)
        except FileNotFoundError:
            print("Git est introuvable. Installez Git puis réessayez.")
            return

        if requirements.exists():
            print("Mise à jour des dépendances Python…", flush=True)
            error = "Impossible d’installer les dépendances. Vérifiez la connexion et les droits d’installation."
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pip",
                    "install",
                    "--upgrade",
                    "--no-input",
                    "-r",
                    str(requirements),
                ],
                cwd=repo_dir,
                check=True,
                capture_output=True,
            )

        # A fresh interpreter checks the new files, bypassing our loaded modules.
        error = "Impossible de charger la nouvelle version. Le programme actuel reste ouvert."
        subprocess.run(
            [sys.executable, "-c", "import exercices.__main__"],
            check=True,
            capture_output=True,
        )

        error = "Impossible de redémarrer. Relancez le programme avec « python -m exercices »."
        print("Mise à jour terminée. Redémarrage…", flush=True)
        command = [sys.executable, "-m", "exercices", *sys.argv[1:]]
        if sys.platform == "win32":
            # cmd.exe waits for the original process. Keep it alive while the
            # updated menu uses the console, then exit without reopening this menu.
            subprocess.run(command, cwd=repo_dir, check=True)
            raise SystemExit(0)
        os.execv(sys.executable, command)
    except (OSError, subprocess.CalledProcessError):
        print(error)
    except KeyboardInterrupt:
        print("\nMise à jour interrompue. Retour au menu.")


def _display_category_menu():
    """Affiche le menu des catégories et renvoie le choix de l'utilisateur."""

    print("Choisissez une catégorie :")
    for index, (category_name, _) in enumerate(CATEGORIES, start=1):
        print(f"{index}. {category_name}")

    update_index = len(CATEGORIES) + 1
    print(f"{update_index}. Mettre à jour le logiciel")
    print("0. Quitter")
    return input("Votre choix : ")


def _display_exercise_menu(category_name, modules):
    """Affiche un sous-menu pour la catégorie ``category_name``."""

    print(f"\n=== {category_name} ===")
    for index, module in enumerate(modules, start=1):
        print(f"{index}. {module.DISPLAY_NAME}")
    print("0. Retour")
    return input("Votre choix : ")


def main():
    """Affiche un menu à deux niveaux et lance l'exercice choisi."""

    while True:
        choice = _display_category_menu()
        if choice.strip().lower() in {"0", "q"}:
            break

        update_index = len(CATEGORIES) + 1
        if choice == str(update_index):
            update_and_restart()
            continue

        try:
            category_index = int(choice) - 1
            if category_index < 0:
                raise ValueError
            category_name, modules = CATEGORIES[category_index]
        except (ValueError, IndexError):
            print("Choix invalide\n")
            continue

        while True:
            sub_choice = _display_exercise_menu(category_name, modules)
            if sub_choice.strip().lower() in {"0", "q"}:
                print()
                break

            try:
                module_index = int(sub_choice) - 1
                if module_index < 0:
                    raise ValueError
                module = modules[module_index]
            except (ValueError, IndexError):
                print("Choix invalide\n")
                continue

            print()
            module.main()
            print()


if __name__ == "__main__":
    main()
