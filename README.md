# screenshot-bot

A Claude Code skill that sets up automatic screenshots for an app in GitHub Actions:

- **Every screen on every device,** light and dark: iPhone and iPad simulators, Android phone, tablet and foldable
  emulators, and the web UI in Chromium and WebKit.
- **A gallery** on a `screenshots` branch, sorted by platform and form factor, with thumbnails that open the full picture.
- **Before and after:** every screen that changed since the last run, with a red diff, so a broken layout is easy to spot.
  On other branches the diff is uploaded as an artifact instead.
- **README pictures that keep themselves current:** framed, light and dark side by side, committed only when a picture
  really changed.

## Install

Copy this folder into your skills folder, for example:

```
git clone https://github.com/braydenp006/screenshot-bot ~/.claude/skills/screenshot-bot
```

Then ask Claude Code in a project: "set up screenshot-bot here". It reads [SKILL.md](SKILL.md) and adds the workflows
the project needs.

## What's inside

| Path | What it is |
| --- | --- |
| [SKILL.md](SKILL.md) | The steps Claude follows |
| [scripts/shots.py](scripts/shots.py) | Gallery, compare and README tools (Python and Pillow) |
| [scripts/test_shots.py](scripts/test_shots.py) | Checks the tools on made-up pictures |
| [templates/workflows/](templates/workflows/) | GitHub Actions for iOS, Android, web, and publishing |
| [templates/web/web-shots.mjs](templates/web/web-shots.mjs) | Playwright script for the web pictures |
| [templates/config.example.json](templates/config.example.json) | Which pictures go where |
| [references/](references/) | Adding a screenshot mode to an app, and the traps that came up |

The tools also work by hand:

```
python3 scripts/shots.py gallery path/to/pictures --config config.json
python3 scripts/shots.py compare before/ after/ changes/
python3 scripts/shots.py readme path/to/pictures --config config.json --out docs/screenshots --readme-file README.md
```

## License

MIT
