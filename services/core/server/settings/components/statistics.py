"""Settings of the worker that computes the swings of the tournaments."""

from server.settings.components import config

STATISTICS_POLL_INTERVAL = config('STATISTICS_POLL_INTERVAL', cast=float, default=1.0)
