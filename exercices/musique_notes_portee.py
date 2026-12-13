from __future__ import annotations

"""Match notes on a treble staff to their names."""

import curses

from .logger import log_result

DISPLAY_NAME = "Musique : Relier les notes sur la portée"

# Keep the entire board within a standard 80 x 24 terminal.
MIN_HEIGHT = 24
MIN_WIDTH = 80
WIDTH = 76
STAFF_TOP = 4
TREBLE_CLEF = (
    "     /\\",
    "    /  |",
    "    | /",
    "    |/",
    "   /|",
    "  / |",
    " /  |__",
    "|  /|  \\",
    "| ( |   |",
    " \\  |  /",
    "  '-+-'",
    "    |",
    "  (_/",
)

# Vertical offsets are half-spaces from the top line, in treble clef.
NOTES = [
    {"name": name, "row": STAFF_TOP + offset, "col": 14 + 8 * i}
    for i, (name, offset) in enumerate(
        (
            ("Do du bas", 10),
            ("Ré", 9),
            ("Mi", 8),
            ("Fa", 7),
            ("Sol", 6),
            ("La", 5),
            ("Si", 4),
            ("Do du haut", 3),
        )
    )
]
TOTAL_NOTES = len(NOTES)

OPTION_LAYOUT = [
    ["Fa", "Sol", "Mi"],
    ["Do du haut", "Ré"],
    ["Si", "La", "Do du bas"],
]


def _first_available(solved: set[str]) -> tuple[int, int] | None:
    """Retourne la première bulle encore disponible."""

    for row_index, row in enumerate(OPTION_LAYOUT):
        for col_index, name in enumerate(row):
            if name not in solved:
                return row_index, col_index
    return None


def _move_horizontal(
    solved: set[str],
    position: tuple[int, int],
    direction: int,
) -> tuple[int, int]:
    """Déplace le curseur horizontalement en ignorant les bulles déjà utilisées."""

    row_index, col_index = position
    row = OPTION_LAYOUT[row_index]
    if not row:
        return position
    next_col = col_index
    for _ in range(len(row)):
        next_col = (next_col + direction) % len(row)
        if row[next_col] not in solved:
            return row_index, next_col
    return position


def _move_vertical(
    solved: set[str],
    position: tuple[int, int],
    direction: int,
) -> tuple[int, int]:
    """Déplace le curseur verticalement vers une ligne possédant une bulle libre."""

    row_index, col_index = position
    new_row = row_index
    while True:
        new_row += direction
        if new_row < 0 or new_row >= len(OPTION_LAYOUT):
            return position
        candidates = [
            idx for idx, name in enumerate(OPTION_LAYOUT[new_row]) if name not in solved
        ]
        if candidates:
            closest = min(candidates, key=lambda idx: abs(idx - col_index))
            return new_row, closest


def _colors():
    """Keep the same visual cues on monochrome consoles."""
    try:
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_CYAN, -1)
        curses.init_pair(2, curses.COLOR_GREEN, -1)
        return curses.color_pair(1), curses.color_pair(2)
    except curses.error:
        return 0, 0


def _draw_staff(screen, top, left, highlight, solved, accent, success):
    """Draw the five lines, clef, note stems and completed associations."""
    for offset in range(0, 9):
        line = "─" if offset % 2 == 0 else " "
        screen.addstr(
            top + STAFF_TOP + offset,
            left,
            "│" + line * (WIDTH - 3) + "║│",
            curses.A_DIM,
        )

    for y, line in enumerate(TREBLE_CLEF):
        for x, char in enumerate(line):
            if char != " ":
                screen.addstr(top + 2 + y, left + 3 + x, char, curses.A_BOLD)

    for index, note in enumerate(NOTES):
        y, x = top + note["row"], left + note["col"]
        active = index == highlight
        found = note["name"] in solved
        style = curses.A_NORMAL
        if active or found:
            style = curses.A_BOLD | (accent if active else success)
        if note["row"] == STAFF_TOP + 10:
            screen.addstr(y, x - 3, "───────")
        # Stems point down from the middle line upwards.
        direction = 1 if note["row"] <= STAFF_TOP + 4 else -1
        for distance in range(1, 4):
            stem_row = y + direction * distance
            stroke = (
                "┼"
                if stem_row in range(top + STAFF_TOP, top + STAFF_TOP + 9, 2)
                else "│"
            )
            screen.addstr(stem_row, x - direction, stroke, style)
        if active:
            screen.addstr(
                y, x - 1, "┌● " if direction == 1 else " ●┘", style | curses.A_REVERSE
            )
        else:
            head = "●" if found else "○"
            if direction == 1:
                screen.addstr(y, x - 1, "┌" + head, style)
            else:
                screen.addstr(y, x, head + "┘", style)
        if found or active:
            label = note["name"] if found else "?"
            screen.addstr(top + 15, x - len(label) // 2, label, style)


def _draw_options(screen, top, left, selection, solved, accent, success):
    """Group choices in the same rows the arrow keys traverse."""
    for row_index, row in enumerate(OPTION_LAYOUT):
        start = left + (WIDTH - len(row) * 20) // 2
        for col_index, name in enumerate(row):
            style = curses.A_NORMAL
            if name in solved:
                text = f"✓ {name}"
                style = curses.A_DIM | success
            elif selection == (row_index, col_index):
                text = f"▶ {name} ◀"
                style = curses.A_REVERSE | curses.A_BOLD | accent
            else:
                text = f"[ {name} ]"
            screen.addstr(
                top + 17 + row_index, start + 20 * col_index, text.center(20), style
            )


def _render(stdscr, highlight, selection, solved, feedback, colors):
    """Center the board and keep controls separate from the staff."""
    height, width = stdscr.getmaxyx()
    stdscr.erase()
    if height < MIN_HEIGHT or width < MIN_WIDTH:
        stdscr.addnstr(
            0, 0, "Agrandis la fenêtre (80 × 24) ou tape Q.", max(0, width - 1)
        )
        stdscr.refresh()
        return

    top = (height - MIN_HEIGHT) // 2
    left = (width - WIDTH) // 2
    accent, success = colors
    progress = "● " * len(solved) + "○ " * (TOTAL_NOTES - len(solved))
    status = f"{progress}  {len(solved)}/{TOTAL_NOTES}"
    stdscr.addstr(top, left, "Relie les notes à leur nom", curses.A_BOLD)
    stdscr.addstr(top, left + WIDTH - len(status), status, curses.A_BOLD | success)
    for row in (1, 16, 20):
        stdscr.addstr(top + row, left, "─" * WIDTH, curses.A_DIM)
    _draw_staff(stdscr, top, left, highlight, solved, accent, success)
    _draw_options(stdscr, top, left, selection, solved, accent, success)
    stdscr.addstr(top + 21, left, feedback.center(WIDTH), curses.A_BOLD)
    if selection is not None:
        hint = "← ↑ ↓ →  Choisir      Entrée  Valider      Q  Quitter"
        stdscr.addstr(top + 23, left, hint.center(WIDTH))
    stdscr.refresh()


def _run_curses(stdscr: curses.window) -> dict[str, object]:
    """Handle keyboard navigation and matching."""

    curses.curs_set(0)
    stdscr.keypad(True)
    stdscr.nodelay(False)

    colors = _colors()
    solved_names: set[str] = set()
    selection = _first_available(solved_names)
    missed_notes = set()
    note_index = 0
    feedback = "Quel est le nom de la note en surbrillance ?"
    aborted = False

    while note_index < TOTAL_NOTES:
        _render(stdscr, note_index, selection, solved_names, feedback, colors)
        key = stdscr.getch()
        if key in (ord("q"), ord("Q"), 27):
            aborted = True
            break
        height, width = stdscr.getmaxyx()
        if height < MIN_HEIGHT or width < MIN_WIDTH:
            continue
        if selection is None:
            selection = _first_available(solved_names)
        if selection is None:
            break
        if key in (curses.KEY_LEFT, ord("h")):
            selection = _move_horizontal(solved_names, selection, -1)
        elif key in (curses.KEY_RIGHT, ord("l")):
            selection = _move_horizontal(solved_names, selection, 1)
        elif key in (curses.KEY_UP, ord("k")):
            selection = _move_vertical(solved_names, selection, -1)
        elif key in (curses.KEY_DOWN, ord("j")):
            selection = _move_vertical(solved_names, selection, 1)
        elif key in (curses.KEY_ENTER, 10, 13, ord(" ")):
            row_index, col_index = selection
            choice = OPTION_LAYOUT[row_index][col_index]
            current_note = NOTES[note_index]
            if choice == current_note["name"]:
                solved_names.add(choice)
                feedback = f"Bravo ! Tu as trouvé « {choice} ». À la suivante !"
                note_index += 1
                selection = _first_available(solved_names)
            else:
                missed_notes.add(note_index)
                feedback = f"Non, ce n'est pas '{choice}'. Essaie encore !"
        else:
            feedback = "Utilise les flèches pour te déplacer et Entrée pour valider."

    if note_index >= TOTAL_NOTES and not aborted:
        selection = None
        feedback = (
            "Bravo ! Toutes les notes sont reliées. Appuie sur Entrée pour quitter."
        )
        highlight: int | None = None
    else:
        highlight = note_index if note_index < TOTAL_NOTES else None
        if aborted:
            selection = None
            feedback = (
                "Exercice interrompu. Appuie sur Entrée ou 'q' pour revenir au menu."
            )
        else:
            feedback = "Appuie sur Entrée pour revenir au menu."

    while True:
        _render(stdscr, highlight, selection, solved_names, feedback, colors)
        key = stdscr.getch()
        if key in (10, 13, ord("q"), ord("Q"), 27):
            break

    return {
        "correct": sum(i not in missed_notes for i in range(note_index)),
        "solved": len(solved_names),
        "total": TOTAL_NOTES,
        "completed": not aborted and note_index >= TOTAL_NOTES,
    }


def main() -> None:
    """Lance l'exercice interactif de reconnaissance des notes."""

    try:
        result = curses.wrapper(_run_curses)
    except curses.error:
        print("Le terminal ne supporte pas l'affichage interactif de cet exercice.")
        return

    if not result["completed"]:
        print(f"Tu as relié {result['solved']} note(s). Reviens quand tu veux !")
        return

    correct = int(result["correct"])
    total = int(result["total"])
    score = (correct / total * 100) if total else 0.0

    print(f"Bravo ! Tu as reconnu {correct} note(s) sur {total} du premier coup.")
    log_result("musique_notes_portee", score)


if __name__ == "__main__":
    main()
