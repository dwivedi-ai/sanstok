/** The forms of a word in everyday words: which are shown first, which button a form belongs to, and what a form says. */
import type { Bi, Entry, Features, Form, Table, Transformation } from "@/api/shapes";

const bi = (hi: string, en: string): Bi => ({ hi, en });
type Lakara = NonNullable<Features["lakara"]>;

/** Rows of a noun table: the short label of the row and the job in the sentence. */
export const CASES: Record<number, { short: Bi; job: Bi }> = {
  1: { short: bi("कर्ता", "Subject"), job: bi("कौन, क्या (काम करने वाला)", "who or what does it") },
  2: { short: bi("कर्म", "Object"), job: bi("किसे, क्या (जिस पर काम हो)", "whom or what (the object)") },
  3: { short: bi("से", "With"), job: bi("से, के द्वारा, के साथ", "by, with") },
  4: { short: bi("के लिए", "For"), job: bi("के लिए, को (देना)", "for, to") },
  5: { short: bi("से अलग", "From"), job: bi("से (अलग होना), के कारण", "from, because of") },
  6: { short: bi("का", "Of"), job: bi("का, के, की", "of, ’s") },
  7: { short: bi("में", "In"), job: bi("में, पर", "in, on, at") },
  8: { short: bi("संबोधन", "Call"), job: bi("हे …! (पुकारना)", "O …! (calling)") },
};
export const NUMBERS: Record<number, { short: Bi; many: Bi }> = {
  1: { short: bi("एक", "One"), many: bi("एक", "one") },
  2: { short: bi("दो", "Two"), many: bi("दो", "two") },
  3: { short: bi("अनेक", "Many"), many: bi("दो से अधिक", "more than two") },
};
export const PERSONS: Record<number, Bi> = { 3: bi("वह", "He/she"), 2: bi("तुम", "You"), 1: bi("मैं", "I / we") };
export const GENDERS: Record<string, Bi> = { m: bi("पुंलिंग", "Masculine"), f: bi("स्त्रीलिंग", "Feminine"), n: bi("नपुंसकलिंग", "Neuter"), mfn: bi("तीनों लिंग", "All genders") };
const WHO: Record<number, Record<number, Bi>> = {
  3: { 1: bi("वह", "he, she or it"), 2: bi("वे दोनों", "those two"), 3: bi("वे सब", "they, more than two") },
  2: { 1: bi("तुम (एक)", "you (one)"), 2: bi("तुम दोनों", "you two"), 3: bi("तुम सब", "you all") },
  1: { 1: bi("मैं", "I"), 2: bi("हम दोनों", "we two"), 3: bi("हम सब", "we, more than two") },
};
/** The tenses and moods: the name on a tab, and when it is used. */
export const TIMES: Record<Lakara, { short: Bi; when: Bi }> = {
  lat: { short: bi("वर्तमान", "Present"), when: bi("अभी, रोज़ या हमेशा", "now, or always") },
  lan: { short: bi("भूत", "Past"), when: bi("बीते समय में", "in the past") },
  lrt: { short: bi("भविष्य", "Future"), when: bi("आगे", "in the future") },
  lot: { short: bi("आदेश", "Command"), when: bi("आज्ञा या प्रार्थना", "a command or a request") },
  vidhilin: { short: bi("चाहिए", "Should"), when: bi("चाहिए या हो सकता है", "should or may") },
  lit: { short: bi("पुरानी कथा", "Old stories"), when: bi("बहुत पहले, पुरानी कथाओं में", "long ago, in old stories") },
  lut: { short: bi("दूर का भविष्य", "Distant future"), when: bi("बाद में किसी दिन", "on a later day") },
  lun: { short: bi("साहित्यिक भूत", "Literary past"), when: bi("बीते समय में, साहित्य में", "in the past, in literature") },
  lrn: { short: bi("यदि ऐसा होता", "If it had been"), when: bi("यदि ऐसा होता", "if it had been so") },
  ashirlin: { short: bi("आशीर्वाद", "Blessing"), when: bi("आशीर्वाद", "a blessing") },
};
export const GROUPS: Record<Transformation["group"], Bi> = {
  tense: bi("कब और किस भाव से", "Tenses and moods"),
  voice: bi("जब काम पर ज़ोर हो", "When the action is done to it (passive)"),
  participle: bi("क्रिया से बने विशेषण", "Describing words from the verb"),
  indeclinable: bi("जो नहीं बदलते", "Forms that never change"),
  noun: bi("इससे बनी संज्ञाएँ", "Nouns made from it"),
  derived: bi("इससे बने नए शब्द", "New words made from it"),
  gender: bi("लिंग", "Gender"),
  degree: bi("तुलना", "Comparing"),
  case: bi("वाक्य में काम", "Jobs in a sentence"),
};

/** The four that stand first. Where a word lacks one, the next of its forms takes the place. */
const FIRST: Record<"verb" | "gendered" | "plain", string[]> = {
  verb: ["lat", "lan", "lrt", "lot"],
  gendered: ["masculine", "feminine", "neuter", "plural", "ordinal"],
  plain: ["case_1", "dual", "plural", "case_7"],
};
export function mainTiles(all: readonly Transformation[], entry: Pick<Entry, "verb">): Transformation[] {
  const wanted = FIRST[entry.verb ? "verb" : all.some(t => t.group === "gender" && t.table) ? "gendered" : "plain"];
  const first = wanted.map(id => all.find(t => t.id === id)).filter(t => t !== undefined);
  // The same form under two names, as the masculine and "who, what", would only take up room.
  const others = all.filter(t => !first.some(f => f === t || (f.group !== t.group && f.sample.text.deva === t.sample.text.deva)));
  return [...first, ...others].slice(0, 4);
}
const withoutBrackets = (text: string) => text.replace(/\s*\([^)]*\)/g, "");
const capital = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
/** The short title of a tile. */
export function tileTitle({ id, group, title, sample }: Transformation): Bi {
  const { lakara, number, derived } = sample.features;
  if (group === "tense" && lakara && id === lakara) return TIMES[lakara].short;
  if (id === "case_1" || id === "dual" || id === "plural") return NUMBERS[number ?? 1]!.short;
  if (group === "case" || (group === "tense" && !derived && !lakara)) return bi(withoutBrackets(title.hi), capital(withoutBrackets(title.en)));
  return bi(title.hi, capital(title.en));
}

const SAME: (keyof Features)[] = ["case", "number", "person", "lakara", "krt", "derived", "degree"];
/** The same box of the same table. The reader leaves out what a form does not show, such as the gender of मया. */
export function sameForm(a: Form, b: Form): boolean {
  const x = a.features, y = b.features;
  const agrees = (name: keyof Features) => !x[name] || !y[name] || x[name] === y[name];
  return a.text.deva === b.text.deva && SAME.every(n => (x[n] || null) === (y[n] || null)) && agrees("gender") && agrees("voice") && agrees("pada");
}
/** The button a form belongs to: गच्छामि to "present", कमलैः to "by, with" or, among the first four, to none. */
export function tileOf(tiles: readonly Transformation[], form: Form | null | undefined): Transformation | undefined {
  if (!form) return undefined;
  const f = form.features;
  const tests: ((t: Transformation, s: Features) => boolean)[] = [
    t => sameForm(t.sample, form),
    (t, s) => !!f.lakara && !!t.table && s.lakara === f.lakara && (s.voice || "active") === (f.voice || "active") && s.pada === f.pada && s.derived === f.derived,
    (_, s) => !!f.krt && s.krt === f.krt && s.derived === f.derived,
    (t, s) => !f.lakara && !f.krt && t.group === "case" && t.id.startsWith("case_") && s.case === f.case && s.number === f.number && (!f.gender || s.gender === f.gender || !s.gender),
    (t, s) => !f.lakara && !f.krt && t.group === "case" && !t.id.startsWith("case_") && s.number === f.number && (!f.gender || s.gender === f.gender || !s.gender),
    (t, s) => !f.lakara && !f.krt && t.group === "gender" && !!t.table && s.gender === f.gender,
  ];
  for (const test of tests) {
    const found = tiles.find(t => test(t, t.sample.features));
    if (found) return found;
  }
  return undefined;
}

/** One line that says what a form tells, without grammar terms: "वह · अभी, रोज़ या हमेशा". */
export function inPlainWords(form: Form | null, tile?: Transformation): Bi {
  if (!form) return bi("यह मूल रूप है। वाक्य में रखने के लिए नीचे से कोई रूप चुनें।", "This is the basic form. Pick a form below to use it in a sentence.");
  const f = form.features, parts: Bi[] = [];
  const special = tile && (f.krt || f.derived || f.degree || !["tense", "case", "gender"].includes(tile.group) || tile.id === "prohibition");
  if (f.pos === "ind" && !f.krt && (!tile || tile.id === "unchanging")) return bi("यह शब्द कभी नहीं बदलता।", "This word never changes.");
  if (f.lakara && f.person && f.number) parts.push(WHO[f.person]![f.number]!);
  if (special) parts.push(tile.title);
  else if (f.lakara) parts.push(TIMES[f.lakara].when);
  if (f.case && f.number) parts.push(NUMBERS[f.number]!.many, CASES[f.case]!.job);
  return bi(parts.map(p => p.hi).join(" · "), capital(parts.map(p => p.en).join(" · ")));
}

export interface Tab { id: string; title: Bi }
/** The tables beside this one: the other tenses of a verb, the other genders of an adjective. */
export function tabsOf(table: string, all: readonly Transformation[], genders: readonly string[] = []): Tab[] {
  const [, made = "", gender] = /^(?:(.+)\.)?([mfn])$/.exec(table) ?? [];
  if (gender) {
    const tile = made ? all.find(t => t.table?.slice(0, -1) === `${made}.`) : undefined;
    const those = !made ? genders : tile?.sample.features.pos === "adj" && tile.sample.features.krt ? ["m", "f", "n"] : [gender];
    return those.map(g => ({ id: made ? `${made}.${g}` : g, title: GENDERS[g]! }));
  }
  const [, start, , rest] = /^(.*?)([a-z]+)\.([PA]\.\w+)$/.exec(table) ?? [];
  if (rest === undefined) return [];
  const tabs: Tab[] = [];
  for (const { table: id, sample } of all) {
    const [, itsStart, , itsRest] = /^(.*?)([a-z]+)\.([PA]\.\w+)$/.exec(id ?? "") ?? [];
    if (id && itsStart === start && itsRest === rest && sample.features.lakara && !tabs.some(t => t.id === id)) tabs.push({ id, title: TIMES[sample.features.lakara].short });
  }
  return tabs;
}
/** The same tense with the other set of endings: करोति and कुरुते. */
export function otherEndings(table: string, all: readonly Transformation[]): string | undefined {
  const other = table.replace(/\.([PA])\.active$/, (_, pada: string) => `.${pada === "P" ? "A" : "P"}.active`);
  return other !== table && all.some(t => t.table === other) ? other : undefined;
}

/** The boxes of a table in one row, for looking through. */
export const formsOf = (table: Table): Form[] => table.cells.flatMap(row => row.flatMap(cell => cell.forms));
/** What is chosen when a table opens: the form that was chosen before, else the one for the same person, case and number, else the first. */
export function startIn(table: Table, form: Form | undefined): Form | undefined {
  const all = formsOf(table);
  if (!form) return all[0];
  const f = form.features;
  return all.find(x => sameForm(x, form)) ?? all.find(({ features: x }) => (x.person || null) === (f.person || null) && (x.case || null) === (f.case || null) && x.number === f.number) ?? all[0];
}
/** The table as plain text, a row to a line, for pasting into a document. */
export function tableText(table: Table, say: (text: Bi) => string, rowName: (row: number) => string): string {
  const lines = table.cells.map((row, r) => [rowName(r), ...row.map(cell => cell.forms.map(f => f.text.deva).join(" / ") || "—")].join("\t"));
  return [["", ...table.columns.map(say)].join("\t"), ...lines].join("\n");
}
