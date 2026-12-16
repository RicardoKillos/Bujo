from datetime import date

import pytest
from unittest.mock import patch
from main.journal import Journal
from main.entries import Task, Note, Event, TaskStatus
from main.exeptions import (
    EntryNotFoundError,
    InvalidEntryTypeError,
    InvalidDateError,
)


@pytest.fixture
def journal():
    """Crée un journal vide pour les tests."""
    return Journal()


def test_create_journal():
    journal = Journal()

    assert len(journal) == 0
    assert journal.list_entries() == []


def test_add_task():
    journal = Journal()

    task = Task(
        "Faire les courses",
        "Acheter du lait",
        date(2026, 12, 14),
    )

    entry_id = journal.add_entry(task)

    assert entry_id == task.id
    assert len(journal) == 1


def test_add_note():
    journal = Journal()

    note = Note(
        "Idée",
        "Créer un nouveau projet",
        date(2026, 12, 14),
    )

    journal.add_entry(note)

    assert note in journal.list_entries()


def test_add_event():
    journal = Journal()

    event = Event(
        "Rendez-vous",
        "Rendez-vous médical",
        date(2026, 12, 14),
        date(2026, 12, 15),
    )

    journal.add_entry(event)

    assert event in journal.list_entries()


def test_get_entry():
    journal = Journal()

    task = Task(
        "Réviser Python",
        "Étudier les classes",
        date(2026, 12, 14),
    )

    journal.add_entry(task)

    result = journal.get_entry(task.id)

    assert result is task


def test_get_unknown_entry():
    journal = Journal()

    with pytest.raises(EntryNotFoundError):
        journal.get_entry("identifiant-inconnu")


def test_complete_task():
    journal = Journal()

    task = Task(
        "Faire les courses",
        "Acheter du lait",
        date(2026, 12, 14),
    )

    journal.add_entry(task)
    journal.complete_task(task.id)

    assert task.status == TaskStatus.DONE


def test_cancel_task():
    journal = Journal()

    task = Task(
        "Faire les courses",
        "Acheter du lait",
        date(2026, 12, 14),
    )

    journal.add_entry(task)
    journal.cancel_task(task.id)

    assert task.status == TaskStatus.CANCELLED


def test_migrate_task():
    journal = Journal()

    task = Task(
        "Réviser Python",
        "Étudier les classes",
        date(2026, 12, 14),
    )

    original_id = task.id

    journal.add_entry(task)

    journal.migrate_task(
        task.id,
        date(2026, 12, 15),
    )

    old_daily = journal.get_daily_log(date(2026, 12, 14))
    new_daily = journal.get_daily_log(date(2026, 12, 15))

    assert task not in old_daily.list_entries()
    assert task in new_daily.list_entries()
    assert task.log_date == date(2026, 12, 15)
    assert task.status == TaskStatus.MIGRATED
    assert task.id == original_id


def test_migrate_task_to_another_month():
    journal = Journal()

    task = Task(
        "Terminer le projet",
        "Finaliser le Bullet Journal",
        date(2026, 12, 30),
    )

    journal.add_entry(task)

    journal.migrate_task(
        task.id,
        date(2027, 1, 2),
    )

    assert task.log_date == date(2027, 1, 2)
    assert task in journal.get_daily_log(date(2027, 1, 2)).list_entries()


def test_remove_entry():
    journal = Journal()

    task = Task(
        "Faire les courses",
        "Acheter du lait",
        date(2026, 12, 14),
    )

    journal.add_entry(task)
    journal.remove_entry(task.id)

    with pytest.raises(EntryNotFoundError):
        journal.get_entry(task.id)


def test_list_pending_tasks():
    journal = Journal()

    task1 = Task("Tâche 1", "", date(2026, 12, 14))
    task2 = Task("Tâche 2", "", date(2026, 12, 14))

    journal.add_entry(task1)
    journal.add_entry(task2)

    journal.complete_task(task2.id)

    pending = journal.list_pending_tasks()

    assert task1 in pending
    assert task2 not in pending


def test_reject_invalid_entry():
    journal = Journal()

    with pytest.raises(InvalidEntryTypeError):
        journal.add_entry("Ceci n'est pas une entrée")


def test_reject_invalid_migration_date():
    journal = Journal()

    task = Task(
        "Réviser Python",
        "Étudier les classes",
        date(2026, 12, 14),
    )

    journal.add_entry(task)

    with pytest.raises(InvalidDateError):
        journal.migrate_task(task.id, "demain")


def test_add_entry_updates_index(journal):
    """Vérifie que l'ajout au journal met aussi à jour l'index."""
    task = Task(
        "Préparer le voyage",
        "Réserver les billets",
        date(2027, 2, 15),
    )

    journal.add_entry(task)

    assert journal.index.get_entry(task.id) is task


def test_remove_entry_updates_index(journal):
    """Vérifie que la suppression du journal met aussi à jour l'index."""
    task = Task(
        "Préparer le voyage",
        "Réserver les billets",
        date(2027, 2, 15),
    )

    journal.add_entry(task)
    journal.remove_entry(task.id)

    with pytest.raises(EntryNotFoundError):
        journal.index.get_entry(task.id)


def test_create_collection(journal):
    """Vérifie la création d'une collection."""

    collection_id = journal.create_collection("Voyage")

    collection = journal.get_collection(collection_id)

    assert collection.name == "Voyage"


def test_add_entry_to_collection(journal):
    """Vérifie l'ajout d'une entrée dans une collection."""

    task = Task(
        "Préparer le voyage",
        "Réserver les billets",
        date(2027, 2, 15),
    )

    journal.add_entry(task)

    collection_id = journal.create_collection("Voyage")

    journal.add_entry_to_collection(task.id, collection_id)

    collection = journal.get_collection(collection_id)

    assert task in collection.entries


def test_schedule_task_updates_future_log(journal):
    """Vérifie qu'une tâche planifiée rejoint le Future Log."""

    task = Task(
        "Réviser Python",
        "Travailler les classes",
        date(2026, 12, 15),
    )

    journal.add_entry(task)
    journal.schedule_task(task.id)

    assert task.status == TaskStatus.SCHEDULED
    assert task in journal.future_log.get_entries_by_month(2026, 12)


def test_complete_task_removes_from_future_log(journal):
    """Vérifie qu'une tâche terminée quitte le Future Log."""

    task = Task(
        "Réviser Python",
        "Travailler les classes",
        date(2026, 12, 15),
    )

    journal.add_entry(task)
    journal.schedule_task(task.id)

    journal.complete_task(task.id)

    assert task.status == TaskStatus.DONE
    assert not journal.future_log.contains(task.id)
    assert journal.get_entry(task.id) is task


def test_cancel_task_removes_from_future_log(journal):
    """Vérifie qu'une tâche annulée quitte le Future Log."""

    task = Task(
        "Réviser Python",
        "Travailler les classes",
        date(2026, 12, 15),
    )

    journal.add_entry(task)
    journal.schedule_task(task.id)

    journal.cancel_task(task.id)

    assert task.status == TaskStatus.CANCELLED
    assert not journal.future_log.contains(task.id)
    assert journal.get_entry(task.id) is task


def test_migrate_task_updates_future_log(journal):
    """Vérifie que la migration actualise le mois du Future Log."""

    task = Task(
        "Préparer le projet",
        "Continuer le développement",
        date(2026, 12, 15),
    )

    journal.add_entry(task)
    journal.schedule_task(task.id)

    journal.migrate_task(task.id, date(2027, 1, 10))

    assert task.log_date == date(2027, 1, 10)
    assert task.status == TaskStatus.MIGRATED

    assert task not in journal.future_log.get_entries_by_month(2026, 12)
    assert task in journal.future_log.get_entries_by_month(2027, 1)


def test_collection_keeps_entry_after_migration(journal):
    """Vérifie qu'une collection conserve une tâche après migration."""

    task = Task(
        "Préparer le projet",
        "Continuer le développement",
        date(2026, 12, 15),
    )

    journal.add_entry(task)
    assert journal.get_entry(task.id) is task

    collection_id = journal.create_collection(
        "Projet Python",
        "Mes tâches de développement",
    )

    journal.add_entry_to_collection(task.id, collection_id)

    journal.migrate_task(task.id, date(2026, 12, 20))

    collection = journal.get_collection(collection_id)

    assert collection.contains(task.id)
    assert collection.get_entry(task.id) is task
    assert collection.get_entry(task.id).log_date == date(2026, 12, 20)


def test_migrate_task_rollback_on_index_error(journal):
    """Vérifie le rollback si l'index refuse une migration."""

    task = Task(
        "Préparer le projet",
        "Continuer le développement",
        date(2026, 12, 15),
    )

    journal.add_entry(task)
    journal.schedule_task(task.id)

    old_date = task.log_date
    old_status = task.status

    original_add_entry = journal.index.add_entry
    calls = [0]

    def add_entry_with_one_failure(entry):
        """Simule un échec au premier ajout dans l'index."""

        calls[0] += 1

        if calls[0] == 1:
            raise RuntimeError("Erreur simulée")

        return original_add_entry(entry)

    with patch.object(
        journal.index,
        "add_entry",
        side_effect=add_entry_with_one_failure,
    ) as mocked_add:

        with pytest.raises(RuntimeError):
            journal.migrate_task(task.id, date(2026, 12, 20))

    assert mocked_add.call_count == 2

    assert task.log_date == old_date
    assert task.status == old_status

    assert journal.get_daily_log(old_date).get_entry(task.id) is task

    assert journal.index.get_entry(task.id) is task

    assert journal.future_log.contains(task.id)


def test_migrate_task_rollback_on_future_log_error(journal):
    """Vérifie le rollback si le Future Log refuse une migration."""

    task = Task(
        "Préparer le projet",
        "Continuer le développement",
        date(2026, 12, 15),
    )

    journal.add_entry(task)
    journal.schedule_task(task.id)

    old_date = task.log_date
    old_status = task.status

    original_add_entry = journal.future_log.add_entry
    calls = [0]

    def add_entry_with_one_failure(entry):
        """Simule un échec au premier ajout dans le Future Log."""

        calls[0] += 1

        if calls[0] == 1:
            raise RuntimeError("Erreur simulée")

        return original_add_entry(entry)

    with patch.object(
        journal.future_log,
        "add_entry",
        side_effect=add_entry_with_one_failure,
    ):
        with pytest.raises(RuntimeError):
            journal.migrate_task(task.id, date(2026, 12, 20))

    assert task.log_date == old_date
    assert task.status == old_status

    assert journal.get_daily_log(old_date).get_entry(task.id) is task

    assert journal.index.get_entry(task.id) is task

    assert journal.future_log.contains(task.id)
