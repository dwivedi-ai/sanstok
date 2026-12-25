/** Opens pages of the running development server in Chrome, at the sizes of the design. See README.md, "Looking at a page". */
import { chromium } from "playwright-core";

export const SITE = process.env.SITE ?? "http://localhost:5173";
const SIZES = { desktop: { width: 1440, height: 960 }, phone: { width: 412, height: 892 } };

let shared;
/** Closes Chrome; the last thing a script does. */
export const quit = async () => (await shared)?.close();

/** `open({path: "/learn", phone: true, dark: true, lang: "en", latin: true})` gives `{page, errors, done}`.
    Language, colours and IAST are put into the answers of /settings here only, so several people can look at once without changing each other's settings. */
export async function open({ path = "/", phone = false, dark = false, lang = "en", latin = false, zoom = 100, width, height, settings = {} } = {}) {
  const browser = await (shared ??= chromium.launch({ executablePath: process.env.CHROME ?? "/usr/bin/google-chrome", headless: true }));
  const size = phone ? SIZES.phone : SIZES.desktop;
  const context = await browser.newContext({ viewport: { width: width ?? size.width, height: height ?? size.height }, hasTouch: phone, isMobile: phone, permissions: ["clipboard-read", "clipboard-write"] });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(`page: ${e.message}`));
  page.on("console", m => m.type() === "error" && errors.push(`console: ${m.text()}`));
  page.on("response", r => r.status() >= 400 && errors.push(`${r.status()} ${r.request().method()} ${r.url().replace(SITE, "")}`));
  let mine = { language: lang, latin, theme: dark ? "dark" : "light", text_size: zoom, started: true, ...settings };
  await page.route("**/api/v1/settings", async route => {
    if (route.request().method() === "PATCH") mine = { ...mine, ...route.request().postDataJSON() };
    const answer = await route.fetch({ method: "GET", postData: undefined }).catch(() => null);
    if (!answer?.ok()) return answer ? route.fulfill({ response: answer }) : route.abort();
    // The page may have been closed meanwhile.
    const body = await answer.json().catch(() => null);
    if (!body) return route.abort().catch(() => {});
    await route.fulfill({ response: answer, json: { ...body, settings: { ...body.settings, ...mine } } });
  });
  await page.goto(SITE + path);
  await settle(page);
  return { page, errors, done: () => context.close() };
}
/** Waits until nothing is loading, the fonts are there and nothing moves. */
export async function settle(page) {
  // Quiet means: something is drawn, nothing is loading, and that has held for a moment.
  await page.waitForFunction(() => {
    const busy = !document.querySelector("#main") || document.fonts.status !== "loaded" || document.querySelector("[data-loading]");
    if (busy) window.quietSince = 0;
    else window.quietSince ||= performance.now();
    return !busy && performance.now() - window.quietSince > 300;
  }, null, { timeout: 8000 }).catch(() => {});
}
/** What sticks out sideways: pages must never scroll sideways, at any width or text size. */
export const overflow = page => page.evaluate(() => {
  const w = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth <= w) return [];
  return [...document.querySelectorAll("body *")].filter(e => e.getBoundingClientRect().right > w + 1).slice(0, 8).map(e => `${e.tagName.toLowerCase()}.${String(e.className?.baseVal ?? e.className).slice(0, 60)} ${Math.round(e.getBoundingClientRect().right)}`);
});
