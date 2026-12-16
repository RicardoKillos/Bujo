"""Tests unitaires de la classe Journal."""

from datetime import date, datetime

import pytest

from main.journal import Journal
from main.entries import Task, Event, Note, TaskStatus
from main.daily_log import DailyLog
from main.monthly_log import MonthlyLog
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidTaskTransitionError,
)


@pytest.fixture
def journal():
    """Retourne un journal vide."""
    return Journal()


@pytest.fixture
def today():
    """Retourne une date de test."""
    return date(2026, 12, 14)


@pytest.fixture
def task(today):
    """Retourne une tâche de test."""
    return Task("Faire les courses", "Acheter du pain", today)


@pytest.fixture
def event(today):
    """Retourne un événement de test."""
    return Event(
        "Rendez-vous",
        "Rendez-vous médical",
        today,
        date(2026, 12, 16),
    )


@pytest.fixture
def note(today):
    """Retourne une note de test."""
    return Note("Idée", "Créer un nouveau projet", today)


def test_journal_initialization(journal):
    """Teste l'initialisation du journal."""
    assert len(journal) == 0
    assert journal.list_entries() == []
    assert journal.list_monthly_logs() == []
    assert journal.list_tasks() == []
    assert journal.list_events() == []
    assert journal.list_notes() == []
    assert journal.list_pending_tasks() == []


def test_journal_properties(journal):
    """Teste les propriétés publiques du journal."""
    assert journal.index is not None
    assert journal.collection_manager is not None
    assert journal.future_log is not None


def test_empty_journal_string(journal):
    """Teste l'affichage d'un journal vide."""
    assert str(journal) == "=== Bullet Journal ===\n(Aucun journal)"


def test_validate_date_valid(journal, today):
    """Teste la validation d'une date valide."""
    journal._validate_date(today)


@pytest.mark.parametrize(
    "invalid_date",
    [
        "2026-12-14",
        None,
        123,
        datetime(2026, 12, 14, 10, 30),
    ],
)
def test_validate_date_invalid(journal, invalid_date):
    """Teste le rejet des dates invalides."""
    with pytest.raises(InvalidDateError):
        journal._validate_date(invalid_date)


def test_add_monthly_log(journal):
    """Teste l'ajout d'un journal mensuel."""
    monthly_log = MonthlyLog(2026, 12)

    journal.add_monthly_log(monthly_log)

    assert journal.get_monthly_log(2026, 12) is monthly_log


def test_add_monthly_log_invalid_type(journal):
    """Teste l'ajout d'un objet qui n'est pas MonthlyLog."""
    with pytest.raises(InvalidEntryTypeError):
        journal.add_monthly_log("invalide")


def test_add_duplicate_monthly_log(journal):
    """Teste le refus d'un journal mensuel en double."""
    monthly_log = MonthlyLog(2026, 12)

    journal.add_monthly_log(monthly_log)

    with pytest.raises(EntryAlreadyExistsError):
        journal.add_monthly_log(monthly_log)


def test_get_monthly_log_not_found(journal):
    """Teste la recherche d'un journal mensuel absent."""
    with pytest.raises(EntryNotFoundError):
        journal.get_monthly_log(2026, 12)


def test_get_monthly_log_create(journal):
    """Teste la création automatique d'un journal mensuel."""
    monthly_log = journal.get_monthly_log(2026, 12, create=True)

    assert isinstance(monthly_log, MonthlyLog)
    assert journal.get_monthly_log(2026, 12) is monthly_log


def test_list_monthly_logs_sorted(journal):
    """Teste le classement chronologique des journaux mensuels."""
    journal.add_monthly_log(MonthlyLog(2026, 12))
    journal.add_monthly_log(MonthlyLog(2026, 10))
    journal.add_monthly_log(MonthlyLog(2026, 11))

    logs = journal.list_monthly_logs()

    assert [(log.year, log.month) for log in logs] == [
        (2026, 10),
        (2026, 11),
        (2026, 12),
    ]


def test_get_daily_log_create(journal, today):
    """Teste la création d'un journal quotidien."""
    daily_log = journal.get_daily_log(today, create=True)

    assert isinstance(daily_log, DailyLog)
    assert journal.get_daily_log(today) is daily_log


def test_get_daily_log_not_found(journal, today):
    """Teste la recherche d'un journal quotidien absent."""
    with pytest.raises(EntryNotFoundError):
        journal.get_daily_log(today)


def test_get_daily_log_invalid_date(journal):
    """Teste le rejet d'une date invalide."""
    with pytest.raises(InvalidDateError):
        journal.get_daily_log("2026-12-14", create=True)


def test_get_daily_log_existing(journal, today):
    """Teste la récupération d'un journal quotidien existant."""
    first = journal.get_daily_log(today, create=True)
    second = journal.get_daily_log(today)

    assert first is second


def test_add_task(journal, task):
    """Teste l'ajout d'une tâche."""
    entry_id = journal.add_entry(task)

    assert entry_id == task.id
    assert journal.get_entry(task.id) is task
    assert len(journal) == 1


def test_add_event(journal, event):
    """Teste l'ajout d'un événement."""
    journal.add_entry(event)

    assert journal.get_entry(event.id) is event
    assert event in journal.list_events()


def test_add_note(journal, note):
    """Teste l'ajout d'une note."""
    journal.add_entry(note)

    assert journal.get_entry(note.id) is note
    assert note in journal.list_notes()


def test_add_invalid_entry(journal):
    """Teste le refus d'un objet qui n'est pas une entrée."""
    with pytest.raises(InvalidEntryTypeError):
        journal.add_entry("invalide")


def test_add_duplicate_entry(journal, task):
    """Teste le refus d'une entrée déjà présente."""
    journal.add_entry(task)

    with pytest.raises(EntryAlreadyExistsError):
        journal.add_entry(task)


def test_get_entry_not_found(journal):
    """Teste la recherche d'une entrée inexistante."""
    with pytest.raises(EntryNotFoundError):
        journal.get_entry("identifiant-inexistant")


@pytest.mark.parametrize(
    "invalid_id",
    ["", None, 123],
)
def test_get_entry_invalid_id(journal, invalid_id):
    """Teste la recherche avec un identifiant invalide."""
    with pytest.raises(EntryNotFoundError):
        journal.get_entry(invalid_id)


def test_remove_entry(journal, task):
    """Teste la suppression d'une entrée."""
    journal.add_entry(task)

    journal.remove_entry(task.id)

    assert len(journal) == 0
    assert task not in journal.list_entries()

    with pytest.raises(EntryNotFoundError):
        journal.get_entry(task.id)


def test_remove_entry_not_found(journal):
    """Teste la suppression d'une entrée inexistante."""
    with pytest.raises(EntryNotFoundError):
        journal.remove_entry("inexistant")


def test_remove_scheduled_entry_from_future_log(journal, task):
    """Teste la suppression d'une tâche du Future Log."""
    journal.add_entry(task)
    journal.schedule_task(task.id)

    journal.remove_entry(task.id)

    assert not journal.future_log.contains(task.id)


def test_complete_task(journal, task):
    """Teste l'achèvement d'une tâche."""
    journal.add_entry(task)

    journal.complete_task(task.id)

    assert task.status == TaskStatus.DONE
    assert task not in journal.list_pending_tasks()


def test_complete_task_not_found(journal):
    """Teste l'achèvement d'une tâche inexistante."""
    with pytest.raises(EntryNotFoundError):
        journal.complete_task("inexistant")


def test_complete_non_task(journal, note):
    """Teste l'impossibilité de terminer une note."""
    journal.add_entry(note)

    with pytest.raises(InvalidEntryTypeError):
        journal.complete_task(note.id)


def test_complete_scheduled_task(journal, task):
    """Teste l'achèvement d'une tâche programmée."""
    journal.add_entry(task)
    journal.schedule_task(task.id)

    journal.complete_task(task.id)

    assert task.status == TaskStatus.DONE
    assert not journal.future_log.contains(task.id)


def test_complete_cancelled_task(journal, task):
    """Teste l'impossibilité de terminer une tâche annulée."""
    journal.add_entry(task)
    journal.cancel_task(task.id)

    with pytest.raises(InvalidTaskTransitionError):
        journal.complete_task(task.id)


def test_migrate_task(journal, task):
    """Teste la migration d'une tâche vers un autre jour."""
    journal.add_entry(task)

    new_date = date(2026, 12, 15)

    journal.migrate_task(task.id, new_date)

    assert task.log_date == new_date
    assert task.status == TaskStatus.MIGRATED
    assert journal.get_entry(task.id) is task


def test_migrate_task_same_date(journal, task, today):
    """Teste le refus d'une migration vers la même date."""
    journal.add_entry(task)

    with pytest.raises(InvalidDateError):
        journal.migrate_task(task.id, today)


def test_migrate_task_invalid_date(journal, task):
    """Teste le refus d'une date invalide."""
    journal.add_entry(task)

    with pytest.raises(InvalidDateError):
        journal.migrate_task(task.id, "2026-12-15")


def test_migrate_non_task(journal, note):
    """Teste l'impossibilité de migrer une note."""
    journal.add_entry(note)

    with pytest.raises(InvalidEntryTypeError):
        journal.migrate_task(note.id, date(2026, 12, 15))


def test_migrate_completed_task(journal, task):
    """Teste l'impossibilité de migrer une tâche terminée."""
    journal.add_entry(task)
    journal.complete_task(task.id)

    with pytest.raises(InvalidTaskTransitionError):
        journal.migrate_task(task.id, date(2026, 12, 15))


def test_migrate_cancelled_task(journal, task):
    """Teste l'impossibilité de migrer une tâche annulée."""
    journal.add_entry(task)
    journal.cancel_task(task.id)

    with pytest.raises(InvalidTaskTransitionError):
        journal.migrate_task(task.id, date(2026, 12, 15))


def test_migrate_scheduled_task(journal, task):
    """Teste la migration d'une tâche programmée."""
    journal.add_entry(task)
    journal.schedule_task(task.id)

    new_date = date(2026, 12, 15)
    journal.migrate_task(task.id, new_date)

    assert task.log_date == new_date
    assert task.status == TaskStatus.MIGRATED


def test_migrate_migrated_task(journal, task):
    """Teste la migration successive d'une tâche."""
    journal.add_entry(task)

    journal.migrate_task(task.id, date(2026, 12, 15))
    journal.migrate_task(task.id, date(2026, 12, 16))

    assert task.log_date == date(2026, 12, 16)
    assert task.status == TaskStatus.MIGRATED


def test_schedule_task(journal, task):
    """Teste la planification d'une tâche."""
    journal.add_entry(task)

    journal.schedule_task(task.id)

    assert task.status == TaskStatus.SCHEDULED
    assert journal.future_log.contains(task.id)


def test_schedule_task_with_same_date(journal, task, today):
    """Teste la planification avec la même date."""
    journal.add_entry(task)

    journal.schedule_task(task.id, today)

    assert task.status == TaskStatus.SCHEDULED


def test_schedule_task_with_different_date(journal, task):
    """Teste le refus d'une autre date lors de la planification."""
    journal.add_entry(task)

    with pytest.raises(InvalidDateError):
        journal.schedule_task(task.id, date(2026, 12, 15))


def test_schedule_non_task(journal, note):
    """Teste l'impossibilité de planifier une note."""
    journal.add_entry(note)

    with pytest.raises(InvalidEntryTypeError):
        journal.schedule_task(note.id)


def test_schedule_task_not_found(journal):
    """Teste la planification d'une tâche inexistante."""
    with pytest.raises(EntryNotFoundError):
        journal.schedule_task("inexistant")


def test_cancel_task(journal, task):
    """Teste l'annulation d'une tâche."""
    journal.add_entry(task)

    journal.cancel_task(task.id)

    assert task.status == TaskStatus.CANCELLED
    assert task not in journal.list_pending_tasks()


def test_cancel_non_task(journal, note):
    """Teste l'impossibilité d'annuler une note."""
    journal.add_entry(note)

    with pytest.raises(InvalidEntryTypeError):
        journal.cancel_task(note.id)


def test_cancel_task_not_found(journal):
    """Teste l'annulation d'une tâche inexistante."""
    with pytest.raises(EntryNotFoundError):
        journal.cancel_task("inexistant")


def test_cancel_scheduled_task(journal, task):
    """Teste l'annulation d'une tâche programmée."""
    journal.add_entry(task)
    journal.schedule_task(task.id)

    journal.cancel_task(task.id)

    assert task.status == TaskStatus.CANCELLED
    assert not journal.future_log.contains(task.id)


def test_list_entries(journal, task, event, note):
    """Teste la récupération de toutes les entrées."""
    journal.add_entry(task)
    journal.add_entry(event)
    journal.add_entry(note)

    assert len(journal.list_entries()) == 3


def test_list_tasks(journal, task, event, note):
    """Teste la récupération des tâches."""
    journal.add_entry(task)
    journal.add_entry(event)
    journal.add_entry(note)

    assert journal.list_tasks() == [task]


def test_list_events(journal, task, event, note):
    """Teste la récupération des événements."""
    journal.add_entry(task)
    journal.add_entry(event)
    journal.add_entry(note)

    assert journal.list_events() == [event]


def test_list_notes(journal, task, event, note):
    """Teste la récupération des notes."""
    journal.add_entry(task)
    journal.add_entry(event)
    journal.add_entry(note)

    assert journal.list_notes() == [note]


def test_list_pending_tasks(journal, today):
    """Teste la récupération des tâches en attente."""
    task1 = Task("Tâche 1", "", today)
    task2 = Task("Tâche 2", "", today)
    task3 = Task("Tâche 3", "", today)

    journal.add_entry(task1)
    journal.add_entry(task2)
    journal.add_entry(task3)

    journal.complete_task(task2.id)
    journal.cancel_task(task3.id)

    assert journal.list_pending_tasks() == [task1]


def test_create_collection(journal):
    """Teste la création d'une collection."""
    collection_id = journal.create_collection(
        "Livres",
        "Liste de livres à lire",
    )

    collection = journal.get_collection(collection_id)

    assert collection is not None
    assert collection.name == "Livres"


def test_get_collection_not_found(journal):
    """Teste la recherche d'une collection inexistante."""
    with pytest.raises(EntryNotFoundError):
        journal.get_collection("inexistant")


def test_remove_collection(journal):
    """Teste la suppression d'une collection."""
    collection_id = journal.create_collection("Livres")

    journal.remove_collection(collection_id)

    with pytest.raises(EntryNotFoundError):
        journal.get_collection(collection_id)


def test_add_entry_to_collection(journal, task):
    """Teste l'ajout d'une entrée à une collection."""
    journal.add_entry(task)
    collection_id = journal.create_collection("Travail")

    journal.add_entry_to_collection(task.id, collection_id)

    collection = journal.get_collection(collection_id)

    assert collection.get_entry(task.id) is task


def test_add_entry_to_collection_entry_not_found(journal):
    """Teste l'ajout d'une entrée inexistante à une collection."""
    collection_id = journal.create_collection("Travail")

    with pytest.raises(EntryNotFoundError):
        journal.add_entry_to_collection(
            "inexistant",
            collection_id,
        )


def test_remove_entry_from_collection(journal, task):
    """Teste le retrait d'une entrée d'une collection."""
    journal.add_entry(task)
    collection_id = journal.create_collection("Travail")

    journal.add_entry_to_collection(task.id, collection_id)

    removed = journal.remove_entry_from_collection(
        task.id,
        collection_id,
    )

    assert removed is task


def test_remove_entry_from_collection_not_found(journal):
    """Teste le retrait d'une entrée absente d'une collection."""
    collection_id = journal.create_collection("Travail")

    with pytest.raises(EntryNotFoundError):
        journal.remove_entry_from_collection(
            "inexistant",
            collection_id,
        )


def test_journal_length(journal, task, note):
    """Teste le nombre total d'entrées."""
    journal.add_entry(task)
    journal.add_entry(note)

    assert len(journal) == 2


def test_journal_string(journal, task):
    """Teste l'affichage d'un journal contenant une entrée."""
    journal.add_entry(task)

    result = str(journal)

    assert "Bullet Journal" in result
    assert "Faire les courses" in result
