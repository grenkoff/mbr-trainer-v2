"""Management command that solves every set-up waiting in the queue."""

import threading
from typing import final, override

from django.core.management.base import BaseCommand

from server.apps.library.logic.cooling import Drain
from server.common.di import HasContainer


@final
class Command(HasContainer, BaseCommand):
    """Solves the queue until nothing waits, pausing while the CPU is hot."""

    help = __doc__

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Solves until the queue is empty."""
        self.stdout.write('solving the library')
        self.resolve(Drain).run(threading.Event())
        self.stdout.write('nothing waits in the queue')
