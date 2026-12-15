"""Sauvegarde et rechargement JSON du Bullet Journal."""

import json
from datetime import date, time
from pathlib import Path
from typing import Any, Dict, Union

from .entries import Entry, Event, Note, Signifier, Task, TaskStatus
from .exceptions import InvalidEntryTypeError


class JSONExporter:
    """Exporte et recharge un Bullet Journal au format JSON."""

    def __init__(self, journal: Any) -> None:
        """Initialise l'exporteur avec une instance de Journal."""
        self.journal = journal

    def entry_to_dict(self, entry: Entry) -> Dict[str, Any]:
        """Convertit une entrée en dictionnaire sérialisable."""
        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError(
                "L'entrée doit être une instance de Entry."
            )
        entree_dict: Dict[str, Any] = {
            "id": entry.id,
            "name": entry.name,
            "description": entry.description,
            "creation_date": entry.creation_date.isoformat(),
            "log_date": entry.log_date.isoformat(),
            "signifier": entry.signifier.value if entry.signifier else None,
        }
        if isinstance(entry, Task):
            entree_dict["type"] = "Task"
            entree_dict["status"] = entry.status.name
        elif isinstance(entry, Event):
            entree_dict["type"] = "Event"
            entree_dict["event_date"] = entry.event_date.isoformat()
            entree_dict["event_time"] = (
                entry.event_time.isoformat() if entry.event_time else None
            )
        elif isinstance(entry, Note):
            entree_dict["type"] = "Note"
        return entree_dict

    def dict_to_entry(self, data: Dict[str, Any]) -> Entry:
        """Reconstruit une entrée à partir d'un dictionnaire JSON."""
        entry_type = data.get("type")
        log_day = date.fromisoformat(data["log_date"])
        sig_val = data.get("signifier")
        signifier = Signifier(sig_val) if sig_val else None

        if entry_type == "Task":
            task = Task(
                data["name"], data.get("description", ""), log_day, signifier
            )
            status_name = data.get("status", "TODO")
            if status_name == TaskStatus.DONE.name:
                task.mark_as_completed()
            elif status_name == TaskStatus.MIGRATED.name:
                task.mark_as_migrated()
            elif status_name == TaskStatus.SCHEDULED.name:
                task.mark_as_scheduled()
            elif status_name == TaskStatus.CANCELLED.name:
                task.mark_as_cancelled()
            return task

        if entry_type == "Event":
            ev_day = date.fromisoformat(data["event_date"])
            ev_time = (
                time.fromisoformat(data["event_time"])
                if data.get("event_time")
                else None
            )
            return Event(
                data["name"],
                data.get("description", ""),
                log_day,
                ev_day,
                ev_time,
                signifier,
            )

        if entry_type == "Note":
            return Note(
                data["name"], data.get("description", ""), log_day, signifier
            )

        raise InvalidEntryTypeError(f"Type d'entrée inconnu : {entry_type}")

    def export_to_dict(self) -> Dict[str, Any]:
        """Retourne toutes les entrées du journal dans un dictionnaire."""
        return {
            "entries": [
                self.entry_to_dict(entry)
                for entry in self.journal.list_entries()
            ]
        }

    def save_to_json(self, filepath: Union[str, Path]) -> None:
        """Sauvegarde le journal dans un fichier JSON."""
        path = Path(filepath)
        path.write_text(
            json.dumps(self.export_to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def load_from_json(self, filepath: Union[str, Path]) -> None:
        """Charge les entrées d'un fichier JSON dans le journal."""
        path = Path(filepath)
        payload = json.loads(path.read_text(encoding="utf-8"))
        for item in payload.get("entries", []):
            entry = self.dict_to_entry(item)
            self.journal.add_entry(entry)
