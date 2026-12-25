/** Everything one can practise: what helps most now, then all topics in groups. */
import { useMemo, useState } from "react";
import type { Course, SkillTopic } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Icon } from "@/parts/Icon";
import { Rows } from "@/parts/Rows";
import { Search } from "@/parts/Search";
import { SideCard } from "@/parts/SideCard";
import { Await, State } from "@/parts/States";
import { Page } from "@/shell/Page";
import { LEARN } from "@/shell/sections";
import { count, useSay } from "@/text/language";
import css from "./Practice.module.css";
import { TopicRow } from "./TopicRow";
import { grouped, lessonOf, search, suggested } from "./topics";

export function Topics() {
  const say = useSay(), topics = useGet("/drills/topics"), course = useGet("/lessons");
  return (
    <Page title={LEARN.name} back="/learn">
      <h1 className={`display ${css.title}`}>{say({ hi: "अतिरिक्त अभ्यास", en: "Extra practice" })}</h1>
      <Await of={topics}>{all => (course.data || course.problem) && <All topics={all} course={course.data} />}</Await>
    </Page>
  );
}

const TOPICS = [{ hi: "{n} विषय", en: "{n} topics" }, { hi: "1 विषय", en: "1 topic" }] as const;
function All({ topics, course }: { topics: SkillTopic[]; course: Course | undefined }) {
  const say = useSay(), [text, setText] = useState("");
  const taught = useMemo(() => lessonOf(course), [course]), groups = useMemo(() => grouped(topics, taught), [topics, taught]);
  const found = text.trim() ? search(topics, text) : null;
  const rows = (some: SkillTopic[]) => <Rows>{some.map(t => <TopicRow key={t.id} topic={t} taught={taught.get(t.id)} />)}</Rows>;
  return (
    <div className="columns">
      <section className={`card ${css.all}`} aria-label={say({ hi: "सारे विषय", en: "All topics" })}>
        <Search label={{ hi: "विषय खोजें", en: "Find a topic" }} value={text} onType={setText} />
        <p className="sr-only" role="status">{found && say(count(found.length, ...TOPICS))}</p>
        {found ? (found.length ? rows(found) : <State small icon="search" title={{ hi: "ऐसा कोई विषय नहीं मिला", en: "No such topic" }} text={{ hi: "कोई छोटा शब्द आज़माएँ।", en: "Try a shorter word." }} />) : (
          <div className={css.groups}>
            {groups.map(g => (
              <details key={g.name.en} className={css.group}>
                <summary>
                  <span className={css.icon}><Icon name={g.icon} /></span>
                  <span className={css.name}>{say(g.name)}<span className={css.more}>{say(count(g.topics.length, ...TOPICS))}</span></span>
                  <Icon name="down" size={24} className={css.angle} />
                </summary>
                {rows(g.topics)}
              </details>
            ))}
          </div>
        )}
      </section>
      <div className={css.now}>
        <SideCard title={say({ hi: "अभी के लिए", en: "Good to do now" })} picture>
          <Rows lines>{suggested(topics, taught, 3).map(t => <TopicRow key={t.id} topic={t} taught={taught.get(t.id)} />)}</Rows>
        </SideCard>
      </div>
    </div>
  );
}
