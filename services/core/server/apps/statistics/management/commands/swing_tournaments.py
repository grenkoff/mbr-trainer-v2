"""Management command that computes the swings of the tournaments waiting."""

from typing import final, override

from django.conf import settings
from django.core.management.base import BaseCommand

from server.apps.statistics.logic.usecases.swing_next import SwingNext
from server.common.di import HasContainer
from server.common.outbox.polling import Polling
from server.common.terminable import terminated


@final
class Command(HasContainer, BaseCommand):
    """Computes the swings of the tournaments waiting until SIGTERM."""

    help = 'Computes the swings of the tournaments waiting, until SIGTERM.'

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Computes swings until SIGTERM, then the ones left waiting, and stops."""
        swinging = Polling(self.resolve(SwingNext), settings.STATISTICS_POLL_INTERVAL)
        with terminated() as stop:
            self.stdout.write('swinging the tournaments')
            swinging.run(stop)
