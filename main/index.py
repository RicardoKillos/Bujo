"""Indexation et recherche rapide des entrées du Bullet Journal."""

from datetime import date, datetime
from typing import Dict, List, Set

from .entries import Entry, Task, Event, Note
from .exeptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
    InvalidDateError,
)


class Index:
    """Permet de rechercher rapidement les entrées du journal."""

    def __init__(self):
        """Initialise un index vide."""

        self._entries: Dict[str, Entry] = {}
        self._by_date: Dict[date, Set[str]] = {}
        self._by_type: Dict[str, Set[str]] = {}
        self._by_signifier: Dict[str, Set[str]] = {}

    @property
    def entries(self) -> List[Entry]:
        """Retourne toutes les entrées indexées."""
        return list(self._entries.values())

    @property
    def count(self) -> int:
        """Retourne le nombre d'entrées indexées."""
        return len(self._entries)

    @property
    def is_empty(self) -> bool:
        """Indique si l'index est vide."""
        return len(self._entries) == 0
