"""Tests unitaires pour la classe DailyLog."""

from datetime import date, datetime

import pytest

from main.daily_log import DailyLog
from main.entries import Event, Note, Signifier, Task
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


def test_daily_log_init_and_invalid_date():
    """Vérifie l'initialisation d'un DailyLog et le rejet des dates."""
    day = date(2026, 12, 12)
    daily = DailyLog(day)
    assert daily.log_date == day
    assert len(daily) == 0
    assert "(Aucune entrée)" in str(daily)

    with pytest.raises(InvalidDateError):
        DailyLog("2026-12-12")
    with pytest.raises(InvalidDateError):
        DailyLog(datetime(2026, 12, 12, 10, 0))


def test_daily_log_add_get_remove_and_errors():
    """Vérifie l'ajout, la récupération, la suppression et les erreurs."""
    day = date(2026, 12, 12)
    daily = DailyLog(day)
    task = Task("Finir niveau 2", "", day, Signifier.PRIORITY)

    entry_id = daily.add_entry(task)
    assert entry_id == task.id
    assert len(daily) == 1
    assert daily.get_entry(entry_id) is task

    with pytest.raises(InvalidEntryTypeError):
        daily.add_entry("pas une entrée")
    with pytest.raises(InvalidDateError):
        daily.add_entry(Task("Autre jour", "", date(2026, 12, 13)))
    with pytest.raises(EntryAlreadyExistsError):
        daily.add_entry(task)
    with pytest.raises(EntryNotFoundError):
        daily.get_entry("")
    with pytest.raises(EntryNotFoundError):
        daily.get_entry("inconnu")

    daily.remove_entry(entry_id)
    assert len(daily) == 0
    with pytest.raises(EntryNotFoundError):
        daily.remove_entry(entry_id)


def test_daily_log_filters_and_render():
    """Vérifie les filtres par type et l'affichage rapid logging."""
    day = date(2026, 12, 12)
    daily = DailyLog(day)
    t1 = Task("À faire", "", day, Signifier.PRIORITY)
    t2 = Task("Faite", "", day)
    t2.mark_as_completed()
    event = Event("Réunion", "", day, day)
    note = Note("Idée", "", day, Signifier.IDEA)

    for entry in (t1, t2, event, note):
        daily.add_entry(entry)

    assert daily.list_entries() == [t1, t2, event, note]
    assert daily.list_tasks() == [t1, t2]
    assert daily.list_pending_tasks() == [t1]
    assert daily.list_events() == [event]
    assert daily.list_notes() == [note]

    rendered = daily.render()
    assert "=== Daily Log : 2026-12-12 ===" in rendered
    assert "* • À faire" in rendered
    assert "× Faite" in rendered
    assert "○ Réunion (2026-12-12)" in rendered
    assert "! – Idée" in rendered
