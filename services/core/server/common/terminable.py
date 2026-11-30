"""Stop that comes once the process receives SIGTERM."""

import contextlib
import signal
import threading
from collections.abc import Generator

from server.common.outbox.polling import Stop


@contextlib.contextmanager
def terminated() -> Generator[Stop]:
    """Yields a stop that comes on SIGTERM, then puts the former handler back."""
    stopped = threading.Event()
    previous = signal.signal(signal.SIGTERM, lambda *_: stopped.set())
    try:
        yield stopped
    finally:
        signal.signal(signal.SIGTERM, previous)
