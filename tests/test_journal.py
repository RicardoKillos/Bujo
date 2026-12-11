"""Tests unitaires pour le conteneur Journal."""

from datetime import date

import pytest

from main.entries import Event, Note, Task, TaskStatus
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidEntryTypeError,
)