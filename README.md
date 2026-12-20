# ttype

ttype is a Markdown notebook for the terminal. Keep a checklist next to your code, open a shell to run a few commands, then type `exit` to pick up where you left off. Notes save automatically on your computer and share one searchable history across terminal windows.

[Website](https://yashkhandelwal.me/ttype/) · [Latest release](https://github.com/khandelwaly940/ttype/releases/latest) · [Report an issue](https://github.com/khandelwaly940/ttype/issues)

## Installation

### macOS and Linux

Requires Python 3.8 or later with curses, plus curl. The Linux installer uses a systemd user session for daily updates.

```sh
curl -fsSL https://yashkhandelwal.me/ttype/install.sh | sh
```

The installer puts `ttype` in `~/.local/bin`. Add that directory to your shell's `PATH` if needed.

### Windows

Install Python 3.12 and run this command in PowerShell. The installer creates an isolated Python environment with `windows-curses` and adds `ttype` to your user path.

```powershell
irm https://yashkhandelwal.me/ttype/install.ps1 | iex
```

## First note

Run `ttype` to start a new note. Type a title on the first line, then press Enter and type `/` to choose a block. To try a collapsible checklist, paste this example.

```markdown
# Release notes

>> Before publishing
  - [x] Run the tests
  - [ ] Review the changelog
```

Type `[]` followed by a space to start a checklist. Press Enter to add another task or twice to finish the list. Click a checkbox to update a task. Click the triangle beside a section to fold its contents. The current line shows editable Markdown, while the rest of the note displays formatted text.

### Insert a block

Type `/` on a blank line. Use ↑ and ↓ or type a name to filter the list. Click a result or press Enter or Tab to insert it. Esc cancels.

| Block | Example commands |
| --- | --- |
| Heading | `/h1`, `/h2`, `/h3` |
| List | `/bullet`, `/number`, `/todo`, `/toggle` |
| Quote, code or divider | `/quote`, `/code`, `/divider` |

## Editing

Click **Actions** or press Esc to open the menu. Formatting and editing controls appear first. **Notes** includes history, saving and deletion. **Session** includes the shell and **Save and quit**.

| Action | Control |
| --- | --- |
| Browse notes and search titles | Ctrl+O, then / |
| Start a new note | Ctrl+N |
| Save immediately | Ctrl+S |
| Open an interactive shell on a blank line | ! |
| Find text and move between matches | Ctrl+F, then ↑ or ↓ |
| Bold, underline or highlight | Ctrl+B, Ctrl+U or Ctrl+G |
| Create or fold a section | Ctrl+T |
| Nest or outdent a list item and its children | Tab or Shift+Tab |
| Continue on a new line within a list item | Ctrl+L |
| Delete the previous word or the current line | Ctrl+W or Ctrl+K |
| Select and copy | Drag, double-click a word or triple-click a line |
| Undo or redo | Ctrl+Z or Ctrl+Y |
| Delete the current note | **Actions → Delete note**, then confirm with Y or click **Delete** |
| Delete a note from history | Ctrl+O, select the note, press D and confirm with Y |
| Save and quit | Open **Actions** and choose **Save and quit** |

Open **Shortcuts** for the key reference. Use `\!` or `\/` for a literal leading character. On Windows, Ctrl+V pastes clipboard text. Shift+Enter, Option+Delete and Command+Delete also work when the terminal sends distinct key sequences for them.

To reopen a note by number, run `ttype --note 3` with the number shown in its header.

## Storage and updates

- **Notes** live in `~/.local/share/terminaltyper/notes.sqlite3` under your home directory. If `XDG_DATA_HOME` is set, ttype uses `$XDG_DATA_HOME/terminaltyper` instead. Close the editor before copying the database for a backup.
- **Concurrent edits** refresh automatically. If two windows save conflicting edits, ttype keeps both versions as separate notes.
- **Updates** run daily through launchd, systemd or Windows Task Scheduler. The installer follows the `ttype` file on `main`. Run `ttype --update` to check immediately, then reopen the editor. Use `ttype --version` to check your installed version.
