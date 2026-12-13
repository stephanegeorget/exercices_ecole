# Standard quiz scope

Use `exercices/quiz.py` only for rounds of independent, equally weighted questions with one correct choice each. The order of questions and choices must be interchangeable. Leave other activities in their existing modules. Do not add engine hooks, wrappers or base classes just to make a one-off fit.

## Keep these activities independent

| Module | What needs to stay intact |
| --- | --- |
| `francais_cloze_dictations` | Teacher and student screens, text masking, editing, stored texts and attempts |
| `musique_notes_portee` | Staff drawing, spatial navigation and tracking which notes have been matched |
| `francais_grilles_mystere` | Puzzle generation, word placement and grid interaction |
| `math_eucl_div`, `math_multiplication_1chiffre` | Column arithmetic, intermediate calculations and visual feedback |
| `visual_memory` | Timed picture viewing and replay within a question |
| `math_tables_multiplication` | History-based difficulty, generated products and direct numeric answers |
| `math_association_facteurs_images`, `geometrie_triangle_isocele_angles_image` | Related mini-questions and intermediate explanations for each problem |
| `math_chapitre_6_calcul_reflechi`, `math_exercices_2_3_4_recettes` | Guided steps that depend on earlier calculations |
| `francais_imparfait_indicatif`, `francais_imparfait_passe_simple` | Inline completion with group filters, or tense classification before choosing the verb |
| `francais_passe_compose_terminaisons` | Skill diagnostics, blocks and targeted remediation |
| `ocean_currents` | Lesson selection, first-attempt grade and ungraded retries |
| `anglais_alphabet_couleurs`, `anglais_pets_animals`, `anglais_school_uniform`, `anglais_sports_arts_actions` | Combined activities with written work, practice or several scoring phases |
| `anglais_hello_world`, `hist_test` | Unscored reading activities |

Also leave written-answer exercises, mixed single/multiple-answer history and geography quizzes, and activities with custom menus, grading or feedback alone during standard migrations. Skip any uncertain case. A separate request is needed to change a specialized activity.

## Standard examples

- `physique_proprietes_eau_liquide` uses a short single-choice round and gives encouragement based on the result.
- `geometrie_cercles_disques` adds a reminder after an incorrect answer.

Keep the lesson and its French content in the exercise module. Supply `Question` objects to a `Quiz` and call `QuizSession(module_name, quiz).run()` once. The result is `None` on cancellation. Completed attempts already have a saved grade under the original module name. A standalone `Quiz.run()` is ungraded practice and propagates cancellation to its caller.
