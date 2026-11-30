"""Management command that solves the queue of set-ups while the CPU is cool."""

from typing import final, override

from django.core.management.base import BaseCommand

from server.apps.library.logic.cooling import Worker
from server.common.di import HasContainer
from server.common.terminable import terminated


@final
class Command(HasContainer, BaseCommand):
    """Solves queued set-ups until the process receives SIGTERM."""

    help = 'Solves queued set-ups, pausing while the CPU is hot, until SIGTERM.'

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Requeues what a stopped worker left, then solves until SIGTERM."""
        with terminated() as stop:
            self.stdout.write('solving the queue')
            self.resolve(Worker).run(stop)
