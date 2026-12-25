/** `/write` opens the piece last worked on, `/write/:id` that piece, `/write?new=1` an empty one (`&kind=letter`), `/write?alone=1` a timed session. */
import { useEffect, useRef, useState } from "react";
import { useLocation, useRoute, useSearch } from "wouter";
import { api, asProblem, type Problem } from "@/api/client";
import type { Piece, RunningSample } from "@/api/shapes";
import { Button, ButtonLink } from "@/parts/Button";
import { Loading, State, Trouble } from "@/parts/States";
import { Page } from "@/shell/Page";
import { useProgram } from "@/shell/program";
import { PIECES, WRITE } from "@/shell/sections";
import { useSay } from "@/text/language";
import { Alone } from "./Alone";
import { Desk } from "./Desk";
import { isKind } from "./kinds";
import { program, Saver, unsaved } from "./saver";
import { browserShelf } from "./shelf";
import { leaving } from "./useDraft";

interface Session { key: number; saver: Saver; restored: boolean; running: RunningSample | null }
const shelf = browserShelf();
let keys = 0;
const begin = (piece: Piece | null, options: { kind?: string | null; running?: RunningSample | null; fresh?: boolean; last?: Piece | null } = {}): Session => {
  const kept = options.fresh ? undefined : unsaved(shelf, piece, options.last ?? piece), kind = options.kind ?? null;
  return { key: ++keys, saver: new Saver(program, shelf, piece, isKind(kind) ? kind : "story", kept), restored: kept !== undefined, running: options.running ?? null };
};
const read = (piece_id: string) => api.get("/pieces/{piece_id}", { path: { piece_id } });

/** While a clock runs, its piece is the only one that opens. */
async function open(id: string | null, search: URLSearchParams): Promise<Session> {
  // The piece that was open closes first, and its last save goes through.
  await new Promise(done => setTimeout(done));
  await leaving.done;
  const { running } = await api.get("/samples/running");
  if (running) return begin(await read(running.piece.id), { running });
  if (search.has("alone")) {
    const started = await api.post("/samples", { body: { title: "", minutes: 15 } });
    return begin(started.piece, { running: started });
  }
  if (id) return begin(await read(id));
  const { continue_piece: last } = await api.get("/home"), piece = last && (await read(last.id));
  if (search.has("new")) return begin(null, { kind: search.get("kind"), fresh: true });
  if (shelf.find(null).length) {
    const session = begin(null, { last: piece });
    if (session.restored) return session;
  }
  return begin(piece);
}

export default function Write() {
  const [, params] = useRoute("/write/:id"), asked = useSearch(), id = params?.id ?? null, [, go] = useLocation();
  const say = useSay(), { there } = useProgram();
  const [session, setSession] = useState<Session | null>(null), [problem, setProblem] = useState<Problem | null>(null), [again, setAgain] = useState(0);
  const now = useRef(session), first = useRef("");
  now.current = session;
  useEffect(() => {
    // The draft on the screen has just got its address, or "Write" was pressed while writing: nothing to open.
    const opened = now.current?.saver.piece?.id;
    if (opened && (id === opened || (!id && !asked))) {
      first.current = "";
      return id ? undefined : go(`/write/${opened}`, { replace: true });
    }
    const place = `${id}?${asked}·${again}`;
    if (first.current === place) return;
    first.current = place;
    setSession(null);
    setProblem(null);
    open(id, new URLSearchParams(asked)).then(s => first.current === place && setSession(s), (e: unknown) => first.current === place && setProblem(asProblem(e)));
  }, [id, asked, again, go]);
  const offline = problem?.code === "offline";
  useEffect(() => {
    if (there && offline) setAgain(n => n + 1);
  }, [there, offline]);

  if (session?.running) return <Alone key={session.key} saver={session.saver} running={session.running} onDone={() => setSession({ ...session, key: ++keys, running: null, restored: false })} />;
  if (session) return <Desk key={session.key} saver={session.saver} restored={session.restored} />;
  return (
    <Page title={WRITE.name}>
      {!problem ? <Loading />
        : problem.code === "piece.not_found" ? (
          <State icon="document" title={{ hi: "यह रचना नहीं मिली", en: "This piece was not found" }} text={{ hi: "हो सकता है वह हटा दी गई हो।", en: "It may have been deleted." }}>
            <Button kind="main" icon="plus" onClick={() => go("/write?new=1")}>{say({ hi: "नई रचना", en: "New piece" })}</Button>
            <ButtonLink to={PIECES.to}>{say(PIECES.name)}</ButtonLink>
          </State>
        ) : (
          <>
            <Trouble problem={problem} onRetry={() => setAgain(again + 1)} />
            {offline && !id && <p><Button kind="quiet" icon="write" onClick={() => setSession(begin(null))}>{say({ hi: "फिर भी नए पन्ने पर लिखें", en: "Write on a new page anyway" })}</Button></p>}
          </>
        )}
    </Page>
  );
}
