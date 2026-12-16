"""Gestion des collections thématiques du Bullet Journal."""

from typing import Dict, List
from uuid import uuid4

from .entries import Entry
from .exceptions import (
    EmptyNameError,
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
)


class Collection:
    """Regroupe des entrées autour d'un thème."""

    def __init__(self, name: str, description: str = "") -> None:
        """Initialise une collection."""
        if not isinstance(name, str) or not name.strip():
            raise EmptyNameError(
                "Le nom de la collection ne peut pas être vide."
            )
        if not isinstance(description, str):
            raise ValueError(
                "La description doit être une chaîne de caractères."
            )
        self._id: str = str(uuid4())
        self._name: str = name.strip()
        self._description: str = description.strip()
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

    def add_entry(self, entry: Entry) -> str:
        """Ajoute une entrée dans la collection."""
        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError(
                "L'objet ajouté doit être une entrée valide."
            )
        if entry.id in self._entries:
            raise EntryAlreadyExistsError(
                "Cette entrée figure déjà dans la collection."
            )
        self._entries[entry.id] = entry
        return entry.id

    def get_entry(self, entry_id: str) -> Entry:
        """Récupère une entrée de la collection par identifiant."""
        if not isinstance(entry_id, str) or not entry_id:
            raise EntryNotFoundError("L'identifiant fourni est invalide.")
        try:
            return self._entries[entry_id]
        except KeyError:
            raise EntryNotFoundError(
                f"Aucune entrée trouvée avec l'identifiant : {entry_id}"
            ) from None

    def remove_entry(self, entry_id: str) -> Entry:
        """Retire une entrée de la collection."""
        entry = self.get_entry(entry_id)
        del self._entries[entry.id]
        return entry

    def __len__(self) -> int:
        """Retourne le nombre d'entrées de la collection."""
        return len(self._entries)


class CollectionManager:
    """Gère l'ensemble des collections du Bullet Journal."""

    def __init__(self) -> None:
        """Initialise un gestionnaire de collections vide."""
        self._collections: Dict[str, Collection] = {}

    def add_collection(self, name: str, description: str = "") -> str:
        """Crée et enregistre une nouvelle collection."""
        collection = Collection(name, description)
        self._collections[collection.id] = collection
        return collection.id

    def get_collection(self, collection_id: str) -> Collection:
        """Récupère une collection par son identifiant."""
        if not isinstance(collection_id, str) or not collection_id:
            raise EntryNotFoundError(
                "L'identifiant de collection est invalide."
            )
        try:
            return self._collections[collection_id]
        except KeyError:
            raise EntryNotFoundError(
                f"Aucune collection trouvée : {collection_id}"
            ) from None

    def remove_collection(self, collection_id: str) -> Collection:
        """Supprime une collection et la retourne."""
        collection = self.get_collection(collection_id)
        del self._collections[collection.id]
        return collection

    def list_collections(self) -> List[Collection]:
        """Retourne toutes les collections enregistrées."""
        return list(self._collections.values())

    def contains(self, entry_id: str) -> bool:
        """Vérifie si une entrée est présente dans la collection."""
        return isinstance(entry_id, str) and entry_id in self._entries

    def __len__(self) -> int:
        """Retourne le nombre de collections."""
        return len(self._collections)
    
    
