/** How a form was made, step by step, and the rule behind a step. */
import { useEffect, useState } from "react";
import { api, asProblem, isAborted, type Problem } from "@/api/client";
import type { Derivation, Form, RuleRef, Transformation } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { ButtonLink } from "@/parts/Button";
import { RichText } from "@/parts/RichText";
import { Line, Sanskrit } from "@/parts/Sanskrit";
import { Await, Loading, State, Trouble } from "@/parts/States";
import { useSay } from "@/text/language";
import { ChosenForm } from "./FormView";
import css from "./Made.module.css";
import type { View } from "./useTrail";

const kept = new Map<string, Derivation>();
/** Asks how a form is made; answers stay, so that going back is immediate. */
function useDerivation(id: string, form: Form) {
  const body = { features: form.features, text: form.text.slp1 || form.text.deva }, key = `${id} ${JSON.stringify(body)}`;
  const [state, setState] = useState<{ key: string; problem?: Problem }>({ key: "" });
  const [again, setAgain] = useState(0);
  useEffect(() => {
    if (kept.has(key)) return;
    const stop = new AbortController();
    api.post("/words/{entry_id}/explain", { path: { entry_id: id }, body, signal: stop.signal }).then(
      answer => (kept.set(key, answer), setState({ key })),
      (e: unknown) => void (!isAborted(e) && setState({ key, problem: asProblem(e) })),
    );
    return () => stop.abort();
    // `body` is told by `key`.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, key, again]);
  return { data: kept.get(key), problem: state.key === key ? state.problem : undefined, retry: () => setAgain(n => n + 1) };
}

export function Made({ id, form, tile, go }: { id: string; form: Form; tile?: Transformation; go: (view: View) => void }) {
  const say = useSay(), { data, problem, retry } = useDerivation(id, form);
  if (problem && problem.code !== "form.not_found") return <Trouble problem={problem} onRetry={retry} small />;
  if (!data && !problem) return <Loading />;
  if (!data || !data.steps.length)
    return (
      <>
        <ChosenForm form={form} tile={tile} />
        {tile && <p>{say(tile.explain)}</p>}
        <State small icon="layers" title={{ hi: "इस रूप के चरण अभी नहीं हैं", en: "No steps for this form yet" }} text={{ hi: "इस रूप को बनाने के चरण यहाँ नहीं दिखाए जा सकते।", en: "The steps for this form cannot be shown here." }} />
      </>
    );
  const rules = [...new Map([...(data.form.rules ?? []), ...data.steps.flatMap(s => (s.rule ? [s.rule] : []))].map(r => [r.id, r])).values()];
  return (
    <>
      <p className={css.parts} lang="sa">{data.parts.map(([sa, meaning], i) => <span key={i} title={say(meaning)}>{i > 0 && <span className={css.plus}> + </span>}{sa.deva}</span>)}</p>
      <ul className={css.meanings}>{data.parts.map(([sa, meaning], i) => <li key={i}><Sanskrit of={sa} latin="beside" />: {say(meaning)}</li>)}</ul>
      <p>{say(data.simple)}</p>
      <h3 className={css.title}>{say({ hi: "एक-एक चरण", en: "Step by step" })}</h3>
      <ol className={css.steps}>
        {data.steps.map((step, i) => (
          <li key={i} className={css.step}>
            <span className={css.number} aria-hidden="true">{i + 1}</span>
            <div className={css.stepText}>
              {step.before.slp1 !== step.after.slp1 && <p className={css.change} lang="sa">{step.before.deva} → <strong>{step.after.deva}</strong></p>}
              <p>{say(step.say)}</p>
              {step.rule && <RuleButton rule={step.rule} go={go} />}
            </div>
          </li>
        ))}
      </ol>
      {rules.length > 0 && data.form.rules?.length ? <p className={css.note}>{say({ hi: "नियम दबाकर विस्तार से पढ़ें।", en: "Open a rule to read more about it." })}</p> : null}
    </>
  );
}
function RuleButton({ rule, go }: { rule: RuleRef; go: (view: View) => void }) {
  const say = useSay();
  return <button type="button" className={css.rule} onClick={() => go({ at: "rule", id: rule.id })}>{say({ hi: "नियम देखें", en: "See the rule" })}</button>;
}

export function Rule({ id }: { id: string }) {
  const say = useSay(), rule = useGet("/library/rules/{rule_id}", { path: { rule_id: id } });
  return (
    <Await of={rule} small>
      {card => (
        <>
          <h3 className="heading">{say(card.title)}</h3>
          <RichText text={card.say} />
          {card.detail && <RichText text={card.detail} />}
          {card.examples?.length ? (
            <section className={css.examples}>
              <h4 className={css.title}>{say({ hi: "उदाहरण", en: "Examples" })}</h4>
              {card.examples.map((e, i) => <div key={i}><Line of={e.text} size="form" /><p className={css.note}>{say(e.meaning)}</p></div>)}
            </section>
          ) : null}
          {card.disputed && <><h4 className={css.title}>{say({ hi: "विद्वानों के मत अलग हैं", en: "Scholars differ" })}</h4><RichText text={card.disputed} /></>}
          {card.sutra && <p className={css.sutra}><Sanskrit of={card.sutra} latin="below" /></p>}
          <ButtonLink to={`/library/rules/${encodeURIComponent(card.id)}`} kind="quiet" after="next">{say({ hi: "पुस्तकालय में पूरा नियम", en: "The whole rule in the library" })}</ButtonLink>
        </>
      )}
    </Await>
  );
}
