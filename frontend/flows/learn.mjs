/** Home, the course, a lesson with the mouse and one with the keyboard, extra practice and the daily review. */
import assert from "node:assert/strict";
import { appendFile, mkdir } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, sep } from "node:path";
import { open, overflow, quit, settle, SITE } from "../tools/browser.mjs";

const get = async path => (await fetch(`${SITE}/api/v1${path}`)).json();
const answerTo = id => get(`/exercises/answer?exercise_id=${encodeURIComponent(id)}`);
const press = (page, name) => page.getByRole("button", { name, exact: true }).click();
const heading = (page, name) => page.getByRole("heading", { name }).waitFor();
/** The button that leads on has the focus once an answer is in. */
const main = page => page.locator("[data-exercise] [data-main]");

/** Picks the choice with this number, or writes. */
const byMouse = { pick: (page, n) => page.locator("[data-pick]").nth(n).click(), write: (page, text) => page.getByRole("textbox").fill(text), check: page => press(page, "Check"), on: page => press(page, "Continue") };
const byKeyboard = {
  pick: (page, n) => page.keyboard.press(String(n + 1)),
  write: async (page, text) => {
    await page.waitForFunction(() => document.activeElement?.matches("textarea"));
    await page.keyboard.press("Control+A");
    await page.keyboard.type(text);
  },
  check: page => page.keyboard.press("Control+Enter"),
  on: page => page.keyboard.press("Enter"),
};

try {
  await first();
  await lesson("A01", byMouse);
  await lesson("A02", byKeyboard);
  await kindly();
  await anew();
  await touch();
  await drill();
  await review();
  await widths();
} finally {
  await quit();
}

/** Gives the program's own answer to an exercise. */
async function solve(page, { id, kind, options }, hand) {
  const { sanskrit, options: right, pairs, meanings } = await answerTo(id);
  if (kind === "choose") await hand.pick(page, right[0]);
  else if (kind === "match") {
    const shown = await page.getByRole("group", { name: "Right" }).getByRole("button").evaluateAll(all => all.map(b => b.querySelector("span:not([aria-hidden])").textContent));
    for (const { text } of pairs) await hand.pick(page, shown.indexOf(text.en.replaceAll("**", "")));
  } else if (kind === "order") {
    const left = options.map(o => o.text.hi);
    for (const word of sanskrit[0].deva.replace(/[।.]/g, "").trim().split(/\s+/)) {
      const n = left.indexOf(word);
      left[n] = null;
      await hand.pick(page, n);
    }
  } else await hand.write(page, kind === "free_write" ? "अहम् अत्र लिखामि।" : kind === "from_sanskrit" ? meanings.en : sanskrit[0].deva);
  await hand.check(page);
  await main(page).waitFor();
  assert.equal(await main(page).textContent(), "Continue", `${id}: our own answer should be right`);
}

/** Someone who has not begun is asked to; whoever has begun is led to the first lesson. */
async function first() {
  const { page, errors, done } = await open();
  await heading(page, "Begin");
  assert.match(await page.getByRole("link", { name: "Begin", exact: true }).getAttribute("href"), /\/start$/);
  assert.deepEqual(errors, []);
  await done();
  await fetch(`${SITE}/api/v1/settings`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ started: true }) });
}
async function lesson(id, hand) {
  const { page, errors, done } = await open({ path: "/" });
  const { title, order, steps } = await get(`/lessons/${id}`);
  await heading(page, title.en);
  await page.getByRole("link", { name: "Start lesson" }).click();
  await page.waitForURL(`**/learn/${id}`);
  await page.getByRole("button", { name: "Continue" }).focus();
  for (const [n, { exercise }] of steps.entries()) {
    await page.getByText(`${n + 1} / ${steps.length}`, { exact: true }).waitFor();
    if (exercise) await solve(page, exercise, hand);
    if (n === 8) {
      // A reload in the middle opens the same step; earlier ones can be reached from there.
      await page.reload();
      await page.getByText(`${n + 1} / ${steps.length}`, { exact: true }).waitFor();
      await press(page, "Previous step");
      await page.getByText(`${n} / ${steps.length}`, { exact: true }).waitFor();
      await press(page, "Next step");
      if (exercise) await solve(page, exercise, hand);
    }
    await hand.on(page);
  }
  await heading(page, `You finished lesson ${order}.`);
  await page.waitForFunction(async lesson => (await (await fetch("/api/v1/progress")).json()).lessons_done.includes(lesson), id);
  await page.getByRole("link", { name: "Go home" }).click();
  const { next_step } = await get("/home");
  assert.notEqual(next_step.target, id);
  await heading(page, next_step.title.en);
  await page.getByRole("link", { name: "Learn", exact: true }).click();
  await page.getByRole("button", { name: /Foundations/ }).click();
  await page.getByRole("link", { name: title.en }).filter({ hasText: "done" }).waitFor();
  assert.deepEqual(errors, []);
  await done();
}

/** Runs in the page: as if one had come as far as this step. */
function comeTo([lesson, at]) {
  localStorage.setItem(`sanstok.lesson.${lesson}`, JSON.stringify({ at, far: at, drafts: {} }));
}
async function openAt(page, id, at) {
  await page.evaluate(comeTo, [id, at]);
  await page.goto(`${SITE}/learn/${id}`);
  await settle(page);
}
async function stepOf(id, kind) {
  return (await get(`/lessons/${id}`)).steps.findIndex(s => s.exercise?.kind === kind);
}

/** A mistake, the hint, the answer, and a program that does not answer: nothing typed is lost. */
/** After a wrong answer another choice can be picked at once, without "Try again" first. */
async function anew() {
  const { page, errors, done } = await open();
  await openAt(page, "A01", await stepOf("A01", "choose"));
  const { steps } = await get("/lessons/A01"), card = steps.find(s => s.exercise?.kind === "choose").exercise;
  const right = (await answerTo(card.id)).options[0], wrong = right === 0 ? 1 : 0, option = n => page.locator("[data-pick]").nth(n);
  await option(wrong).click();
  await press(page, "Check");
  await page.getByText("Not yet", { exact: true }).waitFor();
  await option(right).click();
  await page.getByText("Not yet", { exact: true }).waitFor({ state: "detached" });
  await press(page, "Check");
  await main(page).filter({ hasText: "Continue" }).waitFor();
  assert.ok(await option(wrong).isDisabled(), "a right answer is final");
  // Pairs: all in the order they stand, which is wrong; then two of them are put right.
  await openAt(page, "A01", await stepOf("A01", "match"));
  const { exercise } = steps.find(s => s.exercise?.kind === "match"), { pairs } = await answerTo(exercise.id);
  for (let n = 0; n < exercise.options.length; n++) await option(n).click();
  await press(page, "Check");
  await page.getByRole("button", { name: "Try again" }).waitFor();
  const lefts = page.getByRole("group", { name: "Left" }).getByRole("button"), rights = page.getByRole("group", { name: "Right" }).getByRole("button");
  const shown = await rights.evaluateAll(all => all.map(b => b.querySelector("span:not([aria-hidden])").textContent));
  for (const [n, { text }] of pairs.entries()) {
    await lefts.nth(n).click();
    const at = shown.indexOf(text.en.replaceAll("**", ""));
    if (!(await rights.nth(at).textContent()).startsWith(String(n + 1))) await rights.nth(at).click();
  }
  await press(page, "Check");
  await main(page).filter({ hasText: "Continue" }).waitFor();
  assert.deepEqual(errors, []);
  await done();
}
async function kindly() {
  const { page, done } = await open();
  await openAt(page, "A01", await stepOf("A01", "type_form"));
  const field = page.getByRole("textbox");
  await field.fill("हसति");
  await page.reload();
  assert.equal(await field.inputValue(), "हसति", "a reload keeps what was typed");
  assert.equal(await page.getByRole("button", { name: "Show answer" }).count(), 0, "the hint comes before the answer");
  await page.route("**/exercises/grade", route => route.abort());
  await press(page, "Check");
  await page.locator("[data-exercise]").getByText(/is not answering/).waitFor();
  assert.equal(await field.inputValue(), "हसति", "an answer that could not be sent is still there");
  await page.unroute("**/exercises/grade");
  await press(page, "Check");
  await press(page, "Hint");
  await press(page, "Answer");
  await page.getByText("Our answer").waitFor();
  await press(page, "Try again");
  // Latin letters are read as Sanskrit and shown so before they are sent.
  await field.fill("hasAmi");
  await page.getByText("Understood as").waitFor();
  await field.press("Enter");
  await main(page).filter({ hasText: "Continue" }).waitFor();
  await done();
}
async function touch() {
  const { page, errors, done } = await open({ phone: true, lang: "hi", dark: true });
  for (const kind of ["match", "order"]) {
    await openAt(page, "A01", await stepOf("A01", kind));
    const tiles = page.locator("[data-pick]");
    for (let i = 0; i < (await tiles.count()); i++) await tiles.nth(i).tap();
    await page.getByRole("button", { name: "जाँचें" }).tap();
    await main(page).waitFor();
  }
  assert.deepEqual(errors, []);
  await done();
}

async function drill() {
  const { page, errors, done } = await open({ path: "/practice" });
  await page.getByRole("textbox", { name: "Find a topic" }).fill("-āmi");
  await page.getByRole("link", { name: /I: -āmi/ }).first().click();
  await page.waitForURL("**/practice/tense.lat.1.s");
  await main(page).or(page.locator("[data-exercise]")).first().waitFor();
  const { cards } = await page.evaluate(() => JSON.parse(sessionStorage.getItem("sanstok.drill")));
  for (const [n, card] of cards.entries()) {
    await page.getByText(`${n + 1} / ${cards.length}`, { exact: true }).waitFor();
    await solve(page, card, n % 2 ? byKeyboard : byMouse);
    if (n === 1) {
      await page.reload();
      await page.getByText(`${n + 1} / ${cards.length}`, { exact: true }).waitFor();
      await solve(page, card, byMouse);
    }
    await press(page, "Continue");
  }
  await heading(page, "This practice is done");
  await press(page, "New questions");
  await page.getByText(`1 / ${cards.length}`, { exact: true }).waitFor();
  assert.notEqual(await page.evaluate(() => JSON.parse(sessionStorage.getItem("sanstok.drill")).cards[0].id), cards[0].id);
  assert.deepEqual(errors, []);
  // An address without questions says so.
  await page.goto(`${SITE}/practice/no.such.topic`);
  await heading(page, "No questions on this topic");
  await done();
}

/** Words and lessons come back the day after, so a day is put before this one in the journal of the throwaway folder. */
async function yesterday() {
  const { folder } = await get("/settings");
  assert.ok(folder.startsWith(tmpdir() + sep), `not a throwaway folder: ${folder}`);
  const now = new Date(), at = `${new Date(now - 86_400_000).toLocaleDateString("sv")}T12:00:00`;
  const { words } = await get("/lessons/A02");
  const events = [{ at, do: "word", word: words[0] }, { at, do: "word", word: words[2] }, { at, do: "lesson", lesson: "A01", words: [], cards: ["syntax.negation"] }];
  await mkdir(join(folder, "learning"), { recursive: true });
  // Files are read in the order of their names: this one comes before that of the year.
  await appendFile(join(folder, "learning", `journal-${now.getFullYear()}-0.jsonl`), events.map(e => `${JSON.stringify(e)}\n`).join(""));
}
async function review() {
  const { page, errors, done } = await open({ path: "/review" });
  await heading(page, "Nothing due today");
  await yesterday();
  await page.goto(SITE);
  await page.getByRole("link", { name: "Begin review" }).first().click();
  const { due } = await get("/review?n=1");
  assert.ok(due >= 3);
  for (let n = 1; n <= due; n++) {
    await page.getByText(`${n} / ${due}`).waitFor();
    const { cards } = await get("/review?n=1"), { exercise } = cards[0];
    if (await page.getByRole("button", { name: "Reveal meaning" }).count()) {
      if (n === 1) {
        await press(page, "Reveal meaning");
        await press(page, "Show again");
      } else {
        await page.keyboard.press("Enter");
        await page.getByRole("button", { name: "I knew it" }).and(page.locator(":focus")).waitFor();
        await page.keyboard.press("Enter");
      }
    } else {
      // Looking at the answer counts the card as not remembered; what follows is for practice.
      await press(page, "Show answer");
      await page.getByText(/Our answer|Any of these/).waitFor();
      await press(page, "Try again");
      await solve(page, exercise, byMouse);
      await press(page, "Continue");
    }
  }
  await heading(page, "Done for today");
  await page.getByText(`${due} / ${due}`).waitFor();
  assert.equal((await get("/review?n=1")).due, 0);
  await page.getByRole("link", { name: "Go home" }).click();
  await page.getByText("Nothing due").waitFor();
  assert.deepEqual(errors, []);
  await done();
}

async function widths() {
  const places = ["/", "/learn", "/practice", "/practice/tense.lat.1.s", "/review"];
  const steps = [["A01", 0], ["A03", 5], ["C02", 2], ["C20", 2], ["C24", 0], ["D08", 11], ["D17", 2], ["E04", 6], ["E06", 3], ["E10", 4], ["A01", 17]];
  const looks = [[320, 100], [412, 200], [768, 100], [1024, 100], [1440, 200]], wide = [];
  const go = async (page, place) => {
    await page.evaluate(p => (history.pushState(null, "", p), (window.quietSince = 0), dispatchEvent(new PopStateEvent("popstate"))), place);
    await settle(page);
  };
  for (const [width, zoom] of looks) {
    const { page, errors, done } = await open({ width, zoom, lang: "hi", latin: true });
    const look = async place => {
      const out = await overflow(page);
      if (out.length) wide.push(`${place} at ${width} px, ${zoom}%: ${out.join(", ")}`);
    };
    for (const place of places) {
      await go(page, place);
      for (const closed of await page.locator("main summary").all()) await closed.click();
      const stage = page.locator("main ol [aria-expanded=false]").first();
      if (await stage.count()) await stage.click();
      await look(place);
    }
    for (const [id, at] of steps) {
      await page.evaluate(comeTo, [id, at]);
      await go(page, `/learn/${id}`);
      await look(`${id}, step ${at + 1}`);
    }
    wide.push(...errors);
    await done();
  }
  assert.deepEqual(wide, []);
}
