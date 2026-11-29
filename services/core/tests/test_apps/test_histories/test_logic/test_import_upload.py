"""Tests of the import of uploaded hand histories and summaries."""

import hashlib
import io
import zipfile
from typing import final

import attrs

from server.apps.histories.logic.batch import Batch, ImportReport
from server.apps.histories.logic.usecases.import_upload import ImportUpload
from tests.test_apps.test_histories.samples import HISTORY_FILE, SUMMARY


@final
@attrs.define(slots=True)
class _Kept:
    """Histories that remember the batches given to them."""

    digests: frozenset[str] = frozenset()
    batches: list[Batch] = attrs.Factory(list)

    def uploaded(self, digest: str) -> bool:
        """Tells whether the digest is one of the uploaded ones."""
        return digest in self.digests

    def keep(self, batch: Batch) -> ImportReport:
        """Remembers the batch and reports its name."""
        self.batches.append(batch)
        return ImportReport(name=batch.name)


def _zipped(files: dict[str, bytes]) -> bytes:
    """Returns a zip archive of the files."""
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, 'w') as packed:
        for name, content in files.items():
            packed.writestr(name, content)
    return archive.getvalue()


def test_upload_of_a_nested_zip_keeps_hands_summaries_and_set_ups() -> None:
    kept = _Kept()
    inner = _zipped({'hands.txt': HISTORY_FILE.encode()})
    upload = _zipped({'inner.zip': inner, 'summary.txt': SUMMARY.encode()})

    ImportUpload(kept)('week.zip', upload)

    batch = kept.batches[0]
    assert (batch.name, batch.files) == ('week.zip', 2)
    assert [kept.hand.number for kept in batch.hands] == [
        'BR1000000001',
        'BR1000000002',
        'RC1000000004',
    ]
    assert batch.hands[2].raw.startswith('Poker Hand #RC1000000004')
    assert [summary.place for summary in batch.summaries] == [2]
    assert [setup.hand for setup in batch.setups] == ['BR1000000001', 'BR1000000002']


def test_files_other_than_text_are_left_out() -> None:
    kept = _Kept()

    ImportUpload(kept)('notes.zip', _zipped({'a.png': b'png', 'b.txt': b'hello'}))

    batch = kept.batches[0]
    assert (batch.files, batch.hands, batch.summaries) == (1, (), ())


def test_file_uploaded_before_is_a_duplicate() -> None:
    content = SUMMARY.encode()
    kept = _Kept(frozenset((hashlib.sha256(content).hexdigest(),)))

    report = ImportUpload(kept)('summary.txt', content)

    assert report == ImportReport(name='summary.txt', duplicate=True)
    assert not kept.batches
