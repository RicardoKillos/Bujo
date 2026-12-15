"""Gestion du Future Log pour les entrées des mois à venir."""

from datetime import date
from typing import Dict, List, Tuple

from .entries import Entry
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


class FutureLog:
    """Gère les entrées prévues pour les mois futurs."""

    def __init__(self) -> None:
        """Initialise un Future Log vide."""
        self._entries: Dict[Tuple[int, int], List[Entry]] = {}

    @property
    def entries(self) -> List[Entry]:
        """Retourne toutes les entrées du Future Log."""
        return self.list_entries()

    @property
    def count(self) -> int:
        """Retourne le nombre d'entrées."""
        return len(self)

    @property
    def is_empty(self) -> bool:
        """Indique si le Future Log est vide."""
        return len(self) == 0

    def add_entry(self, entry: Entry) -> str:
        """Ajoute une entrée au Future Log."""
        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError(
                "L'entrée doit être une instance de Entry."
            )
        if self.contains(entry.id):
            raise EntryAlreadyExistsError(
                "Cette entrée existe déjà dans le Future Log."
            )
        month_key = (entry.log_date.year, entry.log_date.month)
        self._entries.setdefault(month_key, [])
        self._entries[month_key].append(entry)
        return entry.id

    def get_entry(self, entry_id: str) -> Entry:
        """Recherche une entrée grâce à son identifiant."""
        for entries in self._entries.values():
            for entry in entries:
                if entry.id == entry_id:
                    return entry
        raise EntryNotFoundError(
            f"Aucune entrée trouvée avec l'identifiant {entry_id}."
        )

    def remove_entry(self, entry_id: str) -> Entry:
        """Supprime une entrée du Future Log."""
        for month_key, entries in list(self._entries.items()):
            for entry in entries:
                if entry.id == entry_id:
                    entries.remove(entry)
                    if not entries:
                        del self._entries[month_key]
                    return entry
        raise EntryNotFoundError(
            f"Aucune entrée trouvée avec l'identifiant {entry_id}."
        )

    def contains(self, entry_id: str) -> bool:
        """Vérifie si une entrée existe dans le Future Log."""
        return any(
            entry.id == entry_id
            for entries in self._entries.values()
            for entry in entries
        )

    def list_entries(self) -> List[Entry]:
        """Retourne toutes les entrées planifiées par ordre de mois."""
        result: List[Entry] = []
        for month_key in sorted(self._entries.keys()):
            result.extend(self._entries[month_key])
        return result

    def get_entries_by_month(self, year: int, month: int) -> List[Entry]:
        """Retourne les entrées prévues pour un mois précis."""
        if not isinstance(year, int) or isinstance(year, bool):
            raise InvalidDateError("L'année doit être un entier.")
        if not isinstance(month, int) or isinstance(month, bool):
            raise InvalidDateError("Le mois doit être un entier.")
        try:
            date(year, month, 1)
        except ValueError as error:
            raise InvalidDateError(
                "L'année ou le mois est invalide."
            ) from error
        return list(self._entries.get((year, month), []))

    def __len__(self) -> int:
        """Retourne le nombre total d'entrées du Future Log."""
        return sum(len(entries) for entries in self._entries.values())
