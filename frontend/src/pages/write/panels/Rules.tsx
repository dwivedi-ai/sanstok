import { Link } from "wouter";
import { useGet } from "@/api/useGet";
import { useSay } from "@/text/language";

/** Rules by their names, each opening its page in the library. */
export const Rules = ({ ids }: { ids: readonly string[] }) => <ul>{ids.map(id => <li key={id}><RuleLink id={id} /></li>)}</ul>;
function RuleLink({ id }: { id: string }) {
  const say = useSay(), { data } = useGet("/library/rules/{rule_id}", { path: { rule_id: id } });
  return <Link href={`/library/rules/${encodeURIComponent(id)}`}>{data ? say(data.title) : id}</Link>;
}
