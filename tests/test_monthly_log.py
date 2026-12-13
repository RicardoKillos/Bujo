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
