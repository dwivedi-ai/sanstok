/** The writing desk: typing, checking, fixing, words, the sentence tools, the dictionary, alone mode, and all of it on a phone. */
import assert from "node:assert/strict";
import { open as openPage, overflow, quit, settle } from "../tools/browser.mjs";

const open = async options => {
  const opened = await openPage(options);
  opened.page.setDefaultTimeout(8000);
  return opened;
};

/** With SHOTS=/folder/ every station is also saved as a picture. */
const shot = (page, name) => process.env.SHOTS && page.screenshot({ path: `${process.env.SHOTS}desk.${name}.png` });
const text = page => page.locator(".cm-content");
const written = page => text(page).evaluate(e => [...e.querySelectorAll(".cm-line")].map(l => l.innerText).join("\n").trim());
const button = (page, name, exact = true) => page.getByRole("button", { name, exact });
const write = async (page, line) => {
  await text(page).focus();
  await page.keyboard.press("Control+a");
  await page.keyboard.insertText(line);
};
const saved = page => page.getByText("Saved locally").first().waitFor();
const stored = (page, id) => page.evaluate(i => fetch(`/api/v1/pieces/${i}`).then(r => r.json()), id);
const idOf = page => decodeURIComponent(new URL(page.url()).pathname.split("/")[2]);

async function typing() {
  const { page, errors, done } = await open({ path: "/write?new=1" });
  await text(page).click();
  await page.keyboard.type("gacchati", { delay: 25 });
  await page.getByText("Choose a reading").waitFor();
  await page.keyboard.press("Enter");
  await page.waitForFunction(() => /गच्छति/.test(document.querySelector(".cm-content").textContent));
  await write(page, "सीता वनम् गच्छन्ति। अहं पुस्तकं पठामि।");
  await page.getByRole("textbox", { name: /title/i }).fill("वने सीता");
  await saved(page);
  await page.waitForURL(/\/write\/.+/);
  const id = idOf(page);
  // What was written is still there after a reload.
  await page.reload();
  await settle(page);
  assert.equal(await written(page), "सीता वनम् गच्छन्ति। अहं पुस्तकं पठामि।");
  assert.equal((await stored(page, id)).title, "वने सीता");
  assert.deepEqual(errors, []);
  await done();
  return id;
}
async function checking(id) {
  const { page, errors, done } = await open({ path: `/write/${id}` });
  await button(page, "Check").click();
  await page.getByText("1 mark", { exact: true }).first().waitFor();
  await page.getByRole("button", { name: /differ in number/ }).click();
  await shot(page, "mark");
  await button(page, "Show me the answer").click();
  await page.getByRole("heading", { name: "Choose one change" }).waitFor();
  await shot(page, "answer");
  await page.getByRole("button", { name: /गच्छति(?!.*न्ति$)/ }).first().click();
  await page.waitForFunction(() => /गच्छति।/.test(document.querySelector(".cm-content").textContent), null, { timeout: 5000 }).catch(() => {});
  await shot(page, "fixed");
  if (!/गच्छति।/.test(await written(page))) await page.locator("aside, section").getByRole("button", { name: /Apply|Use/ }).first().click();
  assert.match(await written(page), /^सीता वनम् गच्छति। अहं/);
  await button(page, "Check").click();
  await page.getByText("No issues found").first().waitFor();
  await shot(page, "clean");
  await text(page).click();
  await page.keyboard.press("Control+z");
  assert.match(await written(page), /गच्छन्ति/, "a fix is one step to undo");
  await page.keyboard.press("Control+y");
  assert.match(await written(page), /गच्छति।/);
  assert.deepEqual(errors, []);
  await done();
}
async function words(id) {
  const { page, errors, done } = await open({ path: `/write/${id}` });
  await write(page, "बालकः वनं गच्छति।");
  await button(page, "Word by word").first().click();
  await page.getByRole("heading", { name: "Word by word" }).waitFor();
  await settle(page);
  assert.ok(await page.getByText("forest").count(), "a tool speaks of what has just been written, not of the sentence before");
  await shot(page, "words");
  const word = await text(page).locator(".cm-line").first().evaluate(line => {
    const range = document.createRange(), walk = document.createTreeWalker(line, NodeFilter.SHOW_TEXT), at = line.textContent.indexOf("गच्छति");
    for (let seen = 0, n; (n = walk.nextNode()); seen += n.length) if (at < seen + n.length) { range.setStart(n, at - seen); range.setEnd(n, Math.min(n.length, at - seen + 6)); break; }
    const { x, y, width, height } = range.getBoundingClientRect();
    return { x: x + width / 2, y: y + height / 2 };
  });
  await page.mouse.dblclick(word.x, word.y);
  await page.getByRole("heading", { name: "Word details" }).waitFor();
  await settle(page);
  await shot(page, "word");
  assert.deepEqual(errors, []);
  await done();
}
async function tools(id) {
  const { page, errors, done } = await open({ path: `/write/${id}` });
  const tool = async name => {
    await button(page, "Sentence tools").click();
    await page.locator("main").getByRole("button", { name }).last().click();
    await settle(page);
  };
  await write(page, "बालकः वनं गच्छति।");
  await tool("Change this sentence");
  await page.getByRole("radio", { name: "Past", exact: true }).check();
  await shot(page, "change");
  await button(page, "Apply change").click();
  assert.match(await written(page), /अगच्छत्/);
  await tool("What can I add?");
  await shot(page, "add");
  const before = await written(page);
  await tool("Build a sentence");
  await page.getByRole("button", { name: /गम्/ }).click();
  await page.getByRole("button", { name: /^who/i }).first().click();
  await page.getByRole("button", { name: /सीता/ }).click();
  await page.getByText("सीता गच्छति").waitFor();
  await shot(page, "build");
  await button(page, "Insert in text").click();
  assert.equal(await written(page), `${before} सीता गच्छति।`);
  await tool("Dictionary");
  await page.getByRole("textbox", { name: "Find a word" }).fill("river");
  await button(page, "All forms").click();
  await settle(page);
  await shot(page, "forms");
  assert.deepEqual(errors, []);
  await done();
}
async function alone() {
  const { page, errors, done } = await open({ path: "/write" });
  await button(page, "Alone mode").click();
  await button(page, "Start now").click();
  await page.getByRole("timer").waitFor();
  await text(page).click();
  await page.keyboard.insertText("अहं गृहं गच्छामि। माता जलं पिबति।");
  await shot(page, "alone");
  await page.reload();
  await page.getByRole("timer").waitFor();
  assert.match(await written(page), /गच्छामि/, "the session goes on after a reload");
  await button(page, "End session").click();
  await page.getByRole("dialog").getByRole("button", { name: "End session" }).click();
  await page.getByRole("heading", { name: "The session is over" }).waitFor();
  await shot(page, "alone-done");
  await button(page, "Go on with help").click();
  await button(page, "Check").waitFor();
  assert.deepEqual(errors, []);
  await done();
}
async function phone(id) {
  const { page, errors, done } = await open({ path: `/write/${id}`, phone: true, lang: "hi" });
  await write(page, "सीता वनम् गच्छन्ति।");
  await shot(page, "phone");
  await button(page, "जाँचें").click();
  await page.getByRole("button", { name: /1 .*देखें/ }).waitFor();
  await shot(page, "phone-checked");
  await page.getByRole("button", { name: /1 .*देखें/ }).click();
  await page.getByRole("dialog").getByRole("button", { name: /वचन/ }).waitFor();
  await page.waitForTimeout(250);
  await shot(page, "phone-results");
  assert.deepEqual(await overflow(page), []);
  assert.deepEqual(errors, []);
  await done();
}
async function widths(id) {
  const faults = [];
  for (const size of [{ width: 320 }, { width: 412, zoom: 200, phone: true }, { width: 768 }, { width: 1024 }, { width: 1440, zoom: 200 }]) {
    const { page, errors, done } = await open({ path: `/write/${id}`, latin: true, lang: "hi", height: 900, ...size });
    const out = await overflow(page);
    if (out.length) faults.push(`${size.width}, text ${size.zoom ?? 100}%: ${out.join(" | ")}`);
    faults.push(...errors);
    await done();
  }
  assert.deepEqual(faults, []);
}

// One station that fails does not hide the others.
const failed = [];
const step = async (name, run) => {
  const began = performance.now();
  const out = await run().catch(e => void failed.push(`${name}: ${e.message.slice(0, 700)}\n${e.stack.split("\n").find(l => l.includes("desk.mjs")) ?? ""}`));
  console.log(`${name} ${((performance.now() - began) / 1000).toFixed(0)} s`);
  return out;
};
try {
  const id = await step("typing", typing);
  if (id) {
    await step("checking", () => checking(id));
    await step("words", () => words(id));
    await step("tools", () => tools(id));
    await step("phone", () => phone(id));
    await step("widths", () => widths(id));
  }
  await step("alone", alone);
} finally {
  await quit();
}
assert.equal(failed.length, 0, failed.join("\n\n"));
