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
