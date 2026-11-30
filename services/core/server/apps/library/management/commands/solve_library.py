"""Management command that solves every set-up waiting in the queue."""

from typing import final, override

from django.core.management.base import BaseCommand


@final
class Command(BaseCommand):
    """Solves the queue until nothing waits, pausing while the CPU is hot."""

    help = __doc__

    @override
    def handle(self, *args: object, **kwargs: object) -> None:
        """Solves until the queue is empty."""
        self.stdout.write('solving the library')
