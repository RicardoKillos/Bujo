"""Alias de compatibilité vers le module exceptions."""

from .exceptions import (
    BujoError,
    EmptyNameError,
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidSignifierError,
    InvalidTaskTransitionError,
)

__all__ = [
    "BujoError",
    "EmptyNameError",
    "EntryAlreadyExistsError",
    "EntryNotFoundError",
    "InvalidDateError",
    "InvalidEntryTypeError",
    "InvalidSignifierError",
    "InvalidTaskTransitionError",
]
