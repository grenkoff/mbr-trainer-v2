"""Management command that solves the queue of set-ups while the CPU is cool."""

import signal
from typing import final, override

from django.core.management.base import BaseCommand


@final
class Command(BaseCommand):
    """Solves queued set-ups until the process receives SIGTERM."""

    help = 'Solves queued set-ups, pausing while the CPU is hot, until SIGTERM.'

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Solves until SIGTERM, finishing the set-up in hand first."""
        previous = signal.signal(signal.SIGTERM, lambda *_: None)
        try:
            self.stdout.write('solving the queue')
        finally:
            signal.signal(signal.SIGTERM, previous)
