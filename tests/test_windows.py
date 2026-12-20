"""Smoke-test a native Windows console, including a saved note."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import time

if sys.platform != "win32":
    raise SystemExit("Run this check on Windows")

from winpty import PtyProcess

with tempfile.TemporaryDirectory() as tmp:
    editor = Path(__file__).resolve().parents[1] / "ttype"
    session = PtyProcess.spawn([sys.executable, str(editor)],
                               env=dict(os.environ, XDG_DATA_HOME=tmp), dimensions=(24, 80))
    try:
        time.sleep(2)
        if not session.isalive():
            raise AssertionError(session.read())
        session.write("/h2\tWindows note")
        db = Path(tmp) / "terminaltyper/notes.sqlite3"
        for _ in range(60):
            time.sleep(.1)
            if db.exists():
                with closing(sqlite3.connect(db)) as connection:
                    row = connection.execute("SELECT body FROM notes").fetchone()
                if row and "".join(ch for ch, _ in json.loads(row[0])) == "## Windows note":
                    break
        else:
            raise AssertionError(session.read())
        session.write("\r!")
        time.sleep(2)
        session.write("Set-Content -Path (Join-Path $env:XDG_DATA_HOME shell.txt) -Value works\r")
        marker = Path(tmp) / "shell.txt"
        for _ in range(80):
            if marker.exists():
                break
            time.sleep(.1)
        else:
            raise AssertionError("PowerShell failed to launch")
        session.write("exit\r")
        time.sleep(1)
        session.write("\x1b")
        time.sleep(.3)
        session.write("\x1b[A")
        time.sleep(.2)
        session.write("\r")
        for _ in range(50):
            if not session.isalive():
                break
            time.sleep(.1)
        else:
            raise AssertionError("Save and quit failed")
    finally:
        session.close()
