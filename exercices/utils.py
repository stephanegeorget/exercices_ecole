"""Small helpers used by the different lessons.

This module centralises behaviour that is shared by several exercises,
such as displaying long pieces of text in a scrollable box.
"""

from __future__ import annotations

from functools import wraps
import os
import select
import shutil
import sys
import textwrap
from typing import List, Sequence, Set

import pydoc
try:  # ``msvcrt`` is only available on Windows
    import msvcrt
except Exception:  # pragma: no cover - import will fail on non-Windows
    msvcrt = None  # type: ignore[assignment]
try:  # Arrow-key handling on POSIX
    import termios
    import tty
except Exception:  # pragma: no cover - not available everywhere
    termios = None  # type: ignore[assignment]
    tty = None  # type: ignore[assignment]


CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


def scroll_text(text: str, exit_letter: str = "q", hint: str | None = None) -> None:
    """Display ``text`` inside a scrollable pager.

    The pager always shows a hint about which key to press to exit.  On
    Windows a small custom implementation is used so emojis display
    correctly.  Elsewhere :func:`pydoc.pager` is still leveraged but the
    hint is added at the beginning and end of the text so the user knows
    to press ``exit_letter`` to continue.

    Parameters
    ----------
    text:
        The content to display.
    exit_letter:
        Key that closes the pager.
    hint:
        Message shown to the user.  Defaults to ``"Tape '{exit_letter}' pour continuer"``.
    """

    if hint is None:
        hint = f"Tape '{exit_letter}' pour continuer"

    if os.name == "nt" and msvcrt is not None:  # pragma: no cover - can't test on Linux
        # Add the hint to the top of the text and keep another copy on the
        # bottom line that remains visible while scrolling.
        _scroll_text_windows(f"{hint}\n\n{text}", exit_letter, hint)
    else:  # fall back to pydoc's pager elsewhere
        decorated = f"{hint}\n\n{text}\n\n{hint}"
        try:
            pydoc.pager(decorated)
        except Exception:
            print(decorated)


def _scroll_text_windows(text: str, exit_letter: str, hint: str) -> None:  # pragma: no cover - Windows only
    """Simple pager for Windows that keeps emojis intact."""

    lines: List[str] = text.splitlines()
    height = shutil.get_terminal_size().lines - 1
    top = 0

    def clear() -> None:
        os.system("cls")

    while True:
        clear()
        window = lines[top : top + height]
        for line in window:
            print(line)
        # pad with blank lines so the hint stays at the bottom
        for _ in range(height - len(window)):
            print()
        print(hint)

        key = msvcrt.getwch()
        # Arrow keys are reported as a two-character sequence starting
        # with ``\xe0``.  The second character identifies the direction.
        if key in ("\x00", "\xe0"):
            key = msvcrt.getwch()
            if key == "H":  # Up arrow
                top = max(0, top - 1)
            elif key == "P":  # Down arrow
                top = min(len(lines) - height, top + 1)
        elif key.lower() == exit_letter.lower():
            break


def show_lesson(text: str) -> None:
    """Display ``text`` in a pager with a standard quiz hint."""

    scroll_text(text, hint="Tape 'q' pour passer au quiz")


def format_fraction(
    numerator: int | str,
    denominator: int | str,
    *,
    prefix: str = "",
    suffix: str = "",
    bar: str = "─",
) -> str:
    """Return a pretty, multi-line rendering of a fraction.

    Parameters
    ----------
    numerator, denominator:
        Values to show above and below the fraction bar.
    prefix:
        Text displayed to the *left* of the bar (for example ``"2 + "`` for a
        nombre mixte).  The prefix only appears on the middle line; the other
        lines are padded with spaces so the fraction stays aligned.
    suffix:
        Text appended to the middle line, such as an explanatory equality.
    bar:
        Character used to draw the horizontal bar.  Defaults to ``"─"`` which
        renders nicely in most terminals.
    """

    numerator_str = str(numerator)
    denominator_str = str(denominator)
    width = max(len(numerator_str), len(denominator_str), 1)

    top = numerator_str.center(width)
    middle = bar * width
    bottom = denominator_str.center(width)

    left_padding = " " * len(prefix)
    right_padding = " " * len(suffix)

    return "\n".join(
        (
            f"{left_padding}{top}{right_padding}",
            f"{prefix}{middle}{suffix}",
            f"{left_padding}{bottom}{right_padding}",
        )
    )


class QuizCancelled(Exception):
    """Stop the current attempt before its completion and logging code."""


def quiz_session(func):
    """Handle cancellation at the boundary of a quiz, including nested rounds."""

    @wraps(func)
    def run(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except QuizCancelled:
            print("Retour au menu.")

    return run


def read_answer(prompt: str = "", *, quit_key: str = "q") -> str:
    """Keep written exercises free-form while rejecting empty submissions."""
    while True:
        answer = input(prompt).strip()
        if answer.lower() == quit_key:
            raise QuizCancelled
        if answer:
            return answer
        print("Réponse vide. Réessaie.")


def ask_choice_with_navigation(
    choices: Sequence[str],
    *,
    horizontal_threshold: int = 120,
    exit_keys: Sequence[str] = ("q",),
    shortcuts: dict[str, int] | None = None,
    numeric_answers: bool = False,
) -> tuple[int | None, List[str], bool]:
    """Return a valid zero-based index, labels and exit flag. Retry in place.

    Numbers normally refer to positions. Multiplication accepts the product
    itself instead, including multi-digit answers.
    """
    if not choices:
        raise ValueError("At least one choice is required")
    labels = [chr(ord("a") + i) for i in range(len(choices))]
    exits = {key.lower() for key in exit_keys}
    keys = {label: i for i, label in enumerate(labels)}
    numbers = choices if numeric_answers else map(str, range(1, len(choices) + 1))
    keys.update({number: i for i, number in enumerate(numbers)})
    keys.update(shortcuts or {})

    def text_choice():
        while True:
            answer = input("Votre réponse (Q pour quitter) : ").strip().lower()
            if answer in exits:
                return None, labels, True
            if answer in keys:
                return keys[answer], labels, False
            print("Choix invalide. Réessaie.")

    if not sys.stdin.isatty():
        for label, choice in zip(labels, choices):
            print(f"{label}) {choice}")
        return text_choice()

    layout = _pick_layout(choices, labels, horizontal_threshold)
    selected = 0
    previous_lines = 0
    digits = ""
    error = False
    while True:
        lines = _render_choices(labels, choices, selected=selected, layout=layout)
        if numeric_answers:
            lines.append(f"Résultat saisi : {digits}")
        if error:
            lines.append("Choix invalide. Réessaie.")
        _rewrite_block(lines, previous_lines)
        previous_lines = len(lines)
        key = _read_key()
        if key is None:
            return text_choice()
        if key in exits:
            return None, labels, True
        if key == "ENTER":
            if digits:
                if digits in keys:
                    return keys[digits], labels, False
                digits = ""
                error = True
            elif error:
                error = False
            else:
                return selected, labels, False
            continue
        error = False
        if numeric_answers and key.isdecimal():
            digits += key
            if digits in keys:
                selected = keys[digits]
            continue
        if numeric_answers and key in ("\b", "\x7f"):
            digits = digits[:-1]
            continue
        digits = ""
        if key in keys:
            selected = keys[key]
        elif key in ("RIGHT", "DOWN"):
            selected = (selected + 1) % len(choices)
        elif key in ("LEFT", "UP"):
            selected = (selected - 1) % len(choices)
        else:
            error = True


def choose_index(choices: Sequence[str], **kwargs) -> int:
    """Propagate Q through multi-part quizzes without recording a partial grade."""
    selected, _, quit_requested = ask_choice_with_navigation(choices, **kwargs)
    if quit_requested or selected is None:
        raise QuizCancelled
    return selected


def ask_scored_choice(choices: Sequence[str], correct: int, **kwargs) -> bool:
    """Give immediate feedback using the displayed answer order."""
    if choose_index(choices, **kwargs) == correct:
        print("✅ Bonne réponse !")
        return True
    print(f"❌ Réponse attendue : {choices[correct]}")
    return False


def _pick_layout(
    choices: Sequence[str], option_letters: Sequence[str], horizontal_threshold: int
) -> str:
    term_width = shutil.get_terminal_size(fallback=(horizontal_threshold, 24)).columns
    boxes = [_build_box(str(choice), letter) for choice, letter in zip(choices, option_letters)]
    total_width = sum(box.width for box in boxes) + (len(boxes) - 1) * 2
    # Keep the whole selection visible when boxes would wrap or scroll away.
    height = shutil.get_terminal_size().lines
    if (len(boxes) > 4 or max(box.width for box in boxes) >= term_width
            or sum(len(box.lines) + 1 for box in boxes) > height - 5):
        return "compact"
    if len(boxes) <= 3 and total_width <= min(term_width, horizontal_threshold):
        return "horizontal"
    return "vertical"


class _Box:
    def __init__(self, lines: List[str]):
        self.lines = lines
        self.width = max(len(line) for line in lines) if lines else 0


_BORDER_STYLES = {
    "single": {
        "top_left": "┌",
        "top_right": "┐",
        "bottom_left": "└",
        "bottom_right": "┘",
        "vertical": "│",
        "horizontal": "─",
    },
    "double": {
        "top_left": "╔",
        "top_right": "╗",
        "bottom_left": "╚",
        "bottom_right": "╝",
        "vertical": "║",
        "horizontal": "═",
    },
}


def _build_box(choice_text: str, label: str, *, border: str = "single") -> _Box:
    border_chars = _BORDER_STYLES.get(border, _BORDER_STYLES["single"])
    raw_lines = choice_text.splitlines() or [""]
    labelled = [f"{label}) {raw_lines[0]}"]
    spacer = " " * (len(label) + 2)
    labelled.extend(f"{spacer}{line}" for line in raw_lines[1:])

    inner_width = max(len(line) for line in labelled)
    padded = [line.ljust(inner_width) for line in labelled]
    horizontal = border_chars["horizontal"] * (inner_width + 2)
    box_lines = [f"{border_chars['top_left']}{horizontal}{border_chars['top_right']}"]
    box_lines.extend(f"{border_chars['vertical']} {line} {border_chars['vertical']}" for line in padded)
    box_lines.append(f"{border_chars['bottom_left']}{horizontal}{border_chars['bottom_right']}")
    return _Box(box_lines)


def _render_choices(
    option_letters: Sequence[str],
    choices: Sequence[str],
    *,
    selected: int,
    layout: str,
) -> List[str]:
    boxes = [
        _build_box(
            str(choice),
            letter,
            border="double" if idx == selected else "single",
        )
        for idx, (choice, letter) in enumerate(zip(choices, option_letters))
    ]
    def highlight(line: str) -> str:
        return f"{CYAN}{BOLD}{line}{RESET}"

    lines: List[str] = [
        "Flèches ou lettre : choisir • Entrée : valider • Q : quitter"
    ]
    if shutil.get_terminal_size().columns < 62:
        lines = ["↕ ↔  Entrée : OK  Q : quitter"]

    if layout == "compact":
        width = max(10, shutil.get_terminal_size().columns - 6)
        for i, (letter, choice) in enumerate(zip(option_letters, choices)):
            prefix = f"{'▶' if i == selected else ' '} {letter}) "
            rows = [
                part
                for row in choice.splitlines()
                for part in (textwrap.wrap(row, width, replace_whitespace=False) or [""])
            ]
            for j, row in enumerate(rows):
                line = (prefix if j == 0 else "     ") + row
                lines.append(highlight(line) if i == selected else line)
    elif layout == "horizontal":
        max_height = max(len(box.lines) for box in boxes)
        normalised: List[List[str]] = []
        for idx, box in enumerate(boxes):
            padded = box.lines + [" " * box.width] * (max_height - len(box.lines))
            if idx == selected:
                padded = [highlight(line) for line in padded]
            normalised.append(padded)

        for row in range(max_height):
            row_chunks = [box[row] for box in normalised]
            lines.append("  ".join(row_chunks))
        lines.append("")
    else:
        for idx, box in enumerate(boxes):
            content = box.lines
            if idx == selected:
                content = [highlight(line) for line in content]
            lines.extend(content)
            lines.append("")

    return lines


def _rewrite_block(lines: Sequence[str], previous_lines: int) -> None:
    if previous_lines:
        for _ in range(previous_lines):
            print("\033[F\033[K", end="")
    for line in lines:
        print(line)


def _read_key() -> str | None:
    if os.name == "nt" and msvcrt is not None:  # pragma: no cover - Windows
        key = msvcrt.getwch()
        if key in ("\r", "\n"):
            return "ENTER"
        if key in ("\x00", "\xe0"):
            arrow = msvcrt.getwch()
            return {"K": "LEFT", "M": "RIGHT", "H": "UP", "P": "DOWN"}.get(arrow, "INVALID")
        return key.lower()

    if termios is None or tty is None or not sys.stdin.isatty():
        return None

    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd, termios.TCSANOW)
        # Read bytes directly so a lone Escape cannot block the next key.
        char = os.read(fd, 1)
        if char in (b"\r", b"\n"):
            return "ENTER"
        if char == b"\x1b":
            sequence = b""
            while len(sequence) < 12 and select.select([fd], [], [], 0.1)[0]:
                sequence += os.read(fd, 1)
                if len(sequence) >= 2 and b"@" <= sequence[-1:] <= b"~":
                    break
            return {
                b"[A": "UP", b"[B": "DOWN", b"[C": "RIGHT", b"[D": "LEFT",
            }.get(sequence, "INVALID")
        return char.decode("ascii", errors="replace").lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


class CheckboxPrompt:
    """Select multiple answers with the keyboard."""

    def __init__(self, prompt: str, options: Sequence[str]) -> None:
        self.prompt = prompt
        self.options = list(options)
        self._selected: Set[int] = set()

    def ask(self) -> List[int]:
        """Toggle with Space or numbers, then confirm a nonempty selection."""
        print(self.prompt)
        print("Flèches : déplacer • Espace : cocher • Entrée : valider • R : effacer • Q : quitter")
        cursor = 0
        previous = 0
        interactive = sys.stdin.isatty()
        message = ""
        while True:
            lines = []
            width = max(10, shutil.get_terminal_size().columns - 1)
            for i, option in enumerate(self.options):
                marker = "▶" if i == cursor else " "
                check = "☑" if i in self._selected else "☐"
                prefix = f"{marker} {i + 1}. {check} "
                lines.extend(textwrap.wrap(
                    option, width, initial_indent=prefix, subsequent_indent=" " * len(prefix)
                ))
            if message:
                lines.append(message)
            _rewrite_block(lines, previous)
            previous = len(lines) if interactive else 0
            choice = _read_key() if interactive else None
            if choice is None:
                interactive = False
                choice = input("Numéros à cocher, puis Entrée pour valider : ").strip().lower()
            message = ""
            if choice == "q":
                raise QuizCancelled
            if choice in {"ENTER", "", "v", "valider"}:
                if self._selected:
                    return sorted(self._selected)
                message = "Coche au moins une réponse."
            elif choice in {"r", "reset", "effacer"}:
                self._selected.clear()
            elif choice in ("UP", "LEFT", "DOWN", "RIGHT"):
                step = 1 if choice in ("DOWN", "RIGHT") else -1
                cursor = (cursor + step) % len(self.options)
            elif choice == " ":
                self._selected.symmetric_difference_update({cursor})
            else:
                try:
                    numbers = _parse_numbers(choice)
                except ValueError:
                    numbers = []
                if not numbers or any(n < 1 or n > len(self.options) for n in numbers):
                    message = "Choix invalide. Réessaie."
                    continue
                self._selected.symmetric_difference_update({n - 1 for n in numbers})


def _parse_numbers(value: str) -> List[int]:
    """Parse a whitespace-separated list of integers."""

    if not value:
        raise ValueError("empty")

    numbers: List[int] = []
    for chunk in value.split():
        number = int(chunk)
        numbers.append(number)
    return numbers
