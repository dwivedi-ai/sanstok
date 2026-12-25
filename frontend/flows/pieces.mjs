/** My writing: finding a piece, starting one, its details kept through trouble and a second window, versions, the trash, and the lasting copy. */
import assert from "node:assert/strict";
import { open, overflow, quit, settle, SITE } from "../tools/browser.mjs";

const API = `${SITE}/api/v1`;
async function call(method, path, body) {
  const answer = await fetch(API + path, { method, headers: { "content-type": "application/json" }, body: body && JSON.stringify(body) });
  assert.ok(answer.ok, `${method} ${path}: ${answer.status}`);
  return answer.json();
}
const get = id => call("GET", `/pieces/${id}`);
const make = (piece, text = piece.text) => call("POST", "/pieces", piece).then(p => (text === piece.text ? p : call("PUT", `/pieces/${p.id}`, { ...p, text })));
const change = async (id, what) => call("PUT", `/pieces/${id}`, { ...(await get(id)), ...what });
/** Trouble that a flow makes on purpose. */
const real = errors => errors.filter(e => !/40[49]|422|Failed to load|ERR_FAILED/.test(e));

const LONG = "प्रातः सीता नदीतीरं गच्छति। तत्र जलं शीतलम् अस्ति।";
async function finding(tag) {
  const { page, errors, done } = await open({ path: "/pieces" });
  await page.getByRole("textbox", { name: "Search pieces" }).fill(tag);
  await page.getByText("ग्रामः " + tag).first().waitFor();
  await settle(page);
  const rows = page.locator("main li a");
  assert.equal(await page.getByRole("link", { name: new RegExp(`${tag}.*(Draft|Finished)`) }).count(), 3);
  await page.getByRole("radio", { name: "Finished" }).check();
  await settle(page);
  assert.equal(await page.getByRole("link", { name: new RegExp(`${tag}.*Finished`) }).count(), 0, "nothing of this flow is finished yet");
  await page.goBack();
  await page.goto(`${SITE}/pieces?q=${tag}`);
  await page.getByRole("button", { name: "All genres" }).click();
  await page.getByRole("menuitemradio", { name: "Verse" }).or(page.getByRole("menuitem", { name: "Verse" })).click();
  await page.getByText("शरत् " + tag).first().waitFor();
  await settle(page);
  assert.equal(await page.getByRole("link", { name: new RegExp(`${tag}.*Draft`) }).count(), 1);
  await page.getByRole("textbox").fill("qqqqq");
  await page.getByRole("heading", { name: "No matches" }).waitFor();
  await page.getByRole("button", { name: "Show all pieces" }).click();
  assert.ok((await rows.count()) > 0);
  assert.deepEqual(errors, []);
  await done();
}
async function starting() {
  const { page, errors, done } = await open({ path: "/pieces" });
  await page.getByRole("link", { name: "New piece" }).click();
  await page.getByRole("radio", { name: "Letter" }).check();
  await page.getByRole("heading", { name: "Letter prompts" }).waitFor();
  await page.getByText("Learn from the old writers").click();
  await page.getByRole("button", { name: "Start a letter" }).click();
  await page.waitForURL(/\/write\/.+/);
  const id = decodeURIComponent(new URL(page.url()).pathname.split("/").pop());
  assert.equal((await get(id)).kind, "letter");
  assert.deepEqual(real(errors), []);
  await done();
}
async function details(id, tag) {
  const { page, errors, done } = await open({ path: `/pieces/${id}` });
  const save = page.getByRole("button", { name: "Save details" }), title = page.getByLabel("Title");
  const saved = () => page.locator("header").getByText("Saved", { exact: true }).waitFor();
  assert.ok(await save.isDisabled(), "nothing to save yet");
  // Latin letters are offered in Devanagari.
  await title.fill("nadītīre");
  await page.getByRole("button", { name: "नदीतीरे" }).click();
  assert.equal(await title.inputValue(), "नदीतीरे");
  await title.fill(`नदीतीरे ${tag}`);
  await page.getByLabel("Place").fill("काशी, उत्तर प्रदेश");
  // Left without saving, and found again.
  await page.getByRole("button", { name: /Back/ }).or(page.getByRole("link", { name: /Back/ })).first().click();
  await page.goto(`${SITE}/pieces/${id}`);
  await page.getByRole("heading", { name: "Changes from last time were not saved yet" }).waitFor();
  assert.equal(await title.inputValue(), `नदीतीरे ${tag}`);
  // The text changes at the writing desk meanwhile: both stay.
  await change(id, { text: `${LONG}\nततः सा गृहं गच्छति।` });
  await save.click();
  await saved();
  let now = await get(id);
  assert.deepEqual([now.title, now.place, now.text.split("\n").length], [`नदीतीरे ${tag}`, "काशी, उत्तर प्रदेश", 2]);
  // The program does not answer: nothing is lost, and it says so.
  await page.route("**/api/v1/pieces/**", route => (route.request().method() === "PUT" ? route.abort() : route.fallback()));
  await page.getByRole("radio", { name: "Notes and text" }).check();
  await page.getByRole("button", { name: "Add a word" }).click();
  await page.waitForFunction(() => document.activeElement?.closest("fieldset"));
  await page.keyboard.type("तीर");
  await page.getByLabel("Meaning in Hindi").fill("किनारा");
  await page.getByLabel("Hindi translation").fill("सीता नदी के किनारे जाती है।");
  await save.click();
  await page.getByText("What you typed is kept in this browser").waitFor();
  await page.unroute("**/api/v1/pieces/**");
  await save.click();
  await saved();
  now = await get(id);
  assert.deepEqual([now.glosses.length, now.glosses[0].word.iast, now.translation_hi], [1, "tīra", "सीता नदी के किनारे जाती है।"]);
  // The same detail changed in two windows: nobody wins by chance.
  await page.getByLabel("English translation").fill("Sita walks to the river.");
  await page.getByLabel("My explanation").fill("mine");
  await change(id, { translation_en: "Sita goes to the bank.", author: "अनया देवी" });
  await save.click();
  await page.getByRole("heading", { name: "This piece was also changed elsewhere" }).waitFor();
  assert.equal((await get(id)).translation_en, "Sita goes to the bank.");
  const keep = page.getByRole("button", { name: "Keep these and save" });
  assert.ok(await keep.isDisabled());
  await page.getByRole("radio", { name: "Both" }).check();
  await keep.click();
  await saved();
  now = await get(id);
  assert.deepEqual([now.translation_en, now.explanation, now.author], ["Sita goes to the bank.\n\nSita walks to the river.", "mine", "अनया देवी"]);
  assert.deepEqual(real(errors), []);
  await done();
}
async function versions(id) {
  const before = await get(id);
  const { page, errors, done } = await open({ path: `/pieces/${id}` });
  await page.getByRole("link", { name: /Version history/ }).click();
  await page.getByRole("button", { name: /3 words/ }).last().click();
  await page.locator("main ins").first().waitFor();
  await page.getByRole("button", { name: "Restore selected" }).click();
  await page.getByText("The earlier version is back").waitFor();
  let now = await get(id);
  assert.ok(now.version > before.version && now.text !== before.text);
  await page.getByRole("button", { name: "Undo" }).click();
  await page.waitForFunction(async ([url, text]) => (await fetch(url).then(r => r.json())).text === text, [`${API.replace(SITE, "")}/pieces/${id}`, before.text]);
  now = await get(id);
  assert.equal(now.translation_en, before.translation_en);
  assert.deepEqual(errors, []);
  await done();
}
async function preserving(id, tag) {
  await change(id, { audience: "", licence: "" });
  const { page, errors, done } = await open({ path: `/pieces/${id}/preserve` });
  await page.getByRole("link", { name: /For whom ?: missing/ }).click();
  await page.waitForFunction(() => document.activeElement?.getAttribute("name") === "audience");
  await page.keyboard.type("मेरे पोते-पोतियों के लिए");
  await page.keyboard.press("Enter");
  await page.waitForURL(/preserve$/);
  await page.getByRole("link", { name: /For whom ?: filled in/ }).waitFor();
  await page.getByRole("button", { name: "Choose licence" }).click();
  assert.ok(await page.getByRole("radio", { name: /All rights reserved/ }).isChecked(), "nothing is given away by itself");
  await page.getByRole("radio", { name: /CC BY-SA/ }).check();
  await page.getByText("you cannot withdraw it").waitFor();
  await page.getByRole("button", { name: "Preview" }).click();
  await page.frameLocator("iframe").getByText("CC BY-SA").first().waitFor();
  assert.equal((await get(id)).status, "draft", "looking at it finishes nothing");
  await page.getByText("Where it is saved").click();
  const folder = page.getByLabel("Folder");
  await folder.fill("/etc");
  await page.getByRole("button", { name: "Save package" }).click();
  await page.getByRole("heading", { name: "The package was not made" }).waitFor();
  await folder.fill("");
  await page.getByRole("button", { name: "Save package" }).click();
  await page.getByRole("heading", { name: "Package saved" }).waitFor({ timeout: 40_000 });
  await page.getByRole("button", { name: "Copy the folder path" }).click();
  const path = await page.evaluate(() => navigator.clipboard.readText());
  assert.ok(path.includes(`${id}-v`), path);
  for (const file of ["0-READ-ME.txt", "text.txt", "complete.txt", "page.html"]) await page.getByText(file, { exact: true }).waitFor();
  assert.equal((await get(id)).status, "finished");
  await page.goto(`${SITE}/pieces/${id}/preserve`);
  await page.getByRole("heading", { name: "Copies saved before" }).waitFor();
  await page.goto(`${SITE}/pieces?show=finished&q=${tag}`);
  await page.getByRole("link", { name: new RegExp(`नदीतीरे ${tag}`) }).first().waitFor();
  assert.deepEqual(real(errors), []);
  await done();
}
async function trash(id, tag) {
  const { page, errors, done } = await open({ path: `/pieces/${id}` });
  await page.getByRole("button", { name: /Move to trash/ }).click();
  await page.waitForURL(/\/pieces$/);
  await page.getByRole("button", { name: "Undo" }).click();
  await page.getByRole("link", { name: new RegExp(`शरत् ${tag}.*Draft`) }).waitFor();
  await call("DELETE", `/pieces/${id}`);
  await page.goto(`${SITE}/pieces`);
  await page.getByRole("radio", { name: "Trash" }).check();
  await page.getByRole("button", { name: new RegExp(`शरत् ${tag}`) }).click();
  await page.getByRole("button", { name: "Restore selected" }).click();
  await page.getByText("The piece is back").waitFor();
  assert.equal((await get(id)).title, `शरत् ${tag}`);
  await page.goto(`${SITE}/pieces/no-such-piece`);
  await settle(page);
  assert.ok((await page.locator("main").innerText()).length > 20);
  assert.deepEqual(real(errors), []);
  await done();
}
const SIZES = [{ width: 320 }, { width: 412, zoom: 200, phone: true }, { width: 768 }, { width: 1024 }, { width: 1440, zoom: 200 }];
/** Whatever goes wrong at some width is collected, so that one run shows all of it. */
async function widths(places) {
  const faults = [];
  for (const size of SIZES) {
    const { page, errors, done } = await open({ path: places[0], latin: true, lang: "hi", ...size, height: 900 });
    for (const place of places) {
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
/** An empty folder is the first thing a new writer sees. */
async function empty() {
  if ((await call("GET", "/pieces")).length || (await call("GET", "/trash")).length) return;
  const { page, errors, done } = await open({ path: "/pieces" });
  await page.getByRole("heading", { name: "Start your first piece" }).waitFor();
  await page.getByRole("link", { name: "Choose a template" }).click();
  await page.waitForURL(/\/pieces\/new$/);
  assert.deepEqual(errors, []);
  await done();
}

const step = async (name, run) => {
  const began = performance.now();
  await run();
  console.log(`${name} ${((performance.now() - began) / 1000).toFixed(0)} s`);
};
try {
  const tag = Date.now().toString(36);
  await step("empty", empty);
  const story = await make({ kind: "story", title: `तीरे ${tag}`, author: "अनया", text: "सीता प्रातः गच्छति।" }, LONG);
  const verse = await make({ kind: "verse", title: `शरत् ${tag}`, text: "शरदि निर्मलं नभः।\nसरसि शोभते कमलम्॥" });
  const odd = await make({ kind: "essay", title: `ग्रामः ${tag} <b>&</b> 🪔 ${"NoSpacesAtAll".repeat(12)}`, text: `${LONG}\n`.repeat(200) }, `${`${LONG}\n`.repeat(120)}अन्यत्।\n${`${LONG}\n`.repeat(79)}`);
  await step("finding", () => finding(tag));
  await step("starting", starting);
  await step("details", () => details(story.id, tag));
  await step("versions", () => versions(story.id));
  await step("preserving", () => preserving(story.id, tag));
  await step("trash", () => trash(verse.id, tag));
  const of = id => ["", "/words", "/versions", "/preserve", "/preserve?step=licence", "/preserve?step=preview"].map(p => `/pieces/${id}${p}`);
  await call("DELETE", `/pieces/${verse.id}`);
  await step("widths", () => widths(["/pieces", `/pieces?q=${tag}`, "/pieces/new?kind=memoir", "/pieces/trash", ...of(story.id), ...of(odd.id)]));
} finally {
  await quit();
}
