"""Journal :  des entrées du Bullet Journal."""

from typing import Dict, List

from .entries import Entry, Task, TaskStatus
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
)


class Journal:
    """Conteneur des entrées du Bullet Journal."""

    def __init__(self) -> None:
        self._entries: Dict[str, Entry] = {}

    def add_entry(self, entry: Entry) -> str:
        """Ajoute une entrée au journal et renvoie son identifiant."""
    if not isinstance(entry, Entry):
            raise InvalidEntryTypeError(
                "L'objet ajouté doit être une entrée du Bullet Journal."
            )

        if entry.id in self._entries:
            raise EntryAlreadyExistsError(
                f"Une entrée avec l'identifiant {entry.id} existe déjà."
            )
        self._entries[entry.id] = entry
        return entry.id

    
