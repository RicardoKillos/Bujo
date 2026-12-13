"""Tests unitaires pour la classe MonthlyLog."""

from datetime import date, datetime

import pytest

from main.entries import Event, Note, Signifier, Task
from main.exceptions import (
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)
from main.monthly_log import MonthlyLog

def test_monthly_log_init_and_invalid_params():
    """Vérifie l'initialisation d'un MonthlyLog et les validations."""
    monthly = MonthlyLog(2026, 12)
    assert monthly.year == 2026
    assert monthly.month == 12
    assert len(monthly) == 0
    assert "(Aucune entrée)" in str(monthly)

    with pytest.raises(InvalidDateError):
        MonthlyLog(0, 12)
    with pytest.raises(InvalidDateError):
        MonthlyLog(True, 12)
    with pytest.raises(InvalidDateError):
        MonthlyLog(2026, 13)
    with pytest.raises(InvalidDateError):
        MonthlyLog(2026, False)

def test_monthly_log_entries_and_daily_organization():
    """Vérifie l'organisation en DailyLogs, le calendrier et les filtres."""
    monthly = MonthlyLog(2026, 12)
    d1 = date(2026, 12, 5)
    d2 = date(2026, 12, 16)

    t1 = Task("Préparer démo", "", d2, Signifier.PRIORITY)
    t2 = Task("Lire sujet", "", d1)
    t2.mark_as_completed()
    event = Event("Soutenance", "", d2, d2)
    note = Note("Astuce", "", d1, Signifier.IDEA)

    for entry in (t1, t2, event, note):
        monthly.add_entry(entry)

    for entry in (t1, t2, event, note):
        monthly.add_entry(entry)

    assert len(monthly) == 4
    assert [dl.log_date for dl in monthly.list_daily_logs()] == [d1, d2]
    assert len(monthly.get_daily_log(d1)) == 2
    assert len(monthly.get_daily_log(date(2026, 12, 20))) == 0

    cal = monthly.calendar_entries()
    assert list(cal.keys()) == [d1, d2]
    assert monthly.list_tasks() == [t2, t1]
    assert monthly.list_pending_tasks() == [t1]
    assert monthly.list_events() == [event]
    assert monthly.list_notes() == [note]

    rendered = str(monthly)
    assert "=== Monthly Log : 2026-12 ===" in rendered
    assert "Calendrier :" in rendered
    assert "Tâches du mois :" in rendered

def test_monthly_log_get_remove_and_errors():
    """Vérifie la recherche, la suppression et les cas d'erreur."""
    monthly = MonthlyLog(2026, 12)
    day = date(2026, 12, 10)
    note = Note("Mémo", "", day)
    note_id = monthly.add_entry(note)

    assert monthly.get_entry(note_id) is note
    monthly.remove_entry(note_id)
    assert len(monthly) == 0
    assert monthly.list_daily_logs() == []

    with pytest.raises(InvalidEntryTypeError):
        monthly.add_entry("invalide")
    with pytest.raises(InvalidDateError):
        monthly.add_entry(Task("Hors mois", "", date(2027, 1, 1)))
    with pytest.raises(InvalidDateError):
        monthly.get_daily_log(date(2027, 1, 1))
    with pytest.raises(InvalidDateError):
        monthly.get_daily_log(datetime(2026, 12, 10, 9, 0))
    with pytest.raises(EntryNotFoundError):
        monthly.get_entry("")
    with pytest.raises(EntryNotFoundError):
        monthly.get_entry("inconnu")
    with pytest.raises(EntryNotFoundError):
        monthly.remove_entry("")
    with pytest.raises(EntryNotFoundError):
        monthly.remove_entry("inconnu")
