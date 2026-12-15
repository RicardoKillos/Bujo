from datetime import date
from typing import Dict, List, Tuple

from .entries import Entry
from .exeptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
    InvalidDateError,
)


class FutureLog:
    """Gère les entrées prévues pour les mois futurs."""

    def __init__(self):
        """Initialise un Future Log vide."""
        self._entries: Dict[Tuple[int, int], List[Entry]] = {}


    @property
    def entries(self) -> List[Entry]:
        """Retourne toutes les entrées du Future Log."""
        return self.list_entries()

    @property
    def count(self) -> int:
        """Retourne le nombre d'entrées."""
        return len(self._entries)

    @property
    def is_empty(self) -> bool:
        """Indique si le Future Log est vide."""
        return len(self._entries) == 0


    def add_entry(self, entry: Entry) -> str:
        """Ajoute une entrée au Future Log."""

        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError("L'entrée doit être une instance de Entry.")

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
