import pytest

from main.collections import Collection, CollectionManager
from main.entries import Note
from datetime import date
from main.exceptions import (
    EmptyNameError,
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
)


def test_create_collection():
    collection = Collection("Voyages", "Mes voyages")

    assert collection.name == "Voyages"
    assert collection.description == "Mes voyages"
    assert collection.count == 0
    assert collection.is_empty is True


def test_create_collection_empty_name():
    with pytest.raises(EmptyNameError):
        Collection("")


def test_create_collection_invalid_description():
    with pytest.raises(ValueError):
        Collection("Voyages", 123)


def test_add_entry():
    collection = Collection("Voyages")
    entry = Note("Paris", "Voyage à Paris", date.today())

    collection.add_entry(entry)

    assert collection.count == 1
    assert collection.is_empty is False
    assert entry in collection.entries


def test_add_invalid_entry():
    collection = Collection("Voyages")

    with pytest.raises(InvalidEntryTypeError):
        collection.add_entry("Paris")


def test_add_duplicate_entry():
    collection = Collection("Voyages")
    entry = Note("Paris", "Voyage à Paris", date.today())

    collection.add_entry(entry)

    with pytest.raises(EntryAlreadyExistsError):
        collection.add_entry(entry)


def test_get_entry():
    collection = Collection("Voyages")
    entry = Note("Paris", "Voyage à Paris", date.today())

    collection.add_entry(entry)

    result = collection.get_entry(entry.id)

    assert result == entry


def test_get_entry_not_found():
    collection = Collection("Voyages")

    with pytest.raises(EntryNotFoundError):
        collection.get_entry("12345")


def test_remove_entry():
    collection = Collection("Voyages")
    entry = Note("Paris", "Voyage à Paris", date.today())

    collection.add_entry(entry)
    collection.remove_entry(entry.id)

    assert collection.count == 0
    assert collection.is_empty is True


def test_remove_entry_not_found():
    collection = Collection("Voyages")

    with pytest.raises(EntryNotFoundError):
        collection.remove_entry("12345")


def test_len_collection():
    collection = Collection("Voyages")

    collection.add_entry(
        Note("Paris", "Voyage à Paris", date.today())
    )

    collection.add_entry(
        Note("Londres", "Voyage à Londres", date.today())
    )

    assert len(collection) == 2


def test_create_manager():
    manager = CollectionManager()

    assert len(manager) == 0
    assert manager.list_collections() == []


def test_add_collection():
    manager = CollectionManager()

    collection_id = manager.add_collection("Voyages")

    assert len(manager) == 1
    assert manager.get_collection(collection_id).name == "Voyages"


def test_add_multiple_collections():
    manager = CollectionManager()

    manager.add_collection("Voyages")
    manager.add_collection("Lecture")
    manager.add_collection("Sport")

    assert len(manager) == 3


def test_get_collection():
    manager = CollectionManager()

    collection_id = manager.add_collection("Voyages")

    collection = manager.get_collection(collection_id)

    assert collection.name == "Voyages"


def test_get_collection_not_found():
    manager = CollectionManager()

    with pytest.raises(EntryNotFoundError):
        manager.get_collection("12345")


def test_remove_collection():
    manager = CollectionManager()

    collection_id = manager.add_collection("Voyages")

    manager.remove_collection(collection_id)

    assert len(manager) == 0


def test_remove_collection_not_found():
    manager = CollectionManager()

    with pytest.raises(EntryNotFoundError):
        manager.remove_collection("12345")


def test_list_collections():
    manager = CollectionManager()

    manager.add_collection("Voyages")
    manager.add_collection("Lecture")

    collections = manager.list_collections()

    assert len(collections) == 2
    assert collections[0].name == "Voyages"
    assert collections[1].name == "Lecture"


def test_len_manager():
    manager = CollectionManager()

    manager.add_collection("Voyages")
    manager.add_collection("Lecture")

    assert len(manager) == 2
