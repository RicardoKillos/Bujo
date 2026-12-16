"""Gestion d'un journal quotidien (Daily Log) du Bullet Journal."""

from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional, Union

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
        if isinstance(log_date, datetime) or not isinstance(log_date, date):
            raise InvalidDateError("La date du Daily Log est invalide.")
        self._log_date: date = log_date
        self._entries: Dict[str, Entry] = {}

    @property
    def log_date(self) -> date:
        """Date associée à ce Daily Log."""
        return self._log_date

    def add_entry(self, entry: Entry) -> str:
        """Ajoute une entrée au Daily Log et retourne son identifiant."""
        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError(
                "L'objet ajouté doit être une entrée du Bullet Journal."
            )
        if entry.log_date != self._log_date:
            raise InvalidDateError(
                "La date de l'entrée ne correspond pas au Daily Log."
            )
        if entry.id in self._entries:
            raise EntryAlreadyExistsError(
                f"Une entrée avec l'identifiant {entry.id} existe déjà."
            )
        self._entries[entry.id] = entry
        return entry.id

    def get_entry(self, entry_id: str) -> Entry:
        """Récupère une entrée du Daily Log par son identifiant."""
        if not isinstance(entry_id, str) or not entry_id:
            raise EntryNotFoundError("L'identifiant fourni est invalide.")
        try:
            return self._entries[entry_id]
        except KeyError:
            raise EntryNotFoundError(
                f"Aucune entrée trouvée avec l'identifiant : {entry_id}"
            ) from None

    def remove_entry(self, entry_id: str) -> None:
        """Supprime une entrée du Daily Log par son identifiant."""
        entry = self.get_entry(entry_id)
        del self._entries[entry.id]

    def list_entries(self) -> List[Entry]:
        """Renvoie toutes les entrées du Daily Log."""
        return list(self._entries.values())

    def list_tasks(self) -> List[Task]:
        """Renvoie toutes les tâches du Daily Log."""
        return [
            entry
            for entry in self._entries.values()
            if isinstance(entry, Task)
        ]

    def list_pending_tasks(self) -> List[Task]:
        """Renvoie les tâches encore à faire du Daily Log."""
        return [
            task
            for task in self.list_tasks()
            if task.status == TaskStatus.TODO
        ]

    def list_events(self) -> List[Event]:
        """Renvoie tous les événements du Daily Log."""
        return [
            entry
            for entry in self._entries.values()
            if isinstance(entry, Event)
        ]

    def list_notes(self) -> List[Note]:
        """Renvoie toutes les notes du Daily Log."""
        return [
            entry
            for entry in self._entries.values()
            if isinstance(entry, Note)
        ]

    def render(self) -> str:
        """Affiche le Daily Log avec les symboles du rapid logging."""
        header = f"=== Daily Log : {self._log_date.isoformat()} ==="
        if not self._entries:
            return f"{header}\n(Aucune entrée)"
        lines = [header]
        for entry in self._entries.values():
            lines.append(entry.format_line())
        return "\n".join(lines)

    def export_markdown(
        self, filepath: Optional[Union[str, Path]] = None
    ) -> str:
        """Convertit le Daily Log au format Markdown."""
        header = f"## Daily Log : {self._log_date.isoformat()}"
        if not self._entries:
            content = f"{header}\n\n*Aucune entrée.*"
        else:
            lines = [header, ""]
            for entry in self._entries.values():
                lines.append(f"- {entry.format_line()}")
            content = "\n".join(lines)
        if filepath is not None:
            Path(filepath).write_text(content, encoding="utf-8")
        return content

    def __len__(self) -> int:
        """Renvoie le nombre d'entrées dans le Daily Log."""
        return len(self._entries)

    def __str__(self) -> str:
        """Retourne la représentation textuelle du Daily Log."""
        return self.render()
