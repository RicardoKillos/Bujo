"""Indexation et recherche rapide des entrées du Bullet Journal."""

from datetime import date, datetime
from typing import Dict, List, Set, Type

from .entries import Entry, Signifier
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidSignifierError,
)


class Index:
    """Permet de rechercher rapidement les entrées du journal."""

    def __init__(self) -> None:
        """Initialise un index vide."""
        self._entries: Dict[str, Entry] = {}
        self._by_date: Dict[date, Set[str]] = {}
        self._by_type: Dict[Type[Entry], Set[str]] = {}
        self._by_signifier: Dict[Signifier, Set[str]] = {}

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

    def add_entry(self, entry: Entry) -> None:
        """Ajoute une entrée dans l'index."""
        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError(
                "L'objet indexé doit être une entrée valide."
            )
        if entry.id in self._entries:
            raise EntryAlreadyExistsError(
                "Cette entrée est déjà présente dans l'index."
            )
        self._entries[entry.id] = entry
        self._by_date.setdefault(entry.log_date, set()).add(entry.id)
        self._by_type.setdefault(type(entry), set()).add(entry.id)
        if entry.signifier is not None:
            self._by_signifier.setdefault(entry.signifier, set()).add(
                entry.id
            )

    def remove_entry(self, entry_id: str) -> None:
        """Supprime une entrée de l'index."""
        if not isinstance(entry_id, str) or entry_id not in self._entries:
            raise EntryNotFoundError(
                f"Aucune entrée indexée avec l'identifiant : {entry_id}"
            )
        entry = self._entries.pop(entry_id)
        if entry.log_date in self._by_date:
            self._by_date[entry.log_date].discard(entry_id)
            if not self._by_date[entry.log_date]:
                del self._by_date[entry.log_date]
        entry_type = type(entry)
        if entry_type in self._by_type:
            self._by_type[entry_type].discard(entry_id)
            if not self._by_type[entry_type]:
                del self._by_type[entry_type]
        if (
            entry.signifier is not None
            and entry.signifier in self._by_signifier
        ):
            self._by_signifier[entry.signifier].discard(entry_id)
            if not self._by_signifier[entry.signifier]:
                del self._by_signifier[entry.signifier]

    def get_entry(self, entry_id: str) -> Entry:
        """Recherche une entrée indexée par son identifiant."""
        if not isinstance(entry_id, str) or entry_id not in self._entries:
            raise EntryNotFoundError(
                f"Aucune entrée indexée avec l'identifiant : {entry_id}"
            )
        return self._entries[entry_id]

    def search_by_date(self, log_date: date) -> List[Entry]:
        """Recherche les entrées indexées pour une date précise."""
        if isinstance(log_date, datetime) or not isinstance(log_date, date):
            raise InvalidDateError("La date de recherche est invalide.")
        ids = self._by_date.get(log_date, set())
        return [self._entries[eid] for eid in ids]

    def search_by_date_range(
        self, start_date: date, end_date: date
    ) -> List[Entry]:
        """Recherche les entrées entre deux dates incluses."""
        if (
            isinstance(start_date, datetime)
            or not isinstance(start_date, date)
            or isinstance(end_date, datetime)
            or not isinstance(end_date, date)
        ):
            raise InvalidDateError(
                "Les dates de recherche sont invalides."
            )
        if start_date > end_date:
            raise InvalidDateError(
                "La date de début doit précéder la date de fin."
            )
        results: List[Entry] = []
        for day in sorted(self._by_date):
            if start_date <= day <= end_date:
                results.extend(
                    self._entries[eid] for eid in self._by_date[day]
                )
        return results

    def search_by_type(self, entry_type: Type[Entry]) -> List[Entry]:
        """Recherche les entrées indexées d'un type donné."""
        if not isinstance(entry_type, type) or not issubclass(
            entry_type, Entry
        ):
            raise InvalidEntryTypeError("Le type d'entrée est invalide.")
        ids = self._by_type.get(entry_type, set())
        return [self._entries[eid] for eid in ids]

    def search_by_signifier(self, signifier: Signifier) -> List[Entry]:
        """Recherche les entrées portant un signifiant donné."""
        if not isinstance(signifier, Signifier):
            raise InvalidSignifierError("Le signifiant est invalide.")
        ids = self._by_signifier.get(signifier, set())
        return [self._entries[eid] for eid in ids]

    def search_by_keyword(self, keyword: str) -> List[Entry]:
        """Recherche les entrées contenant un mot-clé."""
        needle = keyword.strip().lower()
        if not needle:
            return []
        return [
            entry
            for entry in self._entries.values()
            if needle in entry.name.lower()
            or needle in entry.description.lower()
        ]

    def __len__(self) -> int:
        """Retourne le nombre d'entrées indexées."""
        return len(self._entries)
