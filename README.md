# ttype

A terminal notebook for macOS and Linux. Each launch opens a fresh note. Text and formatting autosave as you type, and open terminals share the same local history.

## Install

[Download ttype](https://yashkhandelwal.me/ttype/) or run the installer with Python 3.8+, curses and curl available.

```sh
curl -fsSL https://yashkhandelwal.me/ttype/install.sh | sh
```

Run `ttype` to start. The installer creates `~/.local/bin/ttype`. If your shell cannot find it, add `export PATH="$HOME/.local/bin:$PATH"` to your shell profile. For a source checkout, run `./ttype`.

## Daily updates

The installer registers a per-user macOS LaunchAgent or Linux systemd user timer. Install from a logged-in user session. The scheduler checks GitHub once a day, including while the editor is closed. Each push that changes the `ttype` executable on `main` becomes available to installed users. The updater checks the downloaded bytes against GitHub’s blob ID and atomically replaces the installed executable. Open a new session to use the update. Run `ttype --update` to check immediately.

To remove the installation on macOS, run `launchctl bootout "gui/$(id -u)/me.yashkhandelwal.ttype.update"` and remove `~/Library/LaunchAgents/me.yashkhandelwal.ttype.update.plist`. On Linux, disable the timer with `systemctl --user disable --now ttype-update.timer`, delete `ttype-update.{timer,service}` from your systemd user configuration, and run `systemctl --user daemon-reload`. On either platform, remove the installed symlink `~/.local/bin/ttype` and program directory `~/.local/share/ttype`. Notes live in a separate directory described below.

## Shell

On an empty line, type `!git status` and press Enter to run a command in the directory where you launched ttype. Press Enter after it finishes to return. For an interactive session, type `!` and press Enter, then type `exit` to return to your note. Each session starts a new shell. The editor saves before switching. Commands and output stay out of your note.

Esc cancels the prompt. Type `\!` to start a line with a literal exclamation mark. Bracketed pastes stay in the note. A terminal without bracketed paste can send pasted text as keystrokes.

## Editing

Click **[Shortcuts]** for the key reference. To exit, click **[Actions]** and choose **Save and quit**.

Click **[Actions]** in the footer or press **Esc** to open the command menu. Click a command, or choose it with the arrow keys and Enter. Esc closes the menu. With text selected, Esc first clears the selection. The menu also works when tmux or your terminal reserves a shortcut such as Ctrl+B.

| Keys | Action |
| --- | --- |
| Ctrl+F | Find text. Enter advances to the next match and Esc closes search. |
| / in history | Search note titles |
| Double-click / triple-click | Select and copy a word / line |
| Tab / Shift+Tab | Nest or outdent list items |
| Shift+Enter | Continue on an indented line where supported |
| Ctrl+G | Highlight the selection or toggle highlighting as you type |
| Ctrl+T | Turn a line into a list with a child, or fold and expand an existing parent |
| Ctrl+B / Ctrl+U | Toggle bold / underline on selected text or for new typing |
| Mouse wheel / two-finger scroll | Scroll the note or history. The insertion point stays in place while reading a note. |
| Page Up / Page Down (Mac Fn+↑ / Fn+↓) | Scroll by one screen |
| Click / arrow keys | Place or move the cursor in the note |
| Drag and release | Select text and copy it to the clipboard. Hold the drag above or below the text area to scroll |
| Option+Delete / Ctrl+W | Delete the previous word. At the start of a line, join it to the previous line |
| Command+Delete / Ctrl+K | Delete the whole logical line, including wrapped portions |
| Home / End | Move to the beginning / end of the displayed line |
| Backspace / Delete | Remove the previous / next character |
| Ctrl+Z / Ctrl+Y | Undo / redo edits to the current note |
| Ctrl+S | Save immediately |
| Ctrl+O | Open shared history, most recently edited first |
| ↑ / ↓, Enter, Esc | Choose a saved note, open it, or return to editing |
| D or Delete in history | Permanently delete the selected note. Press Y to confirm or Esc to cancel. |
| Ctrl+N | Save and start a fresh note |

History is local to your account. Click a history row or press Enter to open it. History and open notes refresh automatically when another terminal saves. Updates wait for active drags and pending edits. If edits overlap before either editor has refreshed, the later save creates a separate copy so both versions survive. Reopen a specific note from the shell with `ttype --note NUMBER`.

Notes live in `~/.local/share/terminaltyper/notes.sqlite3`, or under `$XDG_DATA_HOME/terminaltyper` when configured.

## Markdown and lists

Type or paste Markdown directly. Headings, **bold**, *italics*, inline code, fenced code blocks and `==highlights==` are styled as you type. The markers stay visible so you can edit and copy the source.

Type a title, press **Ctrl+T**, then type your first child item. Press Enter to continue at the same indentation, or Enter on an empty item to finish. Enter at the end of a parent title adds a child directly below it. Click the triangle to collapse the list. Reopen it to resume typing at the end of its last child. Tab indents list items by two spaces and inserts four spaces in plain text. Fold state is local to the view. Click a checkbox in a task such as `- [ ] Send draft` to mark it complete or reopen it.

## Mac terminal settings

Click in the text to place the cursor. Clicking past a line places it at the end. Drag in either direction and release to copy plain text using macOS `pbcopy`. Type or press Delete to replace or remove the selection. In Apple Terminal, enable **View → Allow Mouse Reporting** if the terminal handles the drag itself. [Apple Terminal shortcuts](https://support.apple.com/guide/terminal/trmlshtcts/mac)

For Option+Delete in Apple Terminal, enable **Terminal → Settings → Profiles → Keyboard → Use Option as Meta key**. The editor accepts both Escape followed by Delete and the enhanced Option+Delete key sequence. [Apple Terminal keyboard settings](https://support.apple.com/guide/terminal/trmlkbrd/mac)

Command+Delete works in terminals that forward the Command modifier using the kitty keyboard protocol. If your terminal intercepts it, use Ctrl+K or bind Command+Delete to send hex code `0x0b` in your terminal profile. In iTerm2 this is under **Settings → Profiles → Keys → Key Mappings → + → Send Hex Codes**.

On Linux, drag-to-copy uses `wl-copy` on Wayland or `xclip` on X11.
