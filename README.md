<p align="center">
  <img src="static/icon.png" width="120" alt="Private Diary icon">
</p>

<h1 align="center">Private Diary</h1>

<p align="center">
  A password-protected diary that runs only on your own computer.<br>
  No accounts, no cloud, no tracking. Just Python and JavaScript.
</p>

## Features

- **Daily entries.** Opens straight onto a new entry already dated today.
- **Dump.** A place for old diaries with no dates. Paste them in and keep them.
- **Quotes.** Save a quote from a character, book, movie or anything else, note where it came from, then write your thoughts about it.
- **Mood, tags and search.** Tag how you felt, label entries, and search or filter the list.
- **Writing tools.** Bold, italic, underline, bullet and numbered lists, plus a ✨ Prompt button that deals writing questions without repeating them.
- **Save as PDF.** One click prints a single entry cleanly.
- **Password lock.** You choose a password the first time you start it. Only a salted hash is stored, never the password itself.
- **Its own window.** Opens like a normal app, with no tabs or address bar.
- **Light and dark.** Follows your computer's setting.
- **Autosave.** Everything saves as you type.

## Requirements

- **Python 3.8 or newer** ([python.org](https://www.python.org/downloads/)). On Windows, tick **Add Python to PATH** during setup.
- **Microsoft Edge or Google Chrome** (optional). If one is installed, the diary opens in its own window. If not, it opens in your normal browser.

There is nothing to install with `pip`. The diary uses only Python's standard library.

## Quick start

### Windows

1. Download and unzip this project somewhere permanent, such as `Documents`.
2. Double-click **`make-shortcut.vbs`** once. A "My Diary" shortcut with the notebook icon appears on your desktop.
3. Double-click that shortcut to open the diary.

You can also double-click **`My Diary.vbs`** directly, or **`launch.bat`** if you want to see the console window while it runs.

### macOS and Linux

```bash
python3 diary.py
```

## First start

The first time you open the diary it asks you to **choose a password**. After that, you type it each time you open the diary. Use the buttons at the bottom of the sidebar to **Lock** the diary or **Change password** at any time.

## Where your data lives

| File | What it holds |
| --- | --- |
| `diary.json` | All your entries, as plain text |
| `lock.json` | A salted hash of your password |
| `.window-profile/` | Settings for the diary window (safe to ignore) |

All of these are created next to `diary.py` and are listed in `.gitignore`, so they are never committed by accident.

**Back up your diary** by copying `diary.json` somewhere safe.

## Privacy and security

- The server listens on `127.0.0.1` only, so nobody else on your network can reach it.
- Nothing is sent over the internet and nothing is loaded from the internet.
- The password lock keeps people out of the diary window. **It does not encrypt `diary.json`.** Anyone who can open that file on your computer can read your entries. Use full-disk encryption (BitLocker on Windows, FileVault on macOS) if you need that level of protection.

### Forgot your password?

Delete `lock.json`. The next time you open the diary it asks you to choose a new password, and your entries are untouched. This works because the lock protects the window, not the file, as described above.

## Project layout

```
private-diary/
├── diary.py            Local server and launcher
├── static/
│   ├── index.html      The whole diary interface (HTML, CSS, JavaScript)
│   ├── icon.png        Window and taskbar icon
│   └── icon.ico        Desktop shortcut icon
├── My Diary.vbs        Windows: start with no console window
├── make-shortcut.vbs   Windows: create the desktop shortcut
├── launch.bat          Windows: start with a console window
├── LICENSE
└── README.md
```

## Customizing

- **Colors:** edit the `--page`, `--accent` and related variables at the top of `static/index.html`. There is a light set and a dark set.
- **Writing prompts:** edit the `PROMPTS` list in `static/index.html`.
- **Moods:** edit the `MOODS` list in `static/index.html`.
- **Port:** change `PORT` at the top of `diary.py` if `8765` is already in use.

## Troubleshooting

- **Nothing happens when I double-click.** Python is probably not installed, or was installed without "Add Python to PATH". Reinstall it and tick that box.
- **"Not saved" appears in the top bar.** The diary program has stopped. Reopen the diary and re-type anything from the last few seconds.
- **The icon looks wrong after making the shortcut.** Windows caches icons. Wait a minute or restart the diary.
- **I moved the folder and the shortcut stopped working.** Double-click `make-shortcut.vbs` again.

## License

[MIT](LICENSE)
