"""Journal :  des entrées du Bullet Journal."""

from typing import Dict, List

from .entries import Entry, Task, TaskStatus
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
)


class Journal:
    
    def __init__(self) -> None:
        self._entries: Dict[str, Entry] = {}

    def add_entry(self, entry: Entry) -> str:
        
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

    def get_entry(self, entry_id: str) -> Entry:
        
        if not isinstance(entry_id, str) or not entry_id:
            raise EntryNotFoundError("L'identifiant fourni est invalide.")

        try:
            return self._entries[entry_id]
        except KeyError:
            raise EntryNotFoundError(
                f"Aucune entrée trouvée avec l'identifiant : {entry_id}"
            ) from None

    def remove_entry(self, entry_id: str) -> None:
        """Supprime une entrée du journal.

        Args:
            entry_id: Identifiant de l'entrée à supprimer.

        Raises:
            EntryNotFoundError: si l'entrée n'existe pas.
        """
        if not isinstance(entry_id,str)or not entry_id:
            raise EntryNotFoundError("Impossible cette entrée n'existe pas"
            )
        entry = self.get_entry(entry_id)

        del self._entries[entry.id]

    def complete_task(self, entry_id: str) -> None:
        
            entry = self.get_entry(entry_id)
            if self._status == TaskStatus.ABANDONED:
                raise InvalidTaskTransitionError(
                "Impossible de terminer une tâche abandonnée."
            )
            if not isinstance(entry, Task):
                raise InvalidEntryTypeError(
                "Impossible de terminer cette entrée : ce n'est pas une tâche."
            )
            entry.mark_as_completed()

    def list_entries(self) -> List[Entry]:
        """Renvoie toutes les entrées du journal."""
        return list(self._entries.values())

    def list_tasks(self) -> List[Task]:
        """Renvoie toutes les tâches du journal."""
        return [entry for entry in self._entries.values() if isinstance(entry, Task)]

    def list_pending_tasks(self) -> List[Task]:
        """Renvoie uniquement les tâches encore à faire."""
        return [task for task in self.list_tasks() if task.status == TaskStatus.TODO]

    def __len__(self) -> int:
        """Renvoie le nombre total d'entrées du journal."""
        return len(self._entries)

    
