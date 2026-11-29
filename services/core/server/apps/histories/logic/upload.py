"""Files a player uploads: hand histories, summaries and zips of them."""

import hashlib
import io
import itertools
import zipfile
from pathlib import PurePath
from typing import Final, final

import attrs

from server.apps.histories.logic.batch import Batch
from server.apps.histories.logic.contents import (
    FinalTables,
    HistoryText,
    SummaryTexts,
)
from server.apps.histories.logic.summary_text import BOM

_HAND_START: Final = 'Poker Hand #'


@final
@attrs.define(slots=True, frozen=True)
class Upload:
    """File a player uploads, a text or a zip of texts and other zips."""

    _name: str
    _raw: bytes

    def digest(self) -> str:
        """Returns the SHA-256 digest of the file."""
        return hashlib.sha256(self._raw).hexdigest()

    def texts(self) -> tuple[tuple[str, str], ...]:
        """Returns the name and text of every .txt file in it, zips opened."""
        if zipfile.is_zipfile(io.BytesIO(self._raw)):
            with zipfile.ZipFile(io.BytesIO(self._raw)) as archive:
                inner = (
                    Upload(f'{self._name}/{entry.filename}', archive.read(entry))
                    for entry in archive.infolist()
                    if not entry.is_dir()
                )
                return tuple(
                    itertools.chain.from_iterable(upload.texts() for upload in inner),
                )
        if PurePath(self._name).suffix.lower() == '.txt':
            return ((self._name, self._raw.decode('utf-8-sig', errors='replace')),)
        return ()

    def batch(self) -> Batch:
        """Returns everything the file brings, read from its texts."""
        texts = self._stripped()
        histories = [text for text in texts if text.startswith(_HAND_START)]
        hands = tuple(
            itertools.chain.from_iterable(
                HistoryText(text).hands() for text in histories
            ),
        )
        return Batch(
            name=self._name,
            digest=self.digest(),
            files=len(texts),
            hands=hands,
            summaries=SummaryTexts(
                tuple(text for text in texts if text not in histories),
            ).summaries(),
            setups=FinalTables(hands).setups(),
        )

    def _stripped(self) -> list[str]:
        """Returns the texts without the mark of their encoding and blank lines."""
        texts = (text for _, text in self.texts())
        return [text.lstrip(BOM).lstrip() for text in texts]
