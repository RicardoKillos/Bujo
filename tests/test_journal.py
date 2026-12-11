"""Tests unitaires pour le conteneur Journal."""

from datetime import date

import pytest

from main.entries import Event, Note, Task, TaskStatus
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
)
from main.journal import Journal


def test_journal_starts_empty():
    """Vérifie qu'un nouveau journal ne contient aucune entrée."""
    journal = Journal()
    assert len(journal) == 0
    assert journal.list_entries() == []


def test_add_and_get_entry():
    """Vérifie l'ajout et la récupération d'une entrée par identifiant."""
    journal = Journal()
    task = Task("Courses", "Lait", date(2026, 12, 1))

    entry_id = journal.add_entry(task)
    assert entry_id == task.id
    assert len(journal) == 1
    assert journal.get_entry(entry_id) is task


def test_add_invalid_entry_type_raises():
    """Vérifie qu'ajouter un objet non-Entry lève InvalidEntryTypeError."""
    journal = Journal()
    with pytest.raises(InvalidEntryTypeError):
        journal.add_entry("pas une entrée")


def test_add_duplicate_entry_raises():
    """Vérifie qu'ajouter deux fois la même entrée lève une erreur."""
    journal = Journal()
    task = Task("Courses", "", date(2026, 12, 1))
    journal.add_entry(task)

    with pytest.raises(EntryAlreadyExistsError):
        journal.add_entry(task)
