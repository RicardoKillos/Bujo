"""Gestion d'un journal quotidien (Daily Log) du Bullet Journal."""

from datetime import date, datetime
from typing import Dict, List

from .entries import Entry, Event, Note, Task, TaskStatus
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)

class DailyLog:
    """Journal quotidien regroupant les entrées d'une journée précise."""

    def __init__(self, log_date: date) -> None:
        """Initialise un Daily Log pour une date donnée."""
        if isinstance(log_date, datetime) or not isinstance(
            log_date, date
        ):
            raise InvalidDateError("La date du Daily Log est invalide.")
        self._log_date: date = log_date
        self._entries: Dict[str, Entry] = {}
