"""Management command that solves the queue of set-ups while the CPU is cool."""

import signal
import threading
from typing import final, override

from django.core.management.base import BaseCommand

from server.apps.library.logic.cooling import Worker
from server.common.di import HasContainer


@final
class Command(HasContainer, BaseCommand):
    """Solves queued set-ups until the process receives SIGTERM."""

    help = 'Solves queued set-ups, pausing while the CPU is hot, until SIGTERM.'

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Requeues what a stopped worker left, then solves until SIGTERM."""
        stopped = threading.Event()
        previous = signal.signal(signal.SIGTERM, lambda *_: stopped.set())
        self.stdout.write('solving the queue')
        try:
            self.resolve(Worker).run(stopped)
        finally:
            signal.signal(signal.SIGTERM, previous)
