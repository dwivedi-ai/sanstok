/** The library: finding, reading, looking words up, checking a quotation, making a sentence and putting it into a piece. */
import assert from "node:assert/strict";
import { open, overflow, quit, settle, SITE } from "../tools/browser.mjs";

const PLACES = ["/library", "/library?q=nadi", "/library/rules", "/library/steps", "/library/misquotes", "/library/rules/agree.verb-subject", "/library/passages/nakulah", "/library/passages/nakulah/words", "/library/sayings/vasudhaiva-kutumbakam", "/library/sayings/adyaiva-kuru", "/library/patterns/a-not-b", "/library/idioms/manasi-nidha", "/library/maxims/andha-gaja", "/library/figures/upama", "/library/faults/main-point-in-compound", "/library/false-friends/nirbhara"];
const SIZES = [{ width: 320 }, { width: 412, zoom: 200, phone: true }, { width: 768 }, { width: 1024 }, { width: 1440, zoom: 200 }];

/** Whatever goes wrong at some width is collected, so that one run shows all of it. */
async function widths() {
  const faults = [];
  for (const size of SIZES) {
    const { page, errors, done } = await open({ path: PLACES[0], latin: true, lang: "hi", ...size, height: 900 });
    for (const place of PLACES) {
      await page.goto(SITE + place);
      await settle(page);
      const out = await overflow(page);
      if (out.length) faults.push(`${place} at ${size.width}, text ${size.zoom ?? 100}%: ${out.join(" | ")}`);
    }
    faults.push(...errors);
    await done();
  }
  assert.deepEqual(faults, []);
}
async function finding() {
  const { page, errors, done } = await open({ path: "/library" });
  await page.getByRole("textbox", { name: "Search a word or line" }).fill("shanti");
  await settle(page);
  assert.match(page.url(), /\?q=shanti$/);
  assert.ok(await page.getByRole("status").filter({ hasText: /found/ }).count());
  await page.getByRole("textbox").fill("qqqqq");
  await page.getByRole("heading", { name: "No matches" }).waitFor();
  await page.getByRole("button", { name: "Clear search" }).last().click();
  await page.getByRole("link", { name: /Grammar rules/ }).click();
  await settle(page);
  await page.getByRole("button", { name: "All levels" }).click();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  await page.getByText("73 found").waitFor();
  const before = await page.locator("main .card li").count();
  await page.getByRole("button", { name: "Show more" }).click();
  assert.ok((await page.locator("main .card li").count()) > before);
  await page.getByRole("textbox").fill("doer");
  await page.getByRole("link", { name: /The verb matches the doer/ }).click();
  await page.getByRole("heading", { name: "Incorrect" }).waitFor();
  await page.goBack();
  assert.equal(await page.getByRole("textbox").inputValue(), "doer", "going back keeps the search");
  await page.goto(`${SITE}/library/rules/no-such-rule`);
  await page.getByRole("heading", { name: "This was not found" }).waitFor();
  assert.deepEqual(errors.filter(e => !/404/.test(e)), []);
  await done();
}
async function reading() {
  const { page, errors, done } = await open({ path: "/library/passages/patram-pushpam" });
  assert.equal(await page.getByText("a leaf, a flower, a fruit").count(), 0);
  const toggle = page.getByRole("button", { name: "Show translation" });
  await toggle.focus();
  await page.keyboard.press("Enter");
  await page.getByRole("button", { name: "Hide translation" }).waitFor();
  await page.locator("[data-stop]").first().click();
  await page.getByRole("dialog").waitFor();
  await page.keyboard.press("Escape");
  await page.getByRole("dialog").waitFor({ state: "detached" });
  await page.getByRole("button", { name: "Save", exact: true }).click();
  await page.getByRole("link", { name: "Word meanings" }).first().click();
  await page.getByRole("radio", { name: "Sentence 2" }).check();
  await page.getByText("accept", { exact: false }).or(page.locator("dl dd").first()).first().waitFor();
  await page.goto(`${SITE}/library`);
  await page.getByRole("link", { name: /A leaf, a flower/ }).waitFor();
  assert.deepEqual(errors, []);
  await done();
}
async function making() {
  const { page, errors, done } = await open({ path: "/library/patterns/yatha-tatha" });
  await page.getByLabel("Place 1").fill("nadī");
  await page.getByRole("button", { name: "नदी", exact: true }).click();
  await page.getByLabel("Place 2").fill("जीवनम्");
  const made = "यथा नदी एवं जीवनम्";
  await page.locator("p", { hasText: made }).waitFor();
  await page.getByRole("button", { name: "Insert in draft" }).click();
  await page.getByRole("dialog").getByRole("radio", { name: "New piece" }).check();
  await page.getByRole("button", { name: "Insert", exact: true }).click();
  await page.getByRole("button", { name: "Open the piece" }).waitFor();
  const [piece] = await page.evaluate(() => fetch("/api/v1/pieces?sort=updated").then(r => r.json()));
  assert.equal(piece.start, made);
  // A second line goes below the first.
  await page.goto(`${SITE}/library/sayings/adyaiva-kuru`);
  await page.getByRole("button", { name: "Insert in draft" }).click();
  await page.getByRole("dialog").getByRole("radio", { name: made }).check();
  await page.getByRole("button", { name: "Insert", exact: true }).click();
  await page.getByRole("button", { name: "Open the piece" }).waitFor();
  const { text } = await page.evaluate(id => fetch(`/api/v1/pieces/${id}`).then(r => r.json()), piece.id);
  assert.equal(text.split("\n").length, 2);
  assert.ok(text.startsWith(made));
  assert.deepEqual(errors, []);
  await done();
}
try {
  await finding();
  await reading();
  await making();
  await widths();
} finally {
  await quit();
}
