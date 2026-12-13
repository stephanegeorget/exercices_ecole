"""Ocean currents lesson and true-or-false investigation."""

DISPLAY_NAME = "Les courants marins – Où sont passés les canards ?"

STORY = """Imagine qu’une caisse de canards en plastique tombe d’un bateau.
Des mois plus tard, on retrouve un canard sur une côte proche de l’Arctique
et un autre près de l’Antarctique. Comment ont-ils pu aller si loin ?"""

LESSONS = (
    ("Une rivière dans la mer", """Un courant marin est un déplacement d’eau dans une direction donnée.
Imagine une bouée qui monte et descend au passage des vagues. Si elle
s’éloigne peu à peu du port, un courant peut l’entraîner. Il peut aussi
transporter de petits animaux comme les méduses sur des milliers de kilomètres.

Il existe des courants en surface et en profondeur. Un courant est dit chaud
ou froid quand on compare son eau à celle des régions qu’il traverse."""),
    ("Qu’est-ce qui met l’eau en mouvement ?", """Près de l’équateur, les rayons du Soleil arrivent plus directement qu’aux
pôles. Ils y chauffent davantage l’océan. Ce chauffage inégal contribue
aussi à créer les vents. En soufflant sur la mer, les vents entraînent
l’eau de surface.

Compare deux échantillons d’un litre d’eau de mer de même salinité.
L’un est à 5 °C et l’autre à 20 °C.
Le litre froid est plus lourd. On dit que son eau est plus dense.
Dans la mer, cette eau peut plonger sous l’eau chaude, qui tend à remonter.
Le sel compte aussi : plus l’eau est salée, plus elle est dense à température
égale. Ces différences de densité alimentent des courants profonds."""),
    ("Sur la piste des canards", """Nos canards flottent. Les courants de surface les emportent et le vent
peut aussi les pousser. Deux canards partis ensemble peuvent se séparer
si l’un rejoint un courant qui va vers le nord et l’autre un courant
qui va vers le sud. Un courant chaud peut ainsi gagner une région froide.

Les vents, la rotation de la Terre et les contours des continents orientent
les courants. Certains forment de grandes boucles appelées gyres.
Un canard peut donc revenir près de son point de départ après un long voyage !"""),
)

# Each statement has a truth value and a short explanation.
QUESTIONS = (
    (
        ("Une méduse peut parcourir des milliers de kilomètres grâce à un courant.", True,
         "Le courant transporte l’eau et les animaux qui dérivent avec elle."),
        ("Sous la surface de l’océan, l’eau reste toujours immobile.", False,
         "Des courants circulent aussi en profondeur."),
        ("Un courant peut être plus froid que l’eau qu’il traverse.", True,
         "On parle alors d’un courant froid. Il existe aussi des courants chauds."),
        ("Un écart de température peut contribuer à créer un courant.", True,
         "La température modifie la densité de l’eau de mer."),
        ("À salinité égale, l’eau de mer à 5 °C tend à plonger sous celle à 20 °C.", True,
         "L’eau froide est ici plus dense. L’eau chaude, moins dense, tend à remonter."),
    ),
    (
        ("Le vent peut entraîner l’eau à la surface de l’océan.", True,
         "En soufflant sur la mer, le vent transmet une partie de son mouvement à l’eau."),
        ("Ce sont les vagues qui font plonger l’eau dense près des pôles.", False,
         "En se refroidissant, une eau assez salée devient plus dense et peut plonger."),
        ("Le Soleil chauffe autant l’océan aux pôles qu’à l’équateur.", False,
         "Aux pôles, les rayons sont plus inclinés. Leur énergie se répartit sur une plus grande surface."),
        ("Si deux eaux de mer sont aussi salées, leur température ne peut plus influencer leur mouvement.", False,
         "Même avec autant de sel, l’eau à 5 °C est plus dense que celle à 20 °C."),
        ("Le Soleil peut mettre l’eau en mouvement par l’intermédiaire du vent.", True,
         "Le chauffage inégal de la Terre contribue à créer les vents qui entraînent l’eau."),
    ),
    (
        ("Dans notre enquête, les courants de surface peuvent expliquer la dérive des canards vers les régions polaires.", True,
         "Les canards flottent et suivent en partie le déplacement de l’eau de surface."),
        ("Pour atteindre des côtes aussi éloignées, les canards ont dû nager.", False,
         "Ces jouets dérivent sans moteur ni effort, poussés par l’eau et le vent."),
        ("Un canard peut rejoindre une région froide en suivant un courant chaud.", True,
         "Un courant peut transporter de l’eau chaude de l’équateur vers les pôles."),
        ("Une grande boucle formée par plusieurs courants s’appelle un gyre.", True,
         "Un objet pris dans cette circulation peut tourner longtemps dans le même océan."),
        ("Deux canards entraînés par des courants différents iront forcément dans le même sens.", False,
         "Les courants suivent des directions variées. Les canards peuvent donc se séparer."),
    ),
)


def ask(question):
    statement, expected, explanation = question
    print(statement)
    while True:
        reply = input("Vrai ou faux ? (V/F, 0 pour revenir au menu) ").strip().lower()
        if reply == "0":
            return None
        if reply in ("v", "vrai", "f", "faux"):
            break
        print("Écris V pour vrai ou F pour faux.")
    correct = reply.startswith("v") == expected
    print("Bravo !" if correct else "À revoir.", "Vrai." if expected else "Faux.", explanation)
    return correct


def quiz():
    missed = []
    total = sum(map(len, QUESTIONS))
    for (title, _), group in zip(LESSONS, QUESTIONS):
        print(f"\n--- {title} ---")
        for number, question in enumerate(group, 1):
            print(f"\n{number}/{len(group)} ", end="")
            result = ask(question)
            if result is None:
                return
            if not result:
                missed.append(question)
    print(f"\nScore du premier essai : {total - len(missed)}/{total}")
    if missed and input("Revoir les erreurs ? (O/N) ").strip().lower() in ("o", "oui"):
        recovered = 0
        for question in missed:
            result = ask(question)
            if result is None:
                return
            recovered += result
        print(f"Réponses corrigées : {recovered}/{len(missed)}")


def main():
    print(f"\n{DISPLAY_NAME}\n\n{STORY}")
    while True:
        choice = input("\n1. Lire la leçon\n2. Vrai ou faux\n0. Retour\nTon choix : ").strip()
        if choice == "0":
            return
        if choice == "1":
            for title, lesson in LESSONS:
                print(f"\n{title}\n\n{lesson}")
                if input("\nEntrée pour continuer, 0 pour revenir au menu : ").strip() == "0":
                    break
        elif choice == "2":
            quiz()
        else:
            print("Choisis 1, 2 ou 0.")
