"""My writing: pieces, their history, the trash, timed pieces, templates, and the package that lasts."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Annotated, Literal

from fastapi import Query

from ...contracts import Bi, Model, Piece, PieceKind
from ...writing import Licence, Sample, Template, Version
from .. import alone, places
from ..errors import ApiError, invalid, not_found
from ..parts import language, part
from ..pieces import ORDER, card, fits, readiness, trash
from ..settings import load
from ..shapes import EndSample, Exported, ExportRequest, FinishRequest, NewPiece, NewSample, PieceCard, Preview, Readiness
from . import router

api = router("writing")
writing, document, page = part("writing"), part("writing.document"), part("writing.page")


class ReadinessPage(Model):
    """The guided page "finish and preserve"."""
    lines: list[Readiness]
    cautions: list[Bi]                             # think of this before giving a copy away
    without_pdf: Bi | None                         # why no PDF can be made here
    folder: str                                    # where the package will go unless another folder is chosen


class PackageCard(Model):
    """A package made earlier, compared with its own fingerprints."""
    folder: str
    damaged: list[str]                             # names of files that changed or are gone; empty when all is well


class RunningSample(Model):
    """A timed piece whose clock is running."""
    sample: Sample
    piece: Piece
    seconds_left: int


class SampleNow(Model):
    running: RunningSample | None


# ------------------------------------------------------------------ pieces

@api.get("/pieces")
def list_pieces(kind: PieceKind | None = None, status: Literal["draft", "finished"] | None = None, q: Annotated[str, Query(max_length=200)] = "",
                sort: Literal["updated", "created", "title"] = "updated") -> list[PieceCard]:
    """All pieces in short. `q` is searched in the text, the title, the translations and the notes about it."""
    key, falling = ORDER[sort]
    found = [p for p in writing.list_pieces(kind) if status in (None, p.status) and fits(p, q)]
    return [card(p) for p in sorted(found, key=key, reverse=falling)]


@api.post("/pieces", status_code=201)
def create_piece(new: NewPiece) -> Piece:
    """Start a piece. Author and place come from the settings when they are left out. Timed pieces start at /samples."""
    if new.kind == "sample":
        raise invalid("piece.use_samples", "समय वाली रचना /samples से शुरू होती है।", "A timed piece starts at /samples.", ["kind"])
    settings = load()
    given = new.model_dump() | {"author": new.author or settings.author, "place": new.place or settings.place}
    return writing.create(given.pop("kind"), given.pop("title"), **given)


@api.get("/pieces/{piece_id}")
def get_piece(piece_id: str) -> Piece:
    """The piece as it is now. Keep `version`: saving needs it."""
    return writing.get(piece_id)


@api.put("/pieces/{piece_id}")
def save_piece(piece_id: str, piece: Piece) -> Piece:
    """Save. Send the whole piece back with the `version` that was loaded; the answer has the new one. If the piece changed somewhere
    else in the meantime, the answer is 409, nothing is overwritten, and the text that was sent is kept in the piece's folder."""
    if piece.id != piece_id:
        raise invalid("piece.other_id", "पते में और रचना में नाम अलग-अलग हैं।", "The id in the address and in the piece differ.", ["id"])
    return writing.save(piece)


@api.delete("/pieces/{piece_id}")
def delete_piece(piece_id: str) -> list[PieceCard]:
    """Move the piece with its whole history to the trash. The answer is what is in the trash now."""
    writing.delete(piece_id)
    return [card(p, "trash") for p in trash()]


@api.get("/trash")
def list_trash() -> list[PieceCard]:
    """Pieces that were deleted. The program never empties the trash by itself."""
    return [card(p, "trash") for p in trash()]


@api.post("/trash/{piece_id}/restore")
def restore_deleted(piece_id: str) -> Piece:
    """Take a piece back out of the trash."""
    return writing.undo_delete(piece_id)


@api.get("/pieces/{piece_id}/versions")
def list_versions(piece_id: str) -> list[Version]:
    """Every version ever saved, newest first."""
    return writing.history(piece_id)


@api.get("/pieces/{piece_id}/versions/{version}")
def get_version(piece_id: str, version: int) -> Piece:
    """The piece as it was in an earlier version."""
    return writing.get(piece_id, version)


@api.post("/pieces/{piece_id}/versions/{version}/restore")
def restore_version(piece_id: str, version: int) -> Piece:
    """Bring an earlier version back as a new one. Nothing in between is lost."""
    return writing.restore(piece_id, version)


# ------------------------------------------------------------------ finish and preserve

@api.get("/pieces/{piece_id}/readiness")
def piece_readiness(piece_id: str) -> ReadinessPage:
    """What is filled in and what is still missing, and why each line matters to a later reader."""
    piece = writing.get(piece_id)
    return ReadinessPage(lines=readiness(piece), cautions=writing.cautions(piece), without_pdf=writing.pdf_problem(), folder=str(places.export_folder("")))


@api.get("/pieces/{piece_id}/preview")
@language("writing", better_with=("reader",))
def preview_piece(piece_id: str) -> Preview:
    """The page as it will stand in the package. Show it in a frame with an empty `sandbox` attribute."""
    made = document.build(writing.get(piece_id))
    return Preview(html=page.render(made), left_out=made.left_out)


@api.post("/pieces/{piece_id}/finish")
def finish_piece(piece_id: str, asked: FinishRequest) -> Piece:
    """Mark the piece as finished, with the licence the writer chose. It can still be edited afterwards."""
    if asked.licence is not None:
        if asked.licence and asked.licence not in {x.id for x in writing.licences()}:
            raise invalid("licence.unknown", "यह लाइसेंस सूची में नहीं है।", "This licence is not on the list.", ["licence"])
        piece = writing.get(piece_id)
        writing.save(piece.model_copy(update={"licence": asked.licence}))
    return writing.finish(piece_id)


@api.post("/pieces/{piece_id}/export")
@language("writing", better_with=("reader",))
def export_piece(piece_id: str, asked: ExportRequest) -> Exported:
    """Make the lasting package. It goes to `packages` in the person's folder unless another folder of theirs is named. An earlier
    package is never overwritten."""
    if not writing.get(piece_id).text.strip():
        raise invalid("piece.empty", "अभी इसमें कुछ लिखा नहीं गया है।", "Nothing has been written in it yet.")
    made = writing.export(piece_id, places.export_folder(asked.folder))
    names = sorted(p.name for p in made.iterdir())
    without = None if any(n.endswith(".pdf") for n in names) else writing.pdf_problem() or Bi(
        hi="PDF नहीं बन सका। बाकी सभी फ़ाइलें ठीक हैं।", en="The PDF could not be made. All the other files are fine.")
    return Exported(folder=str(made), files=names, damaged=writing.check_package(made), without_pdf=without, keep_copies=writing.KEEP_COPIES)


@api.get("/packages")
def check_packages() -> list[PackageCard]:
    """The packages in the usual place, each compared with its fingerprints: the check to repeat twice a year."""
    folder = places.packages_dir()
    if not folder.is_dir():
        return []
    return [PackageCard(folder=str(p), damaged=writing.check_package(p)) for p in sorted(folder.iterdir()) if p.is_dir() and not p.name.startswith(".")]


@api.get("/licences")
def list_licences() -> list[Licence]:
    """Licences to choose from, with what each allows. The program never chooses. An open licence cannot be taken back."""
    return writing.licences()


@api.get("/templates")
def list_templates() -> list[Template]:
    """A guide for each kind of piece: its parts, questions that help fill them, and model lines from old and new letters and texts."""
    return writing.templates()


@api.get("/templates/{kind}")
def get_template(kind: PieceKind) -> Template:
    found = writing.template(kind)
    if found is None:
        raise not_found("template", "इसके लिए कोई नमूना नहीं है।", "There is no template for this.")
    return found


# ------------------------------------------------------------------ alone: timed pieces

def _running(sample: Sample) -> RunningSample:
    left = datetime.fromisoformat(sample.started) + timedelta(minutes=sample.minutes) - datetime.now().astimezone()
    return RunningSample(sample=sample, piece=writing.get(sample.piece_id), seconds_left=max(0, round(left.total_seconds())))


@api.post("/samples", status_code=201)
def start_sample(new: NewSample) -> RunningSample:
    """Start writing alone. Save with PUT /pieces/{id} as usual. Until the time is up or it is ended, every kind of help answers 423."""
    if writing.running_sample():
        raise ApiError(409, "sample.running", "एक समयबद्ध रचना पहले से चल रही है।", "A timed piece is already running.")
    piece = writing.start_sample(new.title, new.minutes)
    return _running(writing.get_sample(piece.id))


@api.get("/samples/running")
def running_sample() -> SampleNow:
    """The timed piece whose clock is running, if any: for a page that was closed and opened again."""
    found = writing.running_sample()
    return SampleNow(running=_running(found) if found else None)


@api.post("/samples/{piece_id}/end")
@language("writing", better_with=("checker",))
def end_sample(piece_id: str, asked: EndSample) -> Sample:
    """Stop the clock, with the last text if it is not saved yet. The checker marks the piece at once; if it cannot, `accuracy` stays
    empty and is filled in later."""
    return alone.end(piece_id, asked.text)


@api.get("/samples")
@language("writing", better_with=("checker",))
def list_samples() -> list[Sample]:
    """Every timed piece, oldest first: words per minute, accuracy and range over time."""
    return alone.all_samples()
