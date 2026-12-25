/** Beside everything about one piece: the ways to its other pages. */
import { useLocation } from "wouter";
import { api, asProblem } from "@/api/client";
import { changed, changePiece } from "@/api/pieces";
import type { Piece } from "@/api/shapes";
import { forget } from "@/api/useGet";
import { Row, Rows } from "@/parts/Rows";
import { SideCard } from "@/parts/SideCard";
import { useTell } from "@/parts/Toast";
import { count, useSay } from "@/text/language";
import { kindName, placeOf, Title, wordCount } from "./named";
import { wordsIn } from "./words";

export function PieceSide({ piece }: { piece: Piece }) {
  const say = useSay(), { tell } = useTell(), [, go] = useLocation();
  const reopen = () => changePiece(piece.id, now => ({ ...now, status: "draft" })).then(() => tell({ hi: "रचना फिर मसौदा है", en: "The piece is a draft again" }), (e: unknown) => tell(asProblem(e).say, { bad: true }));
  const remove = async () => {
    try {
      await api.delete("/pieces/{piece_id}", { path: { piece_id: piece.id } });
      go("/pieces");
      forget("/pieces", "/trash", "/home");
      tell({ hi: "रचना कूड़ेदान में गई", en: "The piece went to the trash" }, { action: { label: { hi: "वापस लाएँ", en: "Undo" }, run: () => void api.post("/trash/{piece_id}/restore", { path: { piece_id: piece.id } }).then(changed, e => tell(asProblem(e).say, { bad: true })) } });
    } catch (e) {
      tell(asProblem(e).say, { bad: true });
    }
  };
  return (
    <SideCard picture title={<Title of={piece} size="table" />} label={piece.title || say(kindName(piece.kind))}>
      <Rows lines>
        <Row icon="write" title={say(piece.status === "finished" ? { hi: "रचना खोलें", en: "Open piece" } : { hi: "रचना खोलें", en: "Open draft" })} more={`${say(kindName(piece.kind))} · ${say(wordCount(wordsIn(piece.text)))}`} to={`/write/${encodeURIComponent(piece.id)}`} />
        <Row icon="review" title={say({ hi: "पुराने संस्करण", en: "Version history" })} more={say(count(piece.version, { hi: "{n} संस्करण", en: "{n} versions" }, { hi: "1 संस्करण", en: "1 version" }))} to={placeOf(piece.id, "/versions")} />
        <Row icon="download" title={say({ hi: "पूरा करके सहेजें", en: "Finish and preserve" })} more={say({ hi: "3 चरण", en: "3 steps" })} to={placeOf(piece.id, "/preserve")} />
        {piece.status === "finished" && <Row icon="undo" title={say({ hi: "फिर से मसौदा बनाएँ", en: "Make it a draft again" })} more={say({ hi: "अभी पूरी मानी गई है", en: "It is marked as finished" })} onClick={() => void reopen()} />}
        <Row icon="trash" title={say({ hi: "कूड़ेदान में डालें", en: "Move to trash" })} more={say({ hi: "वापस लाई जा सकती है", en: "It can be brought back" })} onClick={() => void remove()} />
      </Rows>
    </SideCard>
  );
}
