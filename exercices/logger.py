from __future__ import annotations

"""Simple logging utilities for exercises.

Each entry records the UTC timestamp, the exercise name and the final
score as a percentage.  Data is stored in JSON Lines format so it is easy
to append and parse.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path(__file__).with_name("exercise_log.jsonl")


def log_result(exercise: str, score: float | None) -> None:
    """Save a completed percentage. An unscored activity creates no entry."""
    if score is None:
        return

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "exercise": exercise,
        "score": score,
    }
    try:
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except OSError:
        print("Impossible d’enregistrer le score. Vérifie les droits d’écriture.")


def get_scores(exercise: str, limit: int | None = None) -> list[float]:
    """Return past scores for ``exercise``.

    Parameters
    ----------
    exercise:
        Name of the exercise to filter in the log.
    limit:
        If provided, only the last ``limit`` scores are returned.
    """

    names = [exercise]
    if exercise == "anglais_alphabet_couleurs":
        names.append("anglais_alphabet_presentation")

    scores: list[float] = []
    try:
        with LOG_FILE.open("rb") as f:
            for line in f:
                try:
                    data = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(data, dict) or data.get("exercise") not in names:
                    continue
                score = data.get("score")
                if type(score) in (int, float) and 0 <= score <= 100:
                    scores.append(float(score))
    except FileNotFoundError:
        return []
    except OSError:
        print("Impossible de lire l’historique des scores.")
        return []

    if limit is None:
        return scores
    return scores[-limit:] if limit > 0 else []
