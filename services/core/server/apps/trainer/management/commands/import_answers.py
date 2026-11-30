"""Command that imports the answers of the old trainer from JSON lines."""

from pathlib import Path
from typing import Any, final, override

from django.core.management.base import BaseCommand, CommandParser
from django.db import transaction

from server.apps.trainer.infra.exported import ExportedAnswers
from server.apps.trainer.logic.usecases.import_answers import ImportAnswers
from server.common.di import HasContainer


@final
class Command(HasContainer, BaseCommand):
    """Imports old answers; those kept before are skipped, all are rated again."""

    help = __doc__

    @override
    def add_arguments(self, parser: CommandParser) -> None:
        """Takes the file of JSON lines exported from the old table of answers."""
        parser.add_argument('path', type=Path)

    @override
    def handle(self, *args: Any, **options: Any) -> None:
        """Imports the answers of the file and prints how many it added."""
        text = options['path'].read_text(encoding='utf-8')
        records = ExportedAnswers(text).records()
        with transaction.atomic():
            imported = self.resolve(ImportAnswers)(records)
        self.stdout.write(str(imported))
