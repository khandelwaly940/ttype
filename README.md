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

Type `!` on a blank line or choose **Actions → Shell**. ttype saves your note and opens your interactive shell immediately. Keep typing to run a command such as `!git status`. You can change directories, run programs and reuse shell history. Type `exit` to return to your note. Each visit starts a new shell in the directory where you launched ttype.

Use `\!` or `\/` for a literal leading character. Inside fenced code blocks these characters are always text. Bracketed paste keeps commands in your notes. Terminals without bracketed paste send pasted content as keystrokes.

## Editing

Click **[Shortcuts]** for the key reference. To exit, click **[Actions]** and choose **Save and quit**.

Click **[Actions]** in the footer or press **Esc** to open the command menu. Click a command, or choose it with the arrow keys and Enter. Esc closes the menu. With text selected, Esc first clears the selection. The menu also works when tmux or your terminal reserves a shortcut such as Ctrl+B.

| Keys | Action |
| --- | --- |
| Ctrl+F | Find text. Enter or ↓ advances, ↑ goes back, and Esc closes search. |
| / in history | Search note titles |
| Double-click / triple-click | Select and copy a word / line |
| Tab / Shift+Tab | Nest or outdent list items |
| Shift+Enter | Continue on an indented line where supported |
| Shift+arrows | Extend the selection |
| Ctrl+G | Highlight the selection or toggle highlighting as you type |
| Ctrl+T | Create a toggle section or fold and expand an existing parent |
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

On a blank line, type `/` and start typing a block name. Click a result or use the arrows and Enter. Esc cancels. For example, `/hea` filters the heading choices.

Type Markdown directly or paste it. The current line shows its source. Other lines render headings, **bold**, *italics*, inline code and `==highlights==`. Use `>` for a quote, `---` for a divider and three backticks for a code fence.

- Start an item with `- `, `1. ` or `[] `. Enter continues it. Click a checkbox to mark it complete.
- Tab and Shift+Tab move items with their children. Press Enter on an empty item to move out one level. Backspace at the start of the text outdents or removes the marker.
- Type `>> ` and a title, then press Enter to write inside the toggle. You can also press Ctrl+T on a title. Indented paragraphs, nested sections and tasks belong to the section.
- Click the triangle to fold or reopen a section. ttype remembers folds when you reopen a note. Shift+Enter adds a continuation line in terminals that send the modifier.

## Mac terminal settings

Click in the text to place the cursor. Clicking past a line places it at the end. Drag in either direction and release to copy plain text using macOS `pbcopy`. Type or press Delete to replace or remove the selection. In Apple Terminal, enable **View → Allow Mouse Reporting** if the terminal handles the drag itself. [Apple Terminal shortcuts](https://support.apple.com/guide/terminal/trmlshtcts/mac)

For Option+Delete in Apple Terminal, enable **Terminal → Settings → Profiles → Keyboard → Use Option as Meta key**. The editor accepts both Escape followed by Delete and the enhanced Option+Delete key sequence. [Apple Terminal keyboard settings](https://support.apple.com/guide/terminal/trmlkbrd/mac)

Command+Delete works in terminals that forward the Command modifier using the kitty keyboard protocol. If your terminal intercepts it, use Ctrl+K or bind Command+Delete to send hex code `0x0b` in your terminal profile. In iTerm2 this is under **Settings → Profiles → Keys → Key Mappings → + → Send Hex Codes**.

On Linux, drag-to-copy uses `wl-copy` on Wayland or `xclip` on X11.
