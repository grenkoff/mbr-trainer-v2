"""Command that imports hand histories and summaries from files and folders."""

from typing import Any, final, override

from django.core.management.base import BaseCommand, CommandParser

from server.common.di import HasContainer


@final
class Command(HasContainer, BaseCommand):
    """Imports .txt and .zip files, walking folders; files kept before are skipped."""

    help = __doc__

    @override
    def add_arguments(self, parser: CommandParser) -> None:
        """Takes the files and folders to import."""
        parser.add_argument('paths', nargs='+')

    @override
    def handle(self, *args: Any, **options: Any) -> None:
        """Imports every file and prints what it added."""
