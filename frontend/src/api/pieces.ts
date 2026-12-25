import { api, asProblem } from "./client";
import type { NewPiece, Piece } from "./shapes";
import { forget, keep } from "./useGet";

/** After anything that changes a piece: what is on the screen asks again, and the piece itself is known already. */
export function changed(piece: Piece): Piece {
  forget("/pieces", "/trash", "/home");
  keep(`/pieces/${encodeURIComponent(piece.id)}`, piece);
  return piece;
}
/** Starts a piece. What is left out the program fills in: author and place come from the settings. */
export const startPiece = async (what: Pick<NewPiece, "kind"> & Partial<NewPiece>): Promise<Piece> => changed(await api.post("/pieces", { body: what as NewPiece }));

/** Changes a piece as it is now, wherever it was changed last: it is loaded right before, and again when someone was quicker. */
export async function changePiece(id: string, change: (now: Piece) => Piece, tries = 3): Promise<Piece> {
  const now = await api.get("/pieces/{piece_id}", { path: { piece_id: id } });
  try {
    return changed(await api.put("/pieces/{piece_id}", { path: { piece_id: id }, body: change(now) }));
  } catch (e) {
    if (tries > 1 && asProblem(e).code === "piece.changed_elsewhere") return changePiece(id, change, tries - 1);
    throw e;
  }
}
