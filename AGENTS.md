# Repository instructions for exercices_ecole

## Language conventions

- Use English for all technical and developer-facing work, including file names, identifiers, comments, docstrings, tests, logs, developer documentation, branch names, commit messages, pull requests, and review comments.
- Keep `README.md` in French for people installing and running the application. Keep it brief and leave individual exercise descriptions in the app. Preserve literal commands, paths, and identifiers.
- Use French for everything students see, including menus, prompts, lessons, questions, hints, corrections, scores, and error messages. Preserve the target language when it is part of the lesson, such as English vocabulary in an English quiz.
- In tests, keep expected student-facing strings exactly as displayed. Write test names and explanations in English.

## Exercise architecture

- Read [standard quiz scope](docs/quiz-migration.md) before migrating exercises. Use `QuizSession` only for independent single-choice rounds. It handles navigation, randomization, cancellation and score logging.
- Leave specialized activities untouched during engine migrations, especially `francais_cloze_dictations` and `musique_notes_portee`. Skip any activity that would need special cases.

- Before adding or revising a quiz, read a comparable exercise and the shared helpers in `exercices/utils.py` and `exercices/logger.py`. See `ocean_currents.py` for retries and `anglais_school_uniform.py` for shuffled choices.
- Display lesson text with `show_lesson` or `scroll_text`. Use `ask_choice_with_navigation` for multiple-choice questions, including true/false, so students can move the highlight with the arrows, confirm with Enter, or quit with Q. Handle invalid input without counting it as an answer.
- Use `ask_scored_choice` for standard feedback or `choose_index` for custom actions. Both use the shared selector. Use `CheckboxPrompt` for multiple answers and `read_answer` for written responses. Apply `@quiz_session` to the round or exercise that should return to its menu on cancellation.
- Shuffle independent questions each round and answer options per question, including retries. Keep each answer tied to its meaning after shuffling. Preserve order when it is essential to the task.
- Save every completed scored quiz with `log_result(module_name, correct / total * 100)`. Use the stable module name without `.py`. Log once before optional error review. Leave incomplete attempts and practice corrections out of the score history.
- Test navigation, shuffled scoring, early exit, and retries. Redirect `logger.LOG_FILE` to a temporary file and verify saved percentages with `get_scores`. Keep student logs out of commits.
