"""Check the staff at each stage without requiring a physical console."""

from unittest import TestCase
from unittest.mock import Mock, patch

from exercices import musique_notes_portee as music


class StaffTest(TestCase):
    def test_complete_scale_and_answer_choices(self):
        scale = ["Do du bas", "Ré", "Mi", "Fa", "Sol", "La", "Si", "Do du haut"]
        self.assertEqual([note["name"] for note in music.NOTES], scale)
        self.assertCountEqual([name for row in music.OPTION_LAYOUT for name in row], scale)

    def test_staff_and_labels_fit_at_every_step(self):
        for height, width in [(24, 80), (25, 80), (40, 120)]:
            for count in range(music.TOTAL_NOTES + 1):
                with self.subTest(height=height, width=width, count=count):
                    screen = Mock()
                    screen.getmaxyx.return_value = (height, width)
                    solved = {note["name"] for note in music.NOTES[:count]}
                    music._render(
                        screen,
                        count if count < music.TOTAL_NOTES else None,
                        music._first_available(solved),
                        solved,
                        "Bravo !",
                        (0, 0),
                    )
                    rows = [[" "] * width for _ in range(height)]
                    for call in screen.addstr.call_args_list:
                        y, x, text = call.args[:3]
                        self.assertTrue(0 <= y < height)
                        self.assertTrue(0 <= x < x + len(text) < width)
                        rows[y][x : x + len(text)] = text
                    top = (height - 24) // 2
                    left = (width - 76) // 2
                    labels = "".join(rows[top + 15])
                    for name in solved:
                        self.assertIn(name, labels)
                    self.assertEqual(labels.count("?"), int(count < music.TOTAL_NOTES))
                    for i, offset in enumerate([10, 9, 8, 7, 6, 5, 4, 3]):
                        self.assertEqual(
                            rows[top + 4 + offset][left + 14 + 8 * i],
                            "●" if i <= count else "○",
                        )

    def test_small_console_can_resize_without_scoring_a_guess(self):
        screen = Mock()
        screen.getmaxyx.side_effect = [(12, 40), (12, 40), (24, 80), (24, 80)]
        screen.getch.side_effect = [10, ord("q"), 10]
        with (
            patch.object(music.curses, "curs_set"),
            patch.object(music, "_colors", return_value=(0, 0)),
        ):
            result = music._run_curses(screen)
        screen.addnstr.assert_called_once()
        self.assertFalse(result["completed"])
        self.assertEqual(result["solved"], 0)
