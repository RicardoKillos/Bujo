"""Gestion des collections thématiques du Bullet Journal."""

from typing import Dict, List
from uuid import uuid4

from .entries import Entry, Task, Event, Note
from .exeptions import (
    EmptyNameError,
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
)


class Collection:
    """Regroupe des entrées autour d'un thème."""

    def __init__(self, name: str, description: str = ""):
        """Initialise une collection."""

        if not isinstance(name, str) or not name.strip():
            raise EmptyNameError("Le nom de la collection ne peut pas être vide.")

        if not isinstance(description, str):
            raise ValueError("La description doit être une chaîne de caractères.")

        self._id = str(uuid4())
        self._name = name.strip()
        self._description = description.strip()
        self._entries: Dict[str, Entry] = {}

    @property
    def id(self) -> str:
        """Retourne l'identifiant de la collection."""
        return self._id

    @property
    def name(self) -> str:
        """Retourne le nom de la collection."""
        return self._name

    @property
    def description(self) -> str:
        """Retourne la description de la collection."""
        return self._description

    @property
    def entries(self) -> List[Entry]:
        """Retourne les entrées de la collection."""
        return list(self._entries.values())

    @property
    def count(self) -> int:
        """Retourne le nombre d'entrées."""
        return len(self._entries)

    @property
    def is_empty(self) -> bool:
        """Indique si la collection est vide."""
        return len(self._entries) == 0
