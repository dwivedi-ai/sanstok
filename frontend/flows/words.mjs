/** The dictionary and the word panel: searching, spelling, browsing, the page of a word, its tables, going back, saving. */
import assert from "node:assert/strict";
import { open, overflow, quit, settle } from "../tools/browser.mjs";

const place = page => decodeURIComponent(new URL(page.url()).pathname + new URL(page.url()).search);
/** A line whose words are of every kind: a compound, joined words, one that nobody knows. */
const LINE = { slp1: "", deva: "सीता नदीतीरं गच्छतीति नास्ति ब्लबक्ष्", iast: "" };
const withLine = page => page.route("**/words/*/examples*", route => route.fulfill({ json: [{ text: LINE, hits: [], work: { hi: "परीक्षा", en: "Test" }, author: null, location: "1", prose: true, source: "dcs" }] }));
try {
  await search();
  await spelling();
  await browse();
  await verb();
  await noun();
  await insideThePanel();
  await trouble();
  await widths();
} finally {
  await quit();
}

async function search() {
  const { page, errors, done } = await open({ path: "/dictionary" });
  const field = page.getByRole("textbox", { name: "Find a word" }), hits = page.locator("main .card").first().getByRole("link");
  /** The first word that was found. */
  const leads = word => hits.first().and(page.getByRole("link", { name: new RegExp(`^${word} `) })).waitFor();
  assert.equal(await field.evaluate(e => e === document.activeElement), true);
  // A form, in Latin letters; then a meaning in Hindi and one in English.
  await page.keyboard.type("gacchati", { delay: 30 });
  await page.getByText("गच्छति is a form of गम्.").waitFor();
  await field.fill("किताब");
  await leads("पुस्तक");
  await field.fill("river");
  await leads("नदी");
  await page.waitForURL(/q=river/);
  // From the field into the list with the arrow key; the address keeps the search for the way back.
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Enter");
  await page.waitForURL("**/dictionary/nadI.n?q=river");
  await page.getByRole("heading", { level: 1, name: "नदी" }).waitFor();
  await page.goBack();
  await page.waitForURL(/dictionary\?q=river/);
  assert.equal(await field.inputValue(), "river");
  await page.getByRole("region", { name: "Recent searches" }).getByRole("link", { name: /नदी/ }).waitFor();
  // Typing on the page of a word is a new search, and no letter is lost.
  await page.goForward();
  await page.getByRole("heading", { level: 1, name: "नदी" }).waitFor();
  await page.getByRole("textbox").fill("");
  await page.keyboard.type("kamala", { delay: 40 });
  await leads("कमल");
  assert.equal(await field.inputValue(), "kamala");
  await page.keyboard.press("Escape");
  assert.equal(await field.inputValue(), "");
  assert.deepEqual(errors, []);
  await done();
}
async function spelling() {
  const { page, errors, done } = await open({ path: "/dictionary?q=गछति", lang: "hi" });
  await page.getByRole("heading", { name: "कोई परिणाम नहीं" }).waitFor();
  await page.getByRole("button", { name: /खोजें: गच्छति/ }).click();
  await page.getByText("गच्छति, गम् का एक रूप है।").waitFor();
  await page.getByRole("textbox").fill("गच्छतीति");
  await page.getByRole("button", { name: "शब्द अलग करके देखें" }).click();
  await page.getByRole("dialog").getByRole("radio", { name: "इति" }).check();
  await page.getByRole("dialog").getByRole("heading", { level: 3, name: "इति" }).waitFor();
  await page.keyboard.press("Escape");
  await page.getByRole("dialog").waitFor({ state: "detached" });
  await page.getByRole("button", { name: "खोज साफ़ करें" }).click();
  await page.getByRole("heading", { name: "सबसे काम के शब्द" }).waitFor();
  assert.deepEqual(errors, []);
  await done();
}
async function browse() {
  const { page, errors, done } = await open({ path: "/dictionary" });
  const words = page.locator("main .card").first().getByRole("link");
  await page.getByRole("button", { name: "Level A–E" }).click();
  await page.getByRole("menuitemradio", { name: "Level A", exact: true }).click();
  await page.getByRole("button", { name: "All topics" }).click();
  await page.getByRole("menuitemradio", { name: "Food" }).first().click();
  await words.first().waitFor();
  assert.match(place(page), /level=1/);
  assert.match(place(page), /topic=/);
  await page.goto(new URL("/dictionary", page.url()).href);
  await words.nth(29).waitFor();
  await page.getByRole("button", { name: "Show 30 more" }).click();
  await words.nth(59).waitFor();
  assert.deepEqual(errors, []);
  await done();
}
async function verb() {
  const { page, errors, done } = await open({ path: "/dictionary/gam.v1?q=गच्छति" });
  await page.getByText("गच्छति is a form of this verb.").waitFor();
  const panel = page.locator("section", { has: page.getByRole("button", { name: "Close" }) }).last();
  await page.getByRole("button", { name: "Word details and forms" }).click();
  await panel.getByRole("heading", { name: "Forms of gam" }).waitFor();
  // The table by keyboard: one tab stop, then the arrows.
  await panel.getByRole("button", { name: /Present/ }).click();
  await panel.getByRole("button", { name: /गच्छति$/, pressed: true }).focus();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("ArrowRight");
  await page.keyboard.press("Enter");
  await panel.getByText("You two · now, or always").waitFor();
  assert.equal(await panel.locator("[data-stop][tabindex='0']").count(), 1);
  await panel.getByRole("radio", { name: "Past", exact: true }).check();
  await panel.getByText("You two · in the past").waitFor();
  await panel.getByRole("button", { name: "Copy the table" }).click();
  assert.match(await page.evaluate(() => navigator.clipboard.readText()), /अगच्छत्\tअगच्छताम्\tअगच्छन्/);
  // How it was made, a rule, and all the way back with the focus where it was.
  await panel.getByRole("button", { name: "How was it made?" }).click();
  await panel.getByRole("heading", { name: "Step by step" }).waitFor();
  await panel.getByRole("button", { name: "See the rule" }).nth(1).click();
  await panel.getByRole("link", { name: "The whole rule in the library" }).waitFor();
  await panel.getByRole("button", { name: "Back" }).click();
  assert.equal(await panel.getByRole("button", { name: "See the rule" }).nth(1).evaluate(e => e === document.activeElement), true);
  await panel.getByRole("button", { name: "Back" }).click();
  await panel.getByRole("button", { name: "Back" }).click();
  assert.match(await page.evaluate(() => document.activeElement?.textContent), /Present/);
  // Rarer forms, and the word saved for practice and taken out again.
  await panel.getByRole("button", { name: "More forms" }).click();
  await panel.getByRole("heading", { name: "New words made from it" }).waitFor();
  await panel.getByRole("button", { name: "Save to practise" }).click();
  await panel.getByRole("button", { name: "Remove from practice" }).click();
  await panel.getByRole("button", { name: "Save to practise" }).waitFor();
  await page.keyboard.press("Escape");
  await page.getByRole("heading", { name: "Explore this word" }).waitFor();
  assert.deepEqual(errors, []);
  await done();
}
async function noun() {
  const { page, errors, done } = await open({ path: "/dictionary/asmad.pron", phone: true, lang: "hi", latin: true });
  await page.getByRole("button", { name: "शब्द परिचय और रूप" }).click();
  const sheet = page.getByRole("dialog");
  await sheet.getByRole("button", { name: /एक/ }).first().click();
  await sheet.getByRole("button", { name: /माम्, मा/ }).click();
  await sheet.getByRole("heading", { name: "एक से अधिक सही रूप" }).waitFor();
  await sheet.getByRole("button", { name: /^मा\b|^मा / }).last().click();
  assert.deepEqual(await overflow(page), []);
  assert.deepEqual(errors, []);
  await done();
}
/** Words inside the panel open in the panel: compounds, joined words, unknown ones. */
async function insideThePanel() {
  const { page, errors, done } = await open({ path: "/dictionary/ca.ind", phone: true });
  await withLine(page);
  await page.getByRole("button", { name: "Word details" }).click();
  const sheet = page.getByRole("dialog");
  await sheet.getByText("This word never changes.").waitFor();
  await sheet.getByRole("button", { name: "Examples" }).click();
  const word = text => sheet.getByRole("button", { name: `${text}, open meaning` });
  await word("नदीतीरं").click();
  await sheet.getByRole("heading", { name: "Made of:" }).waitFor();
  await word("नदी").click();
  await sheet.getByRole("heading", { name: "Forms of nadī" }).waitFor();
  await sheet.getByRole("button", { name: "Back" }).click();
  await sheet.getByRole("button", { name: "Back" }).click();
  await word("नास्ति").click();
  await sheet.getByRole("radio", { name: "अस्ति" }).check();
  await sheet.getByRole("heading", { name: "Forms of as" }).waitFor();
  await sheet.getByRole("button", { name: "Back" }).click();
  await word("ब्लबक्ष्").click();
  await sheet.getByRole("heading", { name: "This word is not recognised" }).waitFor();
  await sheet.getByRole("link", { name: "Search the dictionary" }).click();
  await page.waitForURL(/dictionary\?q=/);
  assert.equal(await page.getByRole("textbox").inputValue(), "ब्लबक्ष्");
  assert.deepEqual(errors, []);
  await done();
}
async function trouble() {
  const { page, done } = await open({ path: "/dictionary" });
  let broken = true;
  await page.route("**/dictionary/search*", route => (broken ? route.fulfill({ status: 500, json: { error: { code: "internal", message: { hi: "गड़बड़ी", en: "Trouble" }, fields: [] } } }) : route.continue()));
  await page.keyboard.type("nadI");
  await page.getByRole("heading", { name: "That did not work" }).waitFor();
  assert.equal(await page.getByRole("textbox").inputValue(), "nadI");
  broken = false;
  await page.getByRole("button", { name: "Try again" }).click();
  await page.locator("main .card").first().getByText("नदी", { exact: true }).first().waitFor();
  await page.goto(new URL("/dictionary/no.such", page.url()).href);
  await page.getByRole("heading", { name: "That did not work" }).waitFor();
  await settle(page);
  await done();
}
async function widths() {
  const long = "mAryAdevAlayaSvetaBARqIlagartavegaBrAmasrotaHsannikawatisiliyadevAlayalohitaguhAsannikawagrAma.name";
  const paths = ["/dictionary", "/dictionary?q=गच्छति", "/dictionary?q=गछति", "/dictionary/gam.v1", "/dictionary/asmad.pron", "/dictionary/lAvaRya.n", `/dictionary/${long}`];
  const looks = [[320, 100], [412, 100], [412, 200], [768, 100], [1024, 100], [1440, 100], [1440, 200]];
  const wide = [];
  const at = async ([width, zoom]) => {
    const { page, errors, done } = await open({ path: "/dictionary", width, zoom, lang: width % 3 ? "hi" : "en", latin: true, phone: width < 700 });
    const look = async where => {
      await settle(page);
      const out = await overflow(page);
      if (out.length) wide.push(`${where} at ${width} px, ${zoom}%: ${out.join(", ")}`);
    };
    for (const path of paths) {
      await page.goto(new URL(path, page.url()).href);
      await look(path);
    }
    await page.goto(new URL("/dictionary/asmad.pron", page.url()).href);
    await page.getByRole("button", { name: /Word details and forms|शब्द परिचय और रूप/ }).click();
    await look("the panel");
    const panel = page.locator("section", { has: page.getByRole("button", { name: /^Close$|^बंद करें$/ }) }).last();
    await panel.getByRole("button", { name: /अहम्/ }).first().click();
    await look("a table");
    // The table itself may scroll; the panel around it must not.
    const body = await panel.locator("table").evaluate(t => { const box = t.closest("section").children[1]; return box.scrollWidth - box.clientWidth; });
    if (body > 1) wide.push(`the panel scrolls sideways by ${body} at ${width} px, ${zoom}%`);
    assert.deepEqual(errors, []);
    await done();
  };
  // Three windows at a time, so that a small computer has room for them.
  while (looks.length) await Promise.all(looks.splice(0, 3).map(at));
  assert.deepEqual(wide, []);
}
