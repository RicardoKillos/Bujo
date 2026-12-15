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
