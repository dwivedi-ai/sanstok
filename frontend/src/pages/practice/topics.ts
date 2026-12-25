/** The topics one can practise, sorted for a person who does not know their names yet. */
import type { Bi, Course, LessonCard, SkillTopic } from "@/api/shapes";
import type { IconName } from "@/parts/Icon";

export interface Taught { stage: string; n: number; lesson: LessonCard }
/** The first lesson that has each topic. */
export function lessonOf(course: Course | undefined): Map<string, Taught> {
  const out = new Map<string, Taught>();
  for (const { id: stage, lessons } of course?.stages ?? [])
    lessons.forEach((lesson, i) => lesson.skills.forEach(skill => out.has(skill) || out.set(skill, { stage, n: i + 1, lesson })));
  return out;
}
/** Names of topics begin with a small letter in English, for use inside a sentence. */
export const capital = (text: string): string => text.charAt(0).toUpperCase() + text.slice(1);
const known = (t: SkillTopic, taught: Map<string, Taught>) => t.seen > 0 || taught.get(t.id)?.lesson.state === "done";

/** What helps most now: topics met already, the weakest first; for someone at the beginning, those of the next lesson. */
export function suggested(topics: readonly SkillTopic[], taught: Map<string, Taught>, n: number): SkillTopic[] {
  const met = topics.filter(t => known(t, taught)).sort((a, b) => (a.strength ?? 0) - (b.strength ?? 0));
  const next = topics.filter(t => !met.includes(t) && taught.get(t.id)?.lesson.state === "next");
  const first = [...met, ...next, ...topics.filter(t => !met.includes(t) && !next.includes(t))];
  return [...first.filter(t => t.fresh), ...first.filter(t => !t.fresh)].slice(0, n);
}

export interface Group { name: Bi; icon: IconName; heads: string[] }
/** By what comes before the first dot of a topic's id. */
export const GROUPS: Group[] = [
  { name: { hi: "अक्षर", en: "Letters" }, icon: "write", heads: ["script"] },
  { name: { hi: "क्रिया के रूप", en: "Verb forms" }, icon: "layers", heads: ["tense", "verb", "voice", "krt"] },
  { name: { hi: "नाम और सर्वनाम के रूप", en: "Forms of names, things and “I, you, he”" }, icon: "split", heads: ["case", "stem", "pron", "number", "degree"] },
  { name: { hi: "शब्दों का मेल", en: "Words that go together" }, icon: "swap", heads: ["agree", "govern", "use"] },
  { name: { hi: "हिन्दी से फ़र्क", en: "Where Hindi differs" }, icon: "globe", heads: ["hindi"] },
  { name: { hi: "वाक्य", en: "Sentences" }, icon: "book", heads: ["syntax"] },
  { name: { hi: "गिनती और समय", en: "Numbers and time" }, icon: "timer", heads: ["num", "time"] },
  { name: { hi: "शब्दों को जोड़कर लिखना", en: "Joining words in writing" }, icon: "plus", heads: ["sandhi"] },
  { name: { hi: "नए शब्द बनाना", en: "Making new words" }, icon: "dictionary", heads: ["compound", "derive", "vocab"] },
  { name: { hi: "लेख और कविता", en: "Prose and verse" }, icon: "document", heads: ["write", "style", "figure", "metre"] },
];
const OTHER: Omit<Group, "heads"> = { name: { hi: "और विषय", en: "More topics" }, icon: "dots" };
const head = (id: string) => id.split(".")[0]!;
/** The picture for a topic is that of its group. */
export const iconOf = (id: string): IconName => GROUPS.find(g => g.heads.includes(head(id)))?.icon ?? "layers";

/** All topics in their groups, each group in the order of the course. A topic of a kind not known here stands in the last group. */
export function grouped(topics: readonly SkillTopic[], taught: Map<string, Taught>): { name: Bi; icon: IconName; topics: SkillTopic[] }[] {
  const place = (t: SkillTopic) => { const at = taught.get(t.id); return at ? `${at.stage}${String(at.n).padStart(3, "0")}` : "~"; };
  const inOrder = [...topics].sort((a, b) => (place(a) < place(b) ? -1 : place(a) > place(b) ? 1 : 0));
  const names = new Set(GROUPS.flatMap(g => g.heads));
  return [
    ...GROUPS.map(({ name, icon, heads }) => ({ name, icon, topics: inOrder.filter(t => heads.includes(head(t.id))) })),
    { ...OTHER, topics: inOrder.filter(t => !names.has(head(t.id))) },
  ].filter(g => g.topics.length);
}
/** Finds a topic by a word of its name in either language, or by the Sanskrit in it. */
export function search(topics: readonly SkillTopic[], text: string): SkillTopic[] {
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  return topics.filter(t => words.every(w => `${t.title.hi} ${t.title.en}`.toLowerCase().includes(w)));
}
