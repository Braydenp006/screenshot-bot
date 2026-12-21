---
name: screenshot-bot
description: Set up automatic screenshots of an app in GitHub Actions (iPhone/iPad simulators, Android emulators, web/desktop with Playwright), published to a `screenshots` branch with a gallery README sorted by platform and form factor, a before-and-after diff of every screen that changed, and framed light-and-dark pictures in the main README that update themselves. Use when someone asks to add screenshot CI, keep README screenshots current, catch UI changes visually, or set up "the screenshot suite" or "screenshot-bot" in a project.
---

# screenshot-bot

Gives any app the same screenshot suite: CI photographs every screen on every device in light and dark, publishes them to
a `screenshots` branch as a browsable gallery, shows what changed since the last run as red diffs, and keeps a handful of
framed pictures in the main README up to date, committing only when a picture really changed.

Everything here was built and run for a real app first (a notes app with an iPhone, iPad, Android and desktop build), so
the workflows carry fixes for the traps that actually came up. Read [references/pitfalls.md](references/pitfalls.md)
before changing them.

## What you set up

| Piece | File in the project | From |
| --- | --- | --- |
| The tools (gallery, compare, frames, README block) | `tools/screenshots/shots.py` | `scripts/shots.py` |
| What goes where | `tools/screenshots/config.json` | `templates/config.example.json` |
| Pictures of the web or desktop UI | `.github/workflows/screenshots-web.yml` and `tools/screenshots/web-shots.mjs` | `templates/workflows/`, `templates/web/` |
| Pictures on iPhone and iPad | `.github/workflows/screenshots-ios.yml` | `templates/workflows/` |
| Pictures on Android phone, tablet, foldable | `.github/workflows/screenshots-android.yml` | `templates/workflows/` |
| Publishing, diffs and the README | `.github/workflows/screenshots-publish.yml` | `templates/workflows/` |

Only copy the platforms the project has. For a simpler setup, the publishing workflow can be replaced by this repo's
GitHub Action (`uses: Braydenp006/screenshot-bot@main`, see `templates/workflows/screenshots-with-action.yml`), which does
the same gallery, diff and README work in one step. Each picture workflow uploads one artifact named `screenshots-<folder>`; the
publish workflow puts it in `<folder>/` on the `screenshots` branch. Keep that naming and nothing else needs wiring.

## Steps

1. **Look first.** Find how the app builds in CI already (reuse those steps and their pinned action versions), which
   platforms it ships on, and whether it already has a way to open a given screen with sample data. Ask the user which
   screens matter if it isn't obvious.
2. **Give the app a screenshot mode.** The workflows open the app straight on a screen with made-up sample data and
   nothing to dismiss: a launch argument on iOS (`-shots YES -shotsScreen settings`), intent extras on Android
   (`--ez shots true --es shotsScreen settings`), a URL or query on the web. It must only work in debug builds and must
   never touch real user data. See [references/app-hooks.md](references/app-hooks.md) for small examples.
3. **Copy the workflows you need** and fill in every `TODO`: the build command, the app's id, the list of screens.
   Keep themes in the file name as `-light` / `-dark` (for example `phone-dark-settings.png`): that is how the gallery
   pairs them.
4. **Write `tools/screenshots/config.json`** from the example: one entry per folder, one form factor per pattern, and the
   README pictures (2 shots each, light then dark, with a `frame` of `phone`, `tablet`, `watch`, `desktop` or `none`).
   Check it with the pictures from a first run: `python3 tools/screenshots/shots.py gallery <folder> --config ...` and
   look for anything under "Other".
5. **Add the README block** where the pictures should go:
   ```
   <!-- screenshot-bot:start -->
   <!-- screenshot-bot:end -->
   ```
   The publish workflow fills it. Link the gallery too: `https://github.com/OWNER/REPO/tree/screenshots`.
6. **Run it on a branch first.** Start each picture workflow by hand (they have `workflow_dispatch`). On a branch the
   publish workflow only compares and uploads a `screenshot-changes` artifact, so nothing is pushed. Look at the pictures
   before merging.
7. **After merging,** the first run on main creates the `screenshots` branch and the README pictures.

## Rules

- Sample data only. Never point a screenshot run at real notes, accounts or customer data, and never upload real data.
- Pin third-party actions to a commit SHA, as the templates do.
- The publish workflow runs its tools from the default branch, never from the branch that took the pictures, because
  it can push. Pictures from other branches are only read as images.
- Commits the workflow makes come from `github-actions[bot]` with the project's own message style. Pushes made with
  `GITHUB_TOKEN` do not start other workflows, so the README commit never loops.
- If main is protected, the README commit needs a token or app allowed to push, or a pull request instead. Ask the user.
- Never let a failed launch produce a picture: a screen that did not open gets no picture and fails the run, so the
  gallery never shows a home screen or a crash dialog in place of the app.

## The tools

`scripts/shots.py` needs Python 3.9+ and Pillow, nothing else.

```
shots.py gallery SITE --config CONFIG [--source TEXT]     README.md of every picture, by platform and form factor
shots.py compare OLD NEW OUT [--config CONFIG] [--json F] before/after/red diff of each changed picture, OUT/README.md
shots.py readme SITE --config CONFIG --out docs/screenshots [--readme-file README.md]
                                                          framed light-and-dark pictures, written only when changed
```

A picture counts as changed when more than `threshold` of its pixels (default 0.1%) differ by more than `tolerance`
(default 32 of 255). Freeze the status bar clock (the templates do) so time alone never counts as a change.
