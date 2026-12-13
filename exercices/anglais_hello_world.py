"""Module anglais_hello_world - affiche Hello World"""

# Nom lisible de l'exercice pour le menu principal
DISPLAY_NAME = "Anglais : Hello World"

from .utils import scroll_text


def main() -> None:
    """Affiche le traditionnel message d'accueil."""

    scroll_text("hello world!\n")


if __name__ == "__main__":
    main()
