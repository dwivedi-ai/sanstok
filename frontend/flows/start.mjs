/** The first start, the placement check, settings, keyboard page, menu and progress. */
import assert from "node:assert/strict";
import { open, overflow, quit, settle } from "../tools/browser.mjs";

const at = page => new URL(page.url()).pathname;
try {
  await first();
  await level();
  await settings();
  await widths();
} finally {
  await quit();
}

async function first() {
  const { page, errors, done } = await open({ lang: "hi", settings: { started: false } });
  await page.waitForURL("**/start");
  await page.getByRole("radio", { name: "English" }).check();
  await page.getByRole("heading", { name: "Choose a language" }).waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.lang), "en");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await page.waitForURL("**/start/where");
  await page.getByRole("link", { name: "Start lesson 1" }).click();
  await page.waitForURL("**/learn/A01");
  assert.deepEqual(errors, []);
  await done();
}
async function level() {
  const { page, errors, done } = await open({ path: "/start/level", settings: { started: false } });
  await page.getByRole("button", { name: "Begin" }).click();
  const field = page.getByRole("textbox");
  // Two right answers, one in Roman letters, then three misses end the check.
  for (const answer of ["बालकः विद्यालयं गच्छति", "tau paṭhataḥ"]) {
    await field.fill(answer);
    await page.keyboard.press("Enter");
    await page.waitForFunction(() => document.querySelector("textarea")?.value === "");
  }
  for (let i = 3; i <= 5; i++) {
    await page.getByText(`${i} of 12`).waitFor();
    await page.getByRole("button", { name: "I don’t know yet" }).click();
  }
  await page.getByText("Right answers: 2 of 12", { exact: false }).waitFor();
  await page.getByRole("button", { name: /^Open lesson/ }).click();
  await page.waitForURL(/\/learn\/[A-E]\d\d$/);
  assert.deepEqual(errors, []);
  await done();
}
async function settings() {
  const { page, errors, done } = await open({ path: "/settings" });
  await page.getByRole("radio", { name: "Dark" }).check();
  assert.equal(await page.evaluate(() => document.documentElement.dataset.theme), "dark");
  await page.getByRole("radio", { name: "Large" }).check();
  assert.equal(await page.evaluate(() => getComputedStyle(document.documentElement).fontSize), "19.2px");
  await page.getByRole("radio", { name: "देवनागरी + IAST" }).check();
  await page.getByText("sītā nadītīraṃ gacchati.").waitFor();
  const saved = page.waitForRequest(r => r.method() === "PATCH");
  await page.getByLabel("Author").fill("लेखकः");
  await page.keyboard.press("Tab");
  assert.deepEqual((await saved).postDataJSON(), { author: "लेखकः" });
  await page.getByRole("button", { name: /Copy the path/ }).click();
  assert.match(await page.evaluate(() => navigator.clipboard.readText()), /^\//);
  await page.getByRole("link", { name: /Keyboard shortcuts/ }).click();
  await page.getByText("Ctrl + Enter").waitFor();
  await page.getByRole("button", { name: "Back" }).click();
  await page.waitForURL("**/settings");
  await page.getByRole("link", { name: /Sources and licences/ }).click();
  await page.getByText("CC BY-SA 4.0").first().waitFor();
  assert.deepEqual(errors, []);
  await done();
}
async function widths() {
  const paths = ["/menu", "/progress", "/settings", "/settings/keys", "/settings/sources", "/start", "/start/where", "/start/level", "/start/data"];
  const looks = [[320, 100], [412, 200], [768, 100], [1024, 100], [1440, 200]];
  const wide = [];
  await Promise.all(looks.map(async ([width, zoom]) => {
    const { page, errors, done } = await open({ width, zoom, lang: "hi", latin: true });
    for (const path of paths) {
      await page.evaluate(p => { history.pushState(null, "", p); dispatchEvent(new PopStateEvent("popstate")); }, path);
      await settle(page);
      assert.equal(at(page), path);
      const out = await overflow(page);
      if (out.length) wide.push(`${path} at ${width} px, ${zoom}%: ${out.join(", ")}`);
    }
    assert.deepEqual(errors, []);
    await done();
  }));
  assert.deepEqual(wide, []);
}
