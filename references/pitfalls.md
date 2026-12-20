# Traps that came up, and what the templates do about them

## Android

- **The emulator is x86_64.** A build with only arm64 native libraries (common when a Go, Rust or C++ core is built for
  phones only) still installs, because Android's ARM translation runs it. But under translation the app can crash as it
  opens, with a native abort in the log and no Java stack trace. Build the native code for x86_64 too, for the emulator
  build only. Phones keep the arm64 build.
- **A slow first frame photographs the launcher.** `am start -W` returning does not mean the app is drawn. The template
  waits until `dumpsys window` shows the app holding focus, retries three times, and if it never does, takes no picture.
- **One crash should not cost an hour.** If the first screen on a device never opens, the rest of that device's screens
  are skipped and the run fails at the end, after every picture that worked is uploaded.
- **Full-screen apps get a one-time tip.** An app that hides the navigation or status bar makes Android show "Viewing full
  screen" once, in a window that takes the focus and covers the app. `settings put secure immersive_mode_confirmations
  confirmed` marks it as seen.
- **The clock changes every picture.** System UI demo mode fixes the status bar at 9:41 with full battery and signal.
- **Screens sleep and photograph black.** `svc power stayon true`, and animations off so pictures are not mid-transition.
- **Rotation.** Turn off auto-rotate and set `user_rotation` yourself; a tablet's natural orientation may be landscape.
- **Foldables have two displays.** `adb exec-out screencap -p` then writes a warning into the PNG and the file is broken.
  Take each display with `screencap -d <id>` to a file on the device, pull it, and keep the largest (the one that is on).
- **Foldables.** `adb emu fold` / `adb emu unfold` on a `pixel_fold` profile. Keep it non-fatal: not every runner image
  has the profile.
- **KVM.** GitHub's Linux runners have it, but `/dev/kvm` needs a udev rule to be usable (in the template).

## iOS

- **Status bar.** `xcrun simctl status_bar <id> override --time 9:41 ...` for stable pictures.
- **Dark mode.** `xcrun simctl ui <id> appearance dark`, set before launch, reset after.
- **Rotation.** The simulator cannot be rotated from the command line; have the app take a launch argument that lays out
  as landscape, or skip landscape.
- **A picture of a crashed launch.** Check the app is still running (`simctl spawn <id> launchctl list`) before trusting
  the picture.
- **macOS runners are expensive.** Run the iOS workflow only when the iOS code or the shared UI changes (path filters).

## Web and desktop

- **Wait for the page, not for time.** Wait for a selector that only appears when the screen has its data, then for
  fonts (`document.fonts.ready`). Fixed sleeps produce half-drawn pictures on a slow runner.
- **Engines differ.** Chromium stands for Windows WebView2 and Chrome; WebKit for Safari, macOS WKWebView and Linux
  WebKitGTK. Photograph both if the app ships in both.
- **Dark mode.** Playwright's `colorScheme: "dark"` on the browser context.

## Publishing

- **Artifacts from several workflows for one commit.** The publish workflow waits until every picture workflow for that
  commit has finished, then publishes all of them together, so the gallery never mixes two commits.
- **The `screenshots` branch stays one commit.** Each publish replaces it, so the repository does not grow by a full set
  of pictures every run. The README pictures on main are the only pictures kept in history, and they are committed only
  when they really change.
- **Thumbnails.** The gallery shows small JPEG thumbnails (in `thumbs/`) linking to the full PNGs; a page of 150
  full-size pictures is too slow to open on a phone.
