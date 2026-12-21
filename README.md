# screenshot-bot

A Claude Code skill that sets up automatic screenshots for an app in GitHub Actions:

- **Every screen on every device,** light and dark: iPhone and iPad simulators, Android phone, tablet and foldable
  emulators, and the web UI in Chromium and WebKit.
- **A gallery** on a `screenshots` branch, sorted by platform and form factor, with thumbnails that open the full picture.
- **Before and after:** every screen that changed since the last run, with a red diff, so a broken layout is easy to spot.
  On other branches the diff is uploaded as an artifact instead.
- **README pictures that keep themselves current:** framed, light and dark side by side, committed only when a picture
  really changed.

## See it in action

[Styli](https://github.com/Braydenp006/styli), a notes app for iPhone, iPad, Android and desktop, runs this suite on every
change. Its README pictures come straight from CI:

<p align="center">
  <img src="https://raw.githubusercontent.com/Braydenp006/styli/main/docs/screenshots/iphone.png" width="400" alt="Styli on iPhone, light and dark">
  <img src="https://raw.githubusercontent.com/Braydenp006/styli/main/docs/screenshots/android-phone.png" width="400" alt="Styli on Android, light and dark">
</p>

- **[The gallery](https://github.com/Braydenp006/styli/tree/screenshots):** over 200 pictures sorted by platform and form
  factor, from iPhone and iPad to Android phones, tablets and foldables, and the desktop app.
- **[What changed](https://github.com/Braydenp006/styli/tree/screenshots/changes):** before, after and a red diff for
  every screen that changed in the latest run.

## Install

### As a Claude Code plugin

In Claude Code, run:

```
/plugin install screenshot-bot --marketplace Braydenp006/screenshot-bot
```

On versions before 2.1.275, add the marketplace first, then install:

```
/plugin marketplace add Braydenp006/screenshot-bot
/plugin install screenshot-bot@screenshot-bot
```

Then ask Claude Code in a project: "set up screenshot-bot here". It reads [SKILL.md](SKILL.md), adds a screenshot mode
to the app if it needs one, and writes the workflows for the platforms the project has.

### As a plain skill

```
git clone https://github.com/Braydenp006/screenshot-bot ~/.claude/skills/screenshot-bot
```

### As a GitHub Action, without Claude

Take the pictures however you like, put them in one folder per platform, and hand that folder to the action. On the
default branch it publishes the gallery and the README pictures; on any other branch it only compares and uploads the
diff as the `screenshot-changes` artifact.

```yaml
permissions:
  contents: write
steps:
  - uses: actions/checkout@v4
  # ... your steps that take pictures into pictures/ios, pictures/android, pictures/web ...
  - uses: Braydenp006/screenshot-bot@main
    with:
      pictures: pictures
      config: tools/screenshots/config.json # optional: what goes where, and the README pictures
```

| Input | Default | What it does |
| --- | --- | --- |
| `pictures` | (required) | Folder with one folder of pictures per platform |
| `config` | none | Config file ([example](templates/config.example.json)). Without one, each folder is its own section and the README is left alone |
| `branch` | `screenshots` | Branch the gallery lives on, kept to one commit |
| `publish` | `auto` | `true`, `false`, or `auto` (publish only on the default branch) |
| `readme` | `README.md` | README whose `<!-- screenshot-bot:start -->` / `<!-- screenshot-bot:end -->` block is refreshed |
| `readme-pictures` | `docs/screenshots` | Where the framed README pictures go |
| `commit-message` | `README screenshots from {sha}` | Message for the README commit |
| `token` | `github.token` | Token that can push |

Outputs: `changed`, `added`, `removed` (picture counts) and `gallery-url`. A complete workflow is in
[templates/workflows/screenshots-with-action.yml](templates/workflows/screenshots-with-action.yml).

## What's inside

| Path | What it is |
| --- | --- |
| [SKILL.md](SKILL.md) | The steps Claude follows |
| [action.yml](action.yml) | The GitHub Action |
| [.claude-plugin/](.claude-plugin/) | Plugin and marketplace files |
| [scripts/shots.py](scripts/shots.py) | Gallery, compare and README tools (Python and Pillow) |
| [scripts/test_shots.py](scripts/test_shots.py) | Checks the tools on made-up pictures |
| [templates/workflows/](templates/workflows/) | Workflows for iOS, Android, web, and publishing (with or without the action) |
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
