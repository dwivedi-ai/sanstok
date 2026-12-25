/** Pictures of a page: node tools/shot.mjs /learn out-folder [desktop phone] [light dark] [en hi] [latin] [full] [zoom=200]
    Without a choice it takes desktop and phone, light, English. Prints errors and anything that sticks out sideways. */
import { mkdirSync } from "node:fs";
import { open, overflow, quit } from "./browser.mjs";

const [path, folder, ...words] = process.argv.slice(2);
const has = w => words.includes(w), pick = (all, fallback) => (all.some(has) ? all.filter(has) : fallback);
const zoom = Number(words.find(w => w.startsWith("zoom="))?.slice(5) ?? 100);
mkdirSync(folder, { recursive: true });
const jobs = pick(["desktop", "phone"], ["desktop", "phone"]).flatMap(d => pick(["light", "dark"], ["light"]).flatMap(c => pick(["en", "hi"], ["en"]).map(l => [d, c, l])));
for (const [device, colours, lang] of jobs) {
  const { page, errors, done } = await open({ path, phone: device === "phone", dark: colours === "dark", lang, latin: has("latin"), zoom });
  const file = `${folder}/${path.replace(/\W+/g, "-").replace(/^-|-$/g, "") || "home"}.${device}.${colours}.${lang}.png`;
  await page.screenshot({ path: file, fullPage: has("full") });
  const out = await overflow(page);
  console.log(file, errors.length ? `\n  ERRORS ${[...new Set(errors)].slice(0, 6).join("\n         ")}` : "", out.length ? `\n  STICKS OUT ${out.join("\n             ")}` : "");
  await done();
}
await quit();
