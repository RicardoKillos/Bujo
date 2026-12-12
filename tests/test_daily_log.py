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
