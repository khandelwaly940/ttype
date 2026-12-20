"""Editing regressions exercised against a temporary notebook."""
import curses
import os
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

app = runpy.run_path(str(Path(__file__).resolve().parents[1] / "ttype"))
Editor, Notebook, Paste = app["Editor"], app["Notebook"], app["Paste"]


class Writing(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, XDG_DATA_HOME=folder.name)
        env.start()
        self.addCleanup(env.stop)
        win = Mock()
        win.getmaxyx.return_value = (18, 60)
        self.book = Notebook()
        self.addCleanup(self.book.db.close)
        self.e = Editor(win, self.book)

    def send(self, *keys):
        for key in keys:
            self.e.key(key)
            self.e.paint()
            self.assertGreaterEqual(self.e.positions(58)[self.e.pos][0], 0)
        return self.e.document().text

    def test_meeting(self):
        self.send(*"/hea\rMeeting\r>> Work\rIntro\r[] Prepare\rReview")
        self.assertEqual(self.e.document().text, "# Meeting\n>> Work\n  Intro\n  - [ ] Prepare\n  - [ ] Review")
        self.send("\r", "\r", "\r", *"Wrap up")
        self.assertTrue(self.e.document().text.endswith("Review\nWrap up"))
        self.send("\x06", *"review")
        self.assertEqual(len(self.e.matches), 1)
        self.send("\x1b", "\x13")
        self.assertEqual(self.book.history()[0][2], "Meeting")

    def test_click_whole_checkbox(self):
        self.send(Paste("- [ ] Task\nNext"))
        for offset, mark in ((-1, "x"), (0, " "), (1, "x")):
            row, col = self.e.positions(58)[3 + offset]
            click = app["Mouse"]("press", col, row + 1)
            self.assertEqual(self.send(click), f"- [{mark}] Task\nNext")
            self.send(curses.KEY_DOWN)

    def test_numbers(self):
        self.send(*"1. One\rTwo\rThree", curses.KEY_UP, "\x0b")
        self.assertEqual(self.e.document().text, "1. One\n2. Three")
        self.assertEqual(self.send("\x1a"), "1. One\n2. Two\n3. Three")
        self.send(curses.KEY_END, "\r", *"Middle")
        self.assertEqual(self.e.document().text, "1. One\n2. Two\n3. Middle\n4. Three")

    def test_move_numbered_item(self):
        self.send(Paste("1. A\n2. B\n3. C"))
        self.e.pos = 9
        self.assertEqual(self.send("\t"), "1. A\n  1. B\n2. C")
        self.assertEqual(self.send(curses.KEY_BTAB), "1. A\n2. B\n3. C")

    def test_indent_subtree(self):
        self.send(Paste("- A\n- B\n  - C\n- D"))
        self.e.pos = 7
        self.assertEqual(self.send("\t"), "- A\n  - B\n    - C\n- D")
        self.assertEqual(self.send(curses.KEY_BTAB), "- A\n- B\n  - C\n- D")
        self.assertEqual(self.send("\r"), "- A\n- B\n  - \n  - C\n- D")

    def test_literal_code(self):
        self.send(Paste("```\n- item"), "\r", "!", "\r", "/", "\r", *"```")
        self.assertEqual(self.e.document().text, "```\n- item\n!\n/\n```")
        self.assertFalse(self.e.document().groups)

    def test_nested_fold_memory(self):
        self.send(Paste(">> A\n  >> B\n    body\n  tail\nEnd"))
        self.e.pos = 18
        self.e.toggle_list(7)
        self.e.toggle_list(0)
        self.e.save()
        self.e = Editor(self.e.win, self.book, self.e.note)
        self.assertEqual(len(self.e.folds), 2)
        self.e.toggle_list(0)
        self.assertEqual(len(self.e.folds), 1)
        self.e.toggle_list(7)
        self.assertEqual(self.e.pos, 18)
        self.assertEqual(self.send("!"), ">> A\n  >> B\n    bo!dy\n  tail\nEnd")

    def test_wrapping_selection_and_columns(self):
        self.send(Paste("abcde\nx\n12345"))
        self.send(curses.KEY_UP, curses.KEY_UP)
        self.assertEqual(self.e.pos, 5)
        self.send(("shift", curses.KEY_LEFT), ("shift", curses.KEY_LEFT))
        self.assertEqual(self.e.selection(), (3, 5))
        self.assertEqual(self.send("Z"), "abcZ\nx\n12345")
        self.e.reset()
        self.send(Paste("hello world"))
        self.assertEqual(self.e.positions(8)[6], (1, 0))

    def test_action_navigation(self):
        rows = app["ACTIONS"]
        self.send("\x1b")
        for i, row in enumerate(rows):
            if len(row) == 1:
                continue
            self.assertEqual(self.e.menu, i)
            self.send(curses.KEY_DOWN)
        self.assertEqual(self.e.menu, 1)
        self.send(curses.KEY_UP)
        self.assertEqual(rows[self.e.menu], ("Save and quit", "", None))
        self.send("\x1b", "\x11")
        self.assertIsNone(self.e.menu)
        self.assertEqual(len(app["CONTROL_KEYS"]), 13)
        self.assertTrue(all(row in app["SHORTCUTS"] for row in app["BINDINGS"]))

    def test_controls(self):
        for letter, style in (("B", "BOLD"), ("U", "UNDERLINE"), ("G", "HIGHLIGHT")):
            key = chr(ord(letter) - 64)
            self.send("\x1b", key, "a", key)
            self.assertIsNone(self.e.menu)
            self.assertEqual(self.e.cells[-1], ("a", app[style]))
            self.assertEqual(self.e.style, 0)
        self.assertEqual(self.send(" ", *"word", "\x17"), "aaa ")
        self.assertEqual(self.send("\x0b"), "")
        self.assertEqual(self.send("\x1a"), "aaa ")
        self.assertEqual(self.send("\x19"), "")
        self.assertEqual(self.send(*"Title", "\x14"), ">> Title\n  ")
        self.assertEqual(self.send(*"- One", "\x0c", "A"), ">> Title\n  - One\n    A")
        self.send("\x13")
        self.assertFalse(self.e.dirty)
        self.assertEqual(self.send("\x0e"), "")
        self.send("\x0f", "/", *"tit", "\r")
        self.assertEqual(self.e.document().text, ">> Title\n  - One\n    A")
        self.send("\x06", *"one")
        self.assertEqual(len(self.e.matches), 1)

    def test_delete_note_from_actions(self):
        def ask():
            self.send("\x1b")
            for _ in app["ACTIONS"]:
                if self.e.menu_rows()[self.e.menu][0] == "Delete note…":
                    break
                self.send(curses.KEY_DOWN)
            else:
                self.fail("Delete note is missing")
            self.send("\r")

        ask()
        self.assertIsNone(self.e.pending_delete)
        self.send(*"Keep")
        ask()
        self.send("\r", "\x1b")
        self.assertEqual(len(self.book.history()), 1)
        ask()
        other = Notebook()
        self.addCleanup(other.db.close)
        other.save(self.e.note, self.e.revision, [("X", 0)])
        self.send("y")
        self.assertEqual(self.book.history()[0][2], "X")
        self.e.refresh()
        ask()
        self.send("Y")
        self.assertIsNone(self.e.note)
        self.assertFalse(self.book.history())

    def test_slash_commands(self):
        commands = {"h1": "# ", "h2": "## ", "h3": "### ", "bullet": "- ",
                    "num": "1. ", "todo": "- [ ] ", "toggle": ">> ",
                    "quote": "> ", "code": "```\n\n```", "divider": "---\n"}
        for command, result in commands.items():
            with self.subTest(command=command):
                self.e.reset()
                self.assertEqual(self.send("/", *command, "\r"), result)
                if command == "code":
                    self.assertEqual(self.send("x"), "```\nx\n```")
        self.e.reset()
        self.assertEqual(self.send(*"  /H2", "\t"), "  ## ")
        self.e.reset()
        self.assertEqual(self.send(*"/he", "\x1b"), "")
        self.assertEqual(self.send("/", "\x7f"), "")
        self.assertEqual(self.send(*"/usr/local"), "/usr/local")
        self.assertEqual(self.send("\r", "\\", "/", *"todo"), "/usr/local\n/todo")

    def test_concurrent_edits(self):
        self.send(*"Title", "\x13")
        other = Notebook()
        self.addCleanup(other.db.close)
        remote = Editor(self.e.win, other, self.e.note)
        remote.key("2")
        self.send("1", "\x13")
        remote.save()
        self.assertNotEqual(self.e.note, remote.note)
        self.assertEqual(len(other.history()), 2)


if __name__ == "__main__":
    unittest.main()
