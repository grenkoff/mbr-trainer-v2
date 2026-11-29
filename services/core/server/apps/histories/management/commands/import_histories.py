"""Command that imports hand histories and summaries from files and folders."""

from pathlib import Path
from typing import Any, Final, final, override

from django.core.management.base import BaseCommand, CommandParser

from server.apps.histories.logic.usecases.import_upload import ImportUpload
from server.common.di import HasContainer

_SUFFIXES: Final = frozenset(('.txt', '.zip'))


@final
class Command(HasContainer, BaseCommand):
    """Imports .txt and .zip files, walking folders; files kept before are skipped."""

    help = __doc__

    @override
    def add_arguments(self, parser: CommandParser) -> None:
        """Takes the files and folders to import."""
        parser.add_argument('paths', nargs='+', type=Path)

    @override
    def handle(self, *args: Any, **options: Any) -> None:
        """Imports every file and prints what it added."""
        imported = self.resolve(ImportUpload)
        for path in options['paths']:
            for name, found in self._files(path):
                self.stdout.write(str(imported(name, found.read_bytes())))

    def _files(self, path: Path) -> list[tuple[str, Path]]:
        """Returns the files of a folder by their names inside it, or the file."""
        if not path.is_dir():
            return [(path.name, path)]
        return [
            (found.relative_to(path).as_posix(), found)
            for found in sorted(path.rglob('*'))
            if found.is_file() and found.suffix.lower() in _SUFFIXES
        ]
