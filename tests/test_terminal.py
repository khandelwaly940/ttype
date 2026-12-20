"""Exercise shell handoff and note editing in a disposable tmux session."""
import json
import sqlite3
import subprocess
import tempfile
import time
from pathlib import Path


def check_terminal(folder):
    client = ["tmux", "-S", str(folder / "test.sock")]

    def tmux(*args):
        return subprocess.check_output([*client, *args], text=True)

    def send(*keys):
        tmux("send-keys", *keys)

    def click(x, y):
        send("-l", f"\x1b[<0;{x};{y}M\x1b[<0;{x};{y}m")

    def wait_for(expected):
        for _ in range(100):
            screen = tmux("capture-pane", "-p")
            if expected in screen:
                return screen
            time.sleep(.05)
        raise AssertionError((expected, screen))

    tmux("-f", "/dev/null", "new-session", "-d", "-x", "65", "-y", "24",
         "-e", f"XDG_DATA_HOME={folder}", "-e", "SHELL=/bin/sh",
         "-e", f"HOME={folder}", str(Path(__file__).resolve().parents[1] / "ttype"))
    try:
        wait_for("[Actions] [Shortcuts]")
        click(3, 24)
        screen = wait_for("Save and quit")
        assert all(group in screen for group in ("Formatting", "Editing", "Notes", "Session"))
        click(5, 3)
        wait_for("Formatting")
        click(14, 24)
        wait_for("Ctrl+L")
        send("PageDown")
        wait_for("Search titles")
        click(3, 24)
        wait_for("Save and quit")
        send("C-n", "/todo", "Tab", "Test", "C-l", "Details")
        assert "Test" in wait_for("Details")
        click(3, 24)
        screen = wait_for("Delete note")
        row = next(i for i, line in enumerate(screen.splitlines(), 1) if "Delete note" in line)
        click(4, row)
        prompt = wait_for("[N Cancel]").splitlines()[-1]
        click(prompt.index("Cancel")+1, 24)
        wait_for("Details")
        click(3, 24)
        wait_for("Delete note")
        click(4, row)
        wait_for("[Y Delete]")
        click(prompt.index("Y Delete")+1, 24)
        wait_for("Deleted #")
        send("/h2")
        screen = wait_for("Heading 2")
        row = next(i for i, line in enumerate(screen.splitlines(), 1) if "Heading 2" in line)
        click(4, row)
        send("Example")
        wait_for("## Example")
        send("C-k")
        send("/head", "Enter", "Plan", "Enter", ">> Work", "Enter", "First", "Enter", "Second", "Enter", "Enter")
        wait_for("▾ Work")
        click(1, 3)
        assert "First" not in wait_for("▸ Work")
        click(1, 3)
        wait_for("First")
        send("Enter", "Enter", "Home", "!")
        wait_for("exit to return")
        send("cd /tmp", "Enter", "export TTYPE_TEST=42", "Enter")
        send('echo "native-$TTYPE_TEST-$PWD"', "Enter")
        wait_for("native-42-/tmp")
        send("echo second-$((3+2))", "Enter")
        wait_for("second-5")
        send("exit", "Enter")
        wait_for("[Actions]")
        send("-l", "\x1b[200~!echo pasted\x1b[201~")
        wait_for("!echo pasted")
        click(3, 24)
        screen = wait_for("Save and quit")
        row = next(i for i, line in enumerate(screen.splitlines(), 1) if "Shell" in line)
        click(4, row)
        wait_for("exit to return")
        send("echo menu-$((7+2))", "Enter")
        wait_for("menu-9")
        send("exit", "Enter")
        wait_for("[Actions]")
        send("C-f", "First")
        wait_for("Find 1/1  First")
        send("Escape")
        time.sleep(.15)
        send("C-o", "/", "Plan")
        wait_for("History  Plan")
        send("Enter")
        wait_for("Second")
        click(14, 24)
        wait_for("Ctrl+G")
        click(4, 23)
        click(3, 24)
        screen = wait_for("Save and quit")
        row = next(i for i, line in enumerate(screen.splitlines(), 1) if "Save and quit" in line)
        click(4, row)
        for _ in range(60):
            if subprocess.run([*client, "has-session"], capture_output=True).returncode:
                break
            time.sleep(.05)
        else:
            raise AssertionError("editor did not exit")
        with sqlite3.connect(folder / "terminaltyper/notes.sqlite3") as db:
            body, = db.execute("SELECT body FROM notes WHERE revision>0").fetchone()
            assert "".join(ch for ch, _ in json.loads(body)) == "# Plan\n>> Work\n  First\n  Second\n!echo pasted\n"
    finally:
        subprocess.run([*client, "kill-server"], capture_output=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        check_terminal(Path(directory))
