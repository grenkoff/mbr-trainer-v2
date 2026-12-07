"""Settings of the workers that compute the swings and the charts of tournaments."""

from server.settings.components import config

STATISTICS_POLL_INTERVAL = config('STATISTICS_POLL_INTERVAL', cast=float, default=1.0)
STATISTICS_CHART_THREADS = config('STATISTICS_CHART_THREADS', cast=int, default=4)
