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