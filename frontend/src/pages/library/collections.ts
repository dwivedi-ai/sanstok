/** What the library holds, and where the program gives it. */
import type { Address, Answer } from "@/api/client";
import type { Bi } from "@/api/shapes";
import { useGet, type Loaded } from "@/api/useGet";
import type { IconName } from "@/parts/Icon";
import * as as from "./entries";
import type { Entry } from "./entries";

export interface Collection {
  key: string;
  name: Bi;
  about: Bi;
  icon: IconName;
  address: Address<"get">;
  read: (answer: unknown) => Entry[];
}
const collection = <P extends Address<"get">>(key: string, icon: IconName, address: P, read: (answer: Answer<P>) => Entry[], name: Bi, about: Bi): Collection => ({
  key, icon, address, name, about, read: answer => read(answer as Answer<P>),
});

export const PASSAGES = collection("passages", "book", "/library/passages", all => all.map(as.passage), { hi: "आदर्श अंश", en: "Model passages" }, { hi: "पढ़ें और उनसे सीखें", en: "Read and learn from them" });
export const SAYINGS = collection("sayings", "save", "/library/sayings", all => all.map(as.saying), { hi: "उक्तियाँ", en: "Sayings" }, { hi: "कब और कैसे कहें", en: "When and how to use them" });
export const MISQUOTES = collection("misquotes", "unknown", "/library/sayings", all => all.filter(s => s.correction).map(as.saying), { hi: "प्रचलित भूलें", en: "Misquotations" }, { hi: "मूल पाठ से मिलाएँ", en: "Check the original" });
export const PATTERNS = collection("patterns", "layers", "/library/patterns", all => all.map(as.pattern), { hi: "वाक्य के ढाँचे", en: "Sentence patterns" }, { hi: "लेखकों से सीखें", en: "Learn from writers" });
export const RULES = collection("rules", "dictionary", "/library/rules", all => all.map(as.rule), { hi: "व्याकरण के नियम", en: "Grammar rules" }, { hi: "उदाहरण सहित", en: "With examples" });
const IDIOMS = collection("idioms", "split", "/library/idioms", all => all.map(as.idiom), { hi: "मुहावरे", en: "Idioms" }, { hi: "जमे हुए प्रयोग और उनके अर्थ", en: "Set phrases and what they mean" });
const MAXIMS = collection("maxims", "bulb", "/library/maxims", all => all.map(as.maxim), { hi: "लोक-न्याय", en: "Maxims" }, { hi: "एक शब्द में पूरी कहानी", en: "A whole story in one word" });
const FIGURES = collection("figures", "write", "/library/figures", all => all.map(as.figure), { hi: "अलंकार", en: "Figures of speech" }, { hi: "बात को असरदार बनाने के ढंग", en: "Ways to give words force" });
const FAULTS = collection("faults", "error", "/library/faults", all => all.map(as.fault), { hi: "शैली के दोष", en: "Faults of style" }, { hi: "कमज़ोर वाक्य और उसका सुधार", en: "A weak sentence and a better one" });
export const STEPS = collection("steps", "done", "/library/checklist", all => all.map(as.step), { hi: "लिखे को सँवारना", en: "Editing steps" }, { hi: "पूरा करने से पहले क्या देखें", en: "What to look at before you finish" });
const FALSE_FRIENDS = collection("false-friends", "swap", "/library/false-friends", as.falseFriends, { hi: "हिन्दी से अलग शब्द", en: "False friends of Hindi" }, { hi: "दिखते एक जैसे, अर्थ अलग", en: "They look alike and mean something else" });

/** As the first page shows them: what one reads, what one leans on while writing. */
export const TO_READ = [PASSAGES, SAYINGS, MISQUOTES, PATTERNS, RULES];
export const TO_WRITE = [IDIOMS, MAXIMS, FIGURES, FAULTS, STEPS, FALSE_FRIENDS];
export const COLLECTIONS = [...TO_READ, ...TO_WRITE];
/** The misquotations are sayings; a search would find them twice. */
export const SEARCHED = COLLECTIONS.filter(c => c !== MISQUOTES);

/** A misquotation is opened as the saying it is; an editing step says everything in its line. */
export const placeOf = (c: Collection, id: string): string => (c === STEPS ? `/library/${c.key}` : `/library/${c === MISQUOTES ? SAYINGS.key : c.key}/${encodeURIComponent(id)}`);

const read = new WeakMap<object, Map<string, Entry[]>>();
/** The same lines for the same answer, made only once. */
function entriesOf(c: Collection, answer: object): Entry[] {
  const known = read.get(answer) ?? new Map<string, Entry[]>();
  read.set(answer, known);
  if (!known.has(c.key)) known.set(c.key, c.read(answer));
  return known.get(c.key)!;
}
export function useEntries(c: Collection, asked = true): Loaded<Entry[]> {
  const loaded = useGet(asked ? c.address : null);
  return { ...loaded, data: loaded.data && entriesOf(c, loaded.data) };
}
