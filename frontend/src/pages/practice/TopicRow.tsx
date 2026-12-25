import type { Bi, SkillTopic } from "@/api/shapes";
import { Row } from "@/parts/Rows";
import { fill, useSay } from "@/text/language";
import { capital, iconOf, type Taught } from "./topics";

/** From this strength on a topic counts as learnt, as on the page "Progress". */
const STRONG = 0.8;
const FRESH: Bi = { hi: "नए प्रश्न", en: "New questions" };
const REPEATED: Bi = { hi: "पाठों के प्रश्न", en: "Questions from the lessons" };
const LATER: Bi = { hi: "स्तर {stage}, पाठ {n} में", en: "Comes in stage {stage}, lesson {n}" };

/** A topic, with how well it goes; for one that has not been met, where it is taught. */
export function TopicRow({ topic: { id, title, strength, seen, fresh }, taught }: { topic: SkillTopic; taught?: Taught }) {
  const say = useSay(), good = (strength ?? 0) >= STRONG;
  const questions = say(fresh ? FRESH : REPEATED);
  const more = seen && strength !== null ? `${questions} · ${Math.round(strength * 100)}%` : taught?.lesson.state === "open" ? say(fill(LATER, { stage: taught.stage, n: taught.n })) : questions;
  return <Row icon={seen && good ? "done" : iconOf(id)} tone={seen && good ? "good" : "accent"} title={capital(say(title))} more={more} to={`/practice/${encodeURIComponent(id)}`} />;
}
