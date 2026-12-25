"""Problems the writer should hear about, in both languages.

None of these ever carries the writer's own words. That includes the title and the id, because the
id is made from the title and error messages end up in logs.
"""

from __future__ import annotations

from ..contracts import Bi


class WritingError(Exception):
    def __init__(self, code: str, hi: str, en: str):
        super().__init__(f"{code}: {en}")
        self.code = code
        self.message = Bi(hi=hi, en=en)


class NotFound(WritingError):
    def __init__(self) -> None:
        super().__init__("piece.not_found", "यह रचना नहीं मिली।", "This piece was not found.")


class BadId(WritingError):
    def __init__(self) -> None:
        super().__init__("piece.bad_id", "यह रचना का सही नाम नहीं है।", "This is not a valid piece id.")


class Conflict(WritingError):
    """The piece changed after the caller loaded it. Nothing was overwritten."""

    def __init__(self, kept: bool) -> None:
        super().__init__(
            "piece.changed_elsewhere",
            "यह रचना इस बीच कहीं और बदली गई है, इसलिए कुछ भी मिटाया नहीं गया।"
            + (" आपका यह रूप रचना के फ़ोल्डर में not-merged नाम की फ़ाइल में रखा है।" if kept else ""),
            "This piece was changed somewhere else in the meantime, so nothing was overwritten."
            + (" Your copy is kept in the piece's folder, in a file named not-merged." if kept else ""),
        )


class StorageError(WritingError):
    def __init__(self) -> None:
        super().__init__(
            "storage.failed",
            "फ़ाइल लिखी नहीं जा सकी। हो सकता है डिस्क भरी हो या लिखने की अनुमति न हो। पहले सहेजा हुआ सब सुरक्षित है।",
            "The file could not be written. The disk may be full or read-only. Everything saved earlier is safe.",
        )


class PdfUnavailable(WritingError):
    def __init__(self, message: Bi) -> None:
        super().__init__("pdf.unavailable", message.hi, message.en)
