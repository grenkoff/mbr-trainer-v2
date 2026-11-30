"""Output of a command that asks the process to stop."""

import io
import os
import signal
from typing import final, override


@final
class Terminating(io.StringIO):
    """Command output that sends SIGTERM to the process on the first write."""

    @override
    def write(self, text: str) -> int:
        """Keeps the text and asks the process to stop."""
        os.kill(os.getpid(), signal.SIGTERM)
        return super().write(text)
