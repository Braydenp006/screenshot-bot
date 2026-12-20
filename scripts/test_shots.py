#!/usr/bin/env python3
"""Checks shots.py on made-up pictures: python3 scripts/test_shots.py (needs Pillow)."""
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw

here = Path(__file__).resolve().parent
config = here.parent / "templates" / "config.example.json"


def pic(path: Path, size, colour, box=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", size, colour)
    if box:
        ImageDraw.Draw(im).rectangle(box, fill=(200, 30, 30))
    im.save(path)


def run(*args):
    return subprocess.run([sys.executable, str(here / "shots.py"), *args], check=True, capture_output=True, text=True).stdout


with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    old, new = t / "old", t / "new"
    for root in (old, new):
        for theme, c in (("light", (245, 240, 230)), ("dark", (30, 30, 34))):
            pic(root / f"ios/iphone-{theme}-home.png", (390, 844), c)
            pic(root / f"ios/ipad-{theme}-home.png", (820, 1180), c)
            pic(root / f"android/phone-{theme}-home.png", (360, 800), c)
            pic(root / f"web/chromium-desktop-{theme}-home.png", (1280, 800), c)
        pic(root / "web/mystery.png", (100, 100), (0, 0, 0))
        (root / "android/fold-inner-light-home.png").write_bytes(b"[Warning] Multiple displays were found")  # a failed capture
    pic(new / "android/phone-light-home.png", (360, 800), (245, 240, 230), box=(40, 100, 200, 300))  # a real change
    Image.open(new / "ios/iphone-light-home.png").save(new / "ios/iphone-light-home.png", compress_level=1)  # same pixels
    pic(new / "android/phone-light-settings.png", (360, 800), (245, 240, 230))  # new screen
    (old / "ios/ipad-dark-home.png").rename(old / "ios/ipad-dark-gone.png")

    run("compare", str(old), str(new), str(t / "changes"), "--json", str(t / "c.json"))
    c = json.loads((t / "c.json").read_text())
    assert c["changed"] == ["android/phone-light-home.png"], c
    assert "android/phone-light-settings.png" in c["added"] and "ios/ipad-dark-home.png" in c["added"], c
    assert c["removed"] == ["ios/ipad-dark-gone.png"], c
    assert not any("fold-inner" in r for r in c["changed"] + c["added"]), c
    assert (t / "changes/diff/android/phone-light-home.png").is_file()

    run("gallery", str(new), "--config", str(config))
    g = (new / "README.md").read_text()
    for want in ("## iPhone and iPad", "### iPad", "Light</th><th>Dark", "thumbs/ios/iphone-light-home.jpg", "### Other"):
        assert want in g, want  # "Other": a picture no pattern matched still shows
    assert (new / "android/README.md").is_file()

    readme = t / "README.md"
    readme.write_text("# App\n\n<!-- screenshot-bot:start -->\n<!-- screenshot-bot:end -->\n\nMore text.\n")
    out = run("readme", str(new), "--config", str(config), "--out", str(t / "docs/screenshots"), "--readme-file", str(readme))
    assert "5 file(s)" in out, out
    text = readme.read_text()
    assert "docs/screenshots/iphone.png" in text and text.endswith("More text.\n"), text
    again = run("readme", str(new), "--config", str(config), "--out", str(t / "docs/screenshots"), "--readme-file", str(readme))
    assert "0 file(s)" in again, again  # nothing changed, nothing written
print("all good")
