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
         "-e", f"HOME={folder}", str(Path(__file__).with_name("ttype").resolve()))
    try:
        wait_for("[Actions] [Shortcuts]")
        send("Plan", "C-t", "First", "Enter", "Second", "Enter", "Enter", "!")
        wait_for("\n!\n")
        time.sleep(.1)
        send("echo result-$((6*8))", "Left", "Left", "BSpace", "7", "Enter")
        wait_for("result-42")
        wait_for("Enter to return")
        send("Enter")
        wait_for("[Actions]")
        send("!", "Enter")
        time.sleep(.3)
        send("echo native-$((3+2))", "Enter")
        wait_for("native-5")
        send("exit", "Enter")
        wait_for("[Actions]")
        send("-l", "\x1b[200~!echo pasted\x1b[201~")
        wait_for("!echo pasted")
        send("C-f", "First")
        wait_for("Find First")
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
            body, = db.execute("SELECT body FROM notes").fetchone()
            assert "".join(ch for ch, _ in json.loads(body)) == "- Plan\n  - First\n  - Second\n!echo pasted"
    finally:
        subprocess.run([*client, "kill-server"], capture_output=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        check_terminal(Path(directory))
