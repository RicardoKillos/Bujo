"""Tests unitaires pour les entrées du Bullet Journal."""

from datetime import date, datetime, time

import pytest

from main.entries import Event, Note, Task, TaskStatus
from main.exceptions import (
    EmptyNameError,
    InvalidDateError,
    InvalidTaskTransitionError,
)

def test_new_task_is_todo():
    """Vérifie qu'une nouvelle tâche démarre au statut TODO."""
    task = Task("Courses", "Acheter du pain", date(2026, 12, 1))
    assert task.status == TaskStatus.TODO


def test_empty_name_raises():
    """Vérifie qu'un nom vide ou composé d'espaces lève EmptyNameError."""
    with pytest.raises(EmptyNameError):
        Task("   ", "desc", date(2026, 12, 1))


def test_two_tasks_have_different_ids():
    """Vérifie que deux tâches identiques ont des identifiants distincts."""
    t1 = Task("Courses", "", date(2026, 12, 1))
    t2 = Task("Courses", "", date(2026, 12, 1))
    assert t1.id != t2.id


def test_cannot_complete_abandoned_task():
    """Vérifie qu'on ne peut pas terminer une tâche abandonnée."""
    task = Task("Courses", "", date(2026, 12, 1))
    task._status = TaskStatus.CANCELLED
    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_completed()