// Pictures of every page, for screenshot-bot: Chromium (Windows, Chrome) and WebKit (Safari, macOS, Linux), at a desktop
// window's size and a phone's, light and dark. Names: <engine>-<size>-<theme>-<page>.png.
//
//   npx playwright install chromium webkit && node tools/screenshots/web-shots.mjs out/shots
//
// TODO: start the app with sample data (or point BASE at a running one), and list its pages with a selector that only
// appears once each page has its data.
import { spawn } from "node:child_process";
import { mkdirSync } from "node:fs";
import path from "node:path";
import { chromium, webkit } from "playwright";

const out = path.resolve(process.argv[2] || "out/shots");
const BASE = process.env.BASE || "http://127.0.0.1:3000/";
const START = process.env.START || "npm run start"; // TODO: the command that serves the app with sample data

const pages = { // TODO: name -> [path, a selector that shows the page is ready]
  home: ["", "main"],
  settings: ["settings", "main"],
};
const sizes = { desktop: { width: 1280, height: 800 }, phone: { width: 390, height: 844 } };
const engines = { chromium, webkit };

mkdirSync(out, { recursive: true });
const server = process.env.BASE ? null : spawn(START, { shell: true, stdio: "inherit" });
let code = 0;
try {
  for (let i = 0; i < 120; i++) { // up to a minute for the server to answer
    try { if ((await fetch(BASE)).ok) break; } catch {}
    await new Promise((r) => setTimeout(r, 500));
  }
  for (const [engine, type] of Object.entries(engines)) {
    const browser = await type.launch();
    for (const [size, viewport] of Object.entries(sizes)) {
      for (const theme of ["light", "dark"]) {
        const ctx = await browser.newContext({ viewport, colorScheme: theme, deviceScaleFactor: 2, reducedMotion: "reduce" });
        const page = await ctx.newPage();
        for (const [name, [route, ready]] of Object.entries(pages)) {
          const file = path.join(out, `${engine}-${size}-${theme}-${name}.png`);
          try {
            await page.goto(new URL(route, BASE).href);
            await page.waitForSelector(ready, { timeout: 15000 });
            await page.evaluate(() => document.fonts.ready);
            await page.waitForTimeout(300); // one last paint
            await page.screenshot({ path: file });
          } catch (e) {
            console.error(`::error::${file}: ${e.message.split("\n")[0]}`); // no picture rather than a half-drawn one
            code = 1;
          }
        }
        await ctx.close();
      }
    }
    await browser.close();
  }
} finally {
  server?.kill();
}
process.exit(code);
