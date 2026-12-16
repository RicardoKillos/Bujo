"""Tests unitaires de la classe FutureLog."""

import pytest
from datetime import date

from main.entries import Task, Event, Note
from main.future_log import FutureLog
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


@pytest.fixture
def future_log():
    """Retourne un FutureLog vide."""
    return FutureLog()


@pytest.fixture
def task():
    """Retourne une tâche de test."""
    return Task(
        "Préparer le projet",
        "Terminer le dossier",
        date(2027, 1, 15),
    )


@pytest.fixture
def event():
    """Retourne un événement de test."""
    return Event(
        "Rendez-vous",
        "Réunion importante",
        date(2027, 2, 10),
        date(2027, 2, 15),
    )


@pytest.fixture
def note():
    """Retourne une note de test."""
    return Note(
        "Idée",
        "Une nouvelle idée de projet",
        date(2027, 3, 5),
    )


def test_future_log_init(future_log):
    """Teste l'initialisation du FutureLog."""
    assert len(future_log) == 0
    assert future_log.entries == []
    assert future_log.count == 0
    assert future_log.is_empty is True


def test_future_log_properties(future_log, task):
    """Teste les propriétés après ajout."""
    future_log.add_entry(task)

    assert future_log.entries == [task]
    assert future_log.count == 1
    assert future_log.is_empty is False


def test_add_entry(future_log, task):
    """Teste l'ajout d'une tâche."""
    result = future_log.add_entry(task)

    assert result == task.id
    assert len(future_log) == 1
    assert future_log.contains(task.id)


def test_add_multiple_entry_types(future_log, task, event, note):
    """Teste l'ajout de plusieurs types d'entrées."""
    future_log.add_entry(task)
    future_log.add_entry(event)
    future_log.add_entry(note)

    assert len(future_log) == 3
    assert future_log.contains(task.id)
    assert future_log.contains(event.id)
    assert future_log.contains(note.id)


def test_add_invalid_entry_type(future_log):
    """Vérifie le refus d'un objet qui n'est pas une Entry."""
    with pytest.raises(InvalidEntryTypeError):
        future_log.add_entry("Pas une entrée")


def test_add_duplicate_entry(future_log, task):
    """Vérifie qu'une entrée ne peut pas être ajoutée deux fois."""
    future_log.add_entry(task)

    with pytest.raises(EntryAlreadyExistsError):
        future_log.add_entry(task)

    assert len(future_log) == 1


def test_get_entry(future_log, task):
    """Teste la récupération d'une entrée par son identifiant."""
    future_log.add_entry(task)

    result = future_log.get_entry(task.id)

    assert result is task


def test_get_entry_not_found(future_log):
    """Vérifie l'erreur lorsqu'une entrée est introuvable."""
    with pytest.raises(EntryNotFoundError):
        future_log.get_entry("identifiant-inexistant")


def test_remove_entry(future_log, task):
    """Teste la suppression d'une entrée."""
    future_log.add_entry(task)

    result = future_log.remove_entry(task.id)

    assert result is task
    assert len(future_log) == 0
    assert future_log.is_empty is True
    assert future_log.contains(task.id) is False


def test_remove_entry_not_found(future_log):
    """Vérifie l'erreur lors de la suppression d'une entrée absente."""
    with pytest.raises(EntryNotFoundError):
        future_log.remove_entry("identifiant-inexistant")


def test_remove_entry_keeps_other_entries(future_log, task, event):
    """Vérifie que les autres entrées restent présentes."""
    future_log.add_entry(task)
    future_log.add_entry(event)

    future_log.remove_entry(task.id)

    assert len(future_log) == 1
    assert future_log.contains(event.id)


def test_contains_existing_entry(future_log, task):
    """Teste contains avec une entrée existante."""
    future_log.add_entry(task)

    assert future_log.contains(task.id) is True


def test_contains_missing_entry(future_log):
    """Teste contains avec un identifiant absent."""
    assert future_log.contains("inconnu") is False


def test_list_entries(future_log, task, event, note):
    """Teste la récupération de toutes les entrées."""
    future_log.add_entry(task)
    future_log.add_entry(event)
    future_log.add_entry(note)

    result = future_log.list_entries()

    assert len(result) == 3
    assert task in result
    assert event in result
    assert note in result


def test_list_entries_sorted_by_month(future_log):
    """Vérifie le classement chronologique des mois."""
    january = Task("Janvier", "", date(2027, 1, 10))
    march = Task("Mars", "", date(2027, 3, 10))
    february = Task("Février", "", date(2027, 2, 10))

    future_log.add_entry(march)
    future_log.add_entry(january)
    future_log.add_entry(february)

    result = future_log.list_entries()

    assert result == [january, february, march]


def test_list_entries_same_month(future_log):
    """Vérifie que plusieurs entrées du même mois sont conservées."""
    first = Task("Première tâche", "", date(2027, 1, 5))
    second = Task("Deuxième tâche", "", date(2027, 1, 20))

    future_log.add_entry(first)
    future_log.add_entry(second)

    result = future_log.list_entries()

    assert result == [first, second]


def test_get_entries_by_month(future_log, task, event):
    """Teste la récupération des entrées d'un mois."""
    future_log.add_entry(task)
    future_log.add_entry(event)

    result = future_log.get_entries_by_month(2027, 1)

    assert result == [task]


def test_get_entries_by_month_empty(future_log):
    """Teste la récupération d'un mois sans entrée."""
    result = future_log.get_entries_by_month(2027, 5)

    assert result == []


def test_get_entries_by_month_returns_copy(future_log, task):
    """Vérifie que la liste retournée est indépendante."""
    future_log.add_entry(task)

    result = future_log.get_entries_by_month(2027, 1)
    result.clear()

    assert future_log.contains(task.id)


@pytest.mark.parametrize("year", ["2027", None, 2027.5, True])
def test_get_entries_by_month_invalid_year(future_log, year):
    """Vérifie le refus d'une année invalide."""
    with pytest.raises(InvalidDateError):
        future_log.get_entries_by_month(year, 1)


@pytest.mark.parametrize("month", ["1", None, 1.5, True])
def test_get_entries_by_month_invalid_month(future_log, month):
    """Vérifie le refus d'un mois invalide."""
    with pytest.raises(InvalidDateError):
        future_log.get_entries_by_month(2027, month)


@pytest.mark.parametrize(
    "year, month",
    [(2027, 0), (2027, 13), (0, 1), (-1, 1)],
)
def test_get_entries_by_month_invalid_date(future_log, year, month):
    """Vérifie le refus des dates impossibles."""
    with pytest.raises(InvalidDateError):
        future_log.get_entries_by_month(year, month)


def test_len_empty(future_log):
    """Vérifie la longueur d'un FutureLog vide."""
    assert len(future_log) == 0


def test_len_multiple_entries(future_log, task, event, note):
    """Vérifie le nombre total d'entrées."""
    future_log.add_entry(task)
    future_log.add_entry(event)
    future_log.add_entry(note)

    assert len(future_log) == 3


def test_len_after_removal(future_log, task, event):
    """Vérifie la longueur après une suppression."""
    future_log.add_entry(task)
    future_log.add_entry(event)

    future_log.remove_entry(task.id)

    assert len(future_log) == 1
