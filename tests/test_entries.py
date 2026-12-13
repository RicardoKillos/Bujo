"""Tests unitaires pour les entrées du Bullet Journal."""

from datetime import date, datetime, time

import pytest

from main.entries import Signifier, Event, Note, Task, TaskStatus
from main.exceptions import (
    EmptyNameError,
    InvalidDateError,
    InvalidTaskTransitionError,
    InvalidSignifierError,
)


def test_new_task_is_todo():
    """Vérifie qu'une nouvelle tâche démarre proprement au statut TODO."""
    log_day = date(2026, 12, 1)
    task = Task("  Courses  ", "Acheter du pain", log_day)
    assert task.name == "Courses"
    assert task.description == "Acheter du pain"
    assert task.log_date == log_day
    assert isinstance(task.creation_date, datetime)
    assert task.status == TaskStatus.TODO
    assert task.symbol() == "•"


def test_empty_name_raises():
    """Vérifie qu'un nom vide ou composé d'espaces lève EmptyNameError."""
    with pytest.raises(EmptyNameError):
        Task("", "desc", date(2026, 12, 1))
    with pytest.raises(EmptyNameError):
        Task("   ", "desc", date(2026, 12, 1))


def test_invalid_log_date_raises():
    """Vérifie qu'une date de log invalide lève InvalidDateError."""
    with pytest.raises(InvalidDateError):
        Task("Courses", "", "2026-12-01")
    with pytest.raises(InvalidDateError):
        Task("Courses", "", datetime(2026, 12, 1, 10, 0))


def test_two_tasks_have_different_ids():
    """Vérifie que deux tâches identiques ont des identifiants distincts."""
    t1 = Task("Courses", "", date(2026, 12, 1))
    t2 = Task("Courses", "", date(2026, 12, 1))
    assert t1.id != t2.id


def test_task_valid_transitions_and_symbols():
    """Vérifie toutes les transitions autorisées et leurs symboles."""
    task = Task("Réviser", "Chapitre 1", date(2026, 12, 1))

    task.mark_as_completed()
    assert task.status == TaskStatus.DONE
    assert task.symbol() == "×"

    task.mark_as_todo()
    assert task.status == TaskStatus.TODO
    assert task.symbol() == "•"

    task.mark_as_migrated()
    assert task.status == TaskStatus.MIGRATED
    assert task.symbol() == ">"

    task.mark_as_todo()
    task.mark_as_scheduled()
    assert task.status == TaskStatus.SCHEDULED
    assert task.symbol() == "<"

    task.mark_as_todo()
    task.mark_as_cancelled()
    assert task.status == TaskStatus.CANCELLED
    assert task.symbol() == "~"


def test_cannot_complete_cancelled_task():
    """Vérifie qu'on ne peut pas terminer une tâche abandonnée."""
    task = Task("Courses", "", date(2026, 12, 1))
    task.mark_as_cancelled()
    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_completed()


def test_cannot_migrate_schedule_or_cancel_non_todo_task():
    """Vérifie que migrer, planifier et annuler exigent le statut TODO."""
    task = Task("Courses", "", date(2026, 12, 1))
    task.mark_as_completed()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_migrated()
    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_scheduled()
    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_cancelled()


def test_task_str_contains_details():
    """Vérifie que l'affichage d'une tâche inclut ses informations."""
    task = Task("Courses", "Pain", date(2026, 12, 1))
    rendered = str(task)
    assert "• Courses" in rendered
    assert "Pain" in rendered
    assert "À faire" in rendered


def test_event_creation_and_str():
    """Vérifie la création et l'affichage d'un événement avec et sans heure."""
    ev_no_time = Event(
        "Soutenance", "Oral", date(2026, 12, 1), date(2026, 12, 15)
    )
    assert ev_no_time.event_date == date(2026, 12, 15)
    assert ev_no_time.event_time is None
    assert ev_no_time.symbol() == "○"
    assert "○ Soutenance" in str(ev_no_time)
    assert "2026-12-15" in str(ev_no_time)

    ev_with_time = Event(
        "RDV",
        "Dentiste",
        date(2026, 12, 1),
        date(2026, 12, 15),
        time(14, 30),
    )
    assert ev_with_time.event_time == time(14, 30)
    assert "2026-12-15 à 14:30" in str(ev_with_time)


def test_event_invalid_date_or_time_raises():
    """Vérifie qu'une date ou heure d'événement invalide lève une erreur."""
    with pytest.raises(InvalidDateError):
        Event("RDV", "", date(2026, 12, 1), "2026-12-15")
    with pytest.raises(InvalidDateError):
        Event("RDV", "", date(2026, 12, 1), datetime(2026, 12, 15, 9, 0))
    with pytest.raises(InvalidDateError):
        Event("RDV", "", date(2026, 12, 1), date(2026, 12, 15), "14:30")


def test_note_creation_and_str():
    """Vérifie le symbole et l'affichage d'une note."""
    note = Note("Idée", "Ajouter un export JSON", date(2026, 12, 1))
    assert note.symbol() == "–"
    rendered = str(note)
    assert "– Idée" in rendered
    assert "Ajouter un export JSON" in rendered


def test_entry_signifiers_and_format_line():
    """Vérifie la gestion des signifiants priorité et idée."""
    log_day = date(2026, 12, 12)
    task = Task(
        "Rendre le projet", "Dépôt GitHub", log_day, Signifier.PRIORITY
    )
    assert task.signifier == Signifier.PRIORITY
    assert task.format_line() == "* • Rendre le projet"
    assert "* • Rendre le projet" in str(task)

    note = Note("Architecture", "Ajouter logging", log_day)
    assert note.signifier is None
    note.signifier = Signifier.IDEA
    assert note.format_line() == "! – Architecture"

    note.signifier = None
    assert note.format_line() == "– Architecture"

    event = Event(
        "Soutenance",
        "",
        log_day,
        date(2026, 12, 16),
        time(10, 0),
        Signifier.PRIORITY,
    )
    assert event.format_line() == "* ○ Soutenance (2026-12-16 à 10:00)"


def test_invalid_signifier_raises():
    """Vérifie qu'un signifiant invalide lève InvalidSignifierError."""
    log_day = date(2026, 12, 12)
    with pytest.raises(InvalidSignifierError):
        Task("Tâche", "", log_day, signifier="*")

    note = Note("Note", "", log_day)
    with pytest.raises(InvalidSignifierError):
        note.signifier = "!"
