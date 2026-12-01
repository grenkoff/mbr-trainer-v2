"""Settings of the queue that solves the set-ups of library."""

from server.settings.components import config

SOLVER_PAYOUTS = (4.0, 3.0, 2.0)
SOLVER_BOUNTY = 0.945
SOLVER_HOTTEST = config('SOLVER_HOTTEST', cast=float, default=80.0)
SOLVER_RESUME = config('SOLVER_RESUME', cast=float, default=75.0)
SOLVER_POLL_INTERVAL = config('SOLVER_POLL_INTERVAL', cast=float, default=1.0)
SOLVER_SENSORS = config('SOLVER_SENSORS', default='/sys/class/hwmon')
SOLVER_OUTCOMES = config('SOLVER_OUTCOMES', default='/opt/solver')
