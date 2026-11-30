"""Management command that computes the swings of the tournaments waiting."""

import signal
from typing import final, override

from django.core.management.base import BaseCommand

from server.common.di import HasContainer


@final
class Command(HasContainer, BaseCommand):
    """Computes the swings of the tournaments waiting until SIGTERM."""

    help = 'Computes the swings of the tournaments waiting, until SIGTERM.'

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Computes swings until SIGTERM."""
        previous = signal.signal(signal.SIGTERM, signal.SIG_IGN)
        self.stdout.write('swinging the tournaments')
        signal.signal(signal.SIGTERM, previous)
