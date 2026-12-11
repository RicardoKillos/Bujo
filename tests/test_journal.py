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


def test_get_entry_invalid_or_unknown_id_raises():
    """Vérifie qu'un identifiant invalide ou inconnu lève EntryNotFound."""
    journal = Journal()
    with pytest.raises(EntryNotFoundError):
        journal.get_entry("")
    with pytest.raises(EntryNotFoundError):
        journal.get_entry(123)
    with pytest.raises(EntryNotFoundError):
        journal.get_entry("id-inexistant")


def test_remove_entry():
    """Vérifie la suppression d'une entrée existante et l'erreur si absente."""
    journal = Journal()
    note = Note("Mémo", "Penser aux clés", date(2026, 12, 1))
    entry_id = journal.add_entry(note)

    journal.remove_entry(entry_id)
    assert len(journal) == 0

    with pytest.raises(EntryNotFoundError):
        journal.get_entry(entry_id)
    with pytest.raises(EntryNotFoundError):
        journal.remove_entry(entry_id)


def test_task_actions_via_journal():
    """Vérifie complete, migrate, schedule et cancel depuis Journal."""
    journal = Journal()
    t_done = Task("T1", "", date(2026, 12, 1))
    t_mig = Task("T2", "", date(2026, 12, 1))
    t_sched = Task("T3", "", date(2026, 12, 1))
    t_cancel = Task("T4", "", date(2026, 12, 1))

    for task in (t_done, t_mig, t_sched, t_cancel):
        journal.add_entry(task)

    journal.complete_task(t_done.id)
    journal.migrate_task(t_mig.id)
    journal.schedule_task(t_sched.id)
    journal.cancel_task(t_cancel.id)

    assert t_done.status == TaskStatus.DONE
    assert t_mig.status == TaskStatus.MIGRATED
    assert t_sched.status == TaskStatus.SCHEDULED
    assert t_cancel.status == TaskStatus.CANCELLED


def test_task_actions_on_non_task_raise():
    """Vérifie que les actions de tâche échouent sur une Note."""
    journal = Journal()
    note = Note("Idée", "Texte", date(2026, 12, 1))
    note_id = journal.add_entry(note)

    with pytest.raises(InvalidEntryTypeError):
        journal.complete_task(note_id)
    with pytest.raises(InvalidEntryTypeError):
        journal.migrate_task(note_id)
    with pytest.raises(InvalidEntryTypeError):
        journal.schedule_task(note_id)
    with pytest.raises(InvalidEntryTypeError):
        journal.cancel_task(note_id)


def test_list_filters():
    """Vérifie le filtrage par type d'entrée et par tâche en attente."""
    journal = Journal()
    t1 = Task("À faire", "", date(2026, 12, 1))
    t2 = Task("Finie", "", date(2026, 12, 1))
    event = Event("RDV", "", date(2026, 12, 1), date(2026, 12, 10))
    note = Note("Note", "", date(2026, 12, 1))

    for entry in (t1, t2, event, note):
        journal.add_entry(entry)
    journal.complete_task(t2.id)

    assert len(journal.list_entries()) == 4
    assert journal.list_tasks() == [t1, t2]
    assert journal.list_pending_tasks() == [t1]
    assert journal.list_events() == [event]
    assert journal.list_notes() == [note]
