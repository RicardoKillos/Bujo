from datetime import date, time

import pytest

from main.entries import Task, Event, TaskStatus
from main.exeptions import (
    EmptyNameError,
    InvalidDateError,
    InvalidTaskTransitionError,
)


def test_task_creation() -> None:
    task = Task("Faire les courses", "Acheter du lait", date.today())

    assert task.name == "Faire les courses"
    assert task.status == TaskStatus.TODO


def test_task_migration():
    task = Task("Faire les courses", "", date.today())

    task.mark_as_migrated()

    assert task.status == TaskStatus.MIGRATED


def test_task_scheduling():
    task = Task("Rendez-vous", "", date.today())

    task.mark_as_scheduled()

    assert task.status == TaskStatus.SCHEDULED


def test_task_cancellation():
    task = Task("Acheter un cadeau", "", date.today())

    task.mark_as_cancelled()

    assert task.status == TaskStatus.CANCELLED


def test_cancelled_task_cannot_be_completed():
    task = Task("Acheter un cadeau", "", date.today())
    task.mark_as_cancelled()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_completed()


def test_empty_name_is_rejected():
    with pytest.raises(EmptyNameError):
        Task("   ", "", date.today())


def test_invalid_log_date_is_rejected():
    with pytest.raises(InvalidDateError):
        Task("Faire les courses", "", "10/12/2026")


def test_event_with_date_and_time():
    event = Event(
        "Rendez-vous",
        "Chez le médecin",
        date.today(),
        date(2026, 12, 15),
        time(14, 30),
    )

    assert event.event_date == date(2026, 12, 15)
    assert event.event_time == time(14, 30)


def test_event_without_time():
    event = Event(
        "Anniversaire",
        "Anniversaire d'un ami",
        date.today(),
        date(2026, 12, 15),
    )

    assert event.event_time is None


def test_invalid_event_time_is_rejected():
    with pytest.raises(InvalidDateError):
        Event(
            "Rendez-vous",
            "",
            date.today(),
            date(2026, 12, 15),
            "14h30",
        )


def test_migrated_task_can_be_cancelled():
    task = Task("Faire les courses", "", date.today())

    task.mark_as_migrated()
    task.mark_as_cancelled()

    assert task.status == TaskStatus.CANCELLED


def test_scheduled_task_can_be_cancelled():
    task = Task("Rendez-vous", "", date.today())

    task.mark_as_scheduled()
    task.mark_as_cancelled()

    assert task.status == TaskStatus.CANCELLED
