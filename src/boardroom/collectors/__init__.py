"""Signal collectors.

Each collector returns labelled sample data when its credentials are missing and
raises CollectorError when they are present but the call fails. A brief for a
board must never show sample numbers as measured ones.
"""


class CollectorError(RuntimeError):
    """A configured source could not be read."""
