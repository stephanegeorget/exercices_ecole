"""Circles and disks lesson and quiz."""

from .quiz import Question, Quiz, QuizSession
from .utils import BOLD, CYAN, RESET, show_lesson

DISPLAY_NAME = "Géométrie : Cercles et disques"

QUIZ = Quiz(
    (
        Question(
            "Un cercle de centre O possède un rayon de 5 cm. Quelle est la longueur du diamètre ?",
            choices=("2,5 cm", "5 cm", "10 cm"),
            answer="10 cm",
            explanation="Le diamètre vaut deux fois le rayon : 2 × 5 = 10 cm.",
        ),
        Question(
            "Si M est un point du cercle de centre O et de rayon 3 cm, combien mesure OM ?",
            choices=("3 cm", "6 cm", "On ne peut pas savoir"),
            answer="3 cm",
            explanation="Tous les points du cercle sont à la distance r du centre, ici 3 cm.",
        ),
        Question(
            "Le point P vérifie OP = 2,8 cm alors que le cercle de centre O a un rayon de 3 cm. Où se situe P ?",
            choices=(
                "Sur le cercle",
                "À l'intérieur du disque",
                "À l'extérieur du disque",
            ),
            answer="À l'intérieur du disque",
            explanation="Sa distance au centre est plus petite que le rayon, il appartient au disque mais pas au cercle.",
        ),
        Question(
            "Quel segment correspond toujours à un diamètre ?",
            choices=(
                "Un segment reliant deux points quelconques du cercle",
                "Un segment qui passe par O et relie deux points du cercle",
                "Un segment partant de O et allant vers un point du cercle",
            ),
            answer="Un segment qui passe par O et relie deux points du cercle",
            explanation="Un diamètre doit passer par le centre et relier deux points opposés du cercle.",
        ),
        Question(
            "On sait que Q et R sont tous deux à 4 cm du point O. Que peut-on affirmer ?",
            choices=(
                "Q et R appartiennent au cercle de centre O et de rayon 4 cm",
                "Q appartient au cercle mais R au disque",
                "Ils sont à l'extérieur du disque",
            ),
            answer="Q et R appartiennent au cercle de centre O et de rayon 4 cm",
            explanation="Deux points à la même distance r de O appartiennent au cercle de centre O et de rayon r.",
        ),
        Question(
            "Lequel de ces énoncés est correct ?",
            choices=(
                "Le disque contient le cercle et tous les points situés à une distance strictement inférieure au rayon.",
                "Le disque correspond uniquement à l'intérieur du cercle, sans sa frontière.",
                "Le disque regroupe tous les points situés exactement à la distance r du centre.",
            ),
            answer="Le disque contient le cercle et tous les points situés à une distance strictement inférieure au rayon.",
            explanation="Par définition, le disque contient le cercle (distance = r) et les points dont la distance est plus petite.",
        ),
    )
)


def main() -> None:
    lesson = f"""
{CYAN}{BOLD}🟢  Cercles et disques  🟢{RESET}

{BOLD}Définition :{RESET} Un cercle de centre O est constitué de tous les points situés à la
même distance du point O. Cette distance est appelée le {BOLD}rayon{RESET} et se note
souvent r.

             M
        •           •
     ╱                   ╲
   ╱                       ╲
 A •           O             • B
   ╲                       ╱
     ╲                   ╱
        •           •
             N

Les segments [OA], [OB], [OM] sont des {BOLD}rayons{RESET}. Ils ont tous la même longueur r.

{BOLD}Diamètre :{RESET} un diamètre est un segment qui passe par le centre O et relie deux
points opposés du cercle. Sa longueur vaut {BOLD}2 × r{RESET}.

    •-----•-----•
    A     O     C

{BOLD}Disque :{RESET} le disque de centre O et de rayon r est l'ensemble des points dont la
distance à O est {BOLD}inférieure ou égale{RESET} à r. Il comprend donc le cercle et tout
l'intérieur.

{BOLD}Propriété 1 :{RESET} Tous les points d'un cercle de centre O sont à la même distance r
de O.
{BOLD}Propriété 2 :{RESET} Si deux points M et N sont à la même distance de O, alors ils
appartiennent au cercle de centre O et de rayon r.

{BOLD}Exemples :{RESET}
- Si le rayon vaut 4 cm, alors un diamètre mesure 8 cm.
- Si OM = 4 cm et ON = 3,5 cm, alors M appartient au cercle de rayon 4 cm tandis que N
  appartient seulement au disque (car sa distance est plus petite que 4 cm).
"""

    show_lesson(lesson)

    print("Choisis la bonne réponse :")
    QuizSession("geometrie_cercles_disques", QUIZ).run()


if __name__ == "__main__":
    main()
