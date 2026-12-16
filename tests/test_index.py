import pytest
from datetime import date, datetime

from main.index import Index
from main.entries import Task, Event, Note, Signifier
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidSignifierError,
)


@pytest.fixture
def index():
    return Index()


@pytest.fixture
def sample_entries():
    log_date = date(2026, 12, 16)

    task = Task(
        "Faire les courses",
        "Acheter du pain et du lait",
        log_date,
        Signifier.PRIORITY
    )

    event = Event(
        "Rendez-vous",
        "Rendez-vous chez le médecin",
        log_date,
        date(2026, 12, 20),
        signifier=Signifier.IDEA
    )

    note = Note(
        "Idée de projet",
        "Créer une application Python",
        date(2026, 12, 17)
    )

    return task, event, note


def test_create_index(index):
    assert isinstance(index, Index)


def test_empty_index(index):
    assert index.is_empty is True
    assert index.count == 0
    assert len(index) == 0
    assert index.entries == []


def test_add_entry(index, sample_entries):
    task, _, _ = sample_entries

    index.add_entry(task)

    assert index.count == 1
    assert index.is_empty is False
    assert task in index.entries


def test_add_multiple_entries(index, sample_entries):
    for entry in sample_entries:
        index.add_entry(entry)

    assert index.count == 3
    assert len(index) == 3


def test_add_invalid_entry(index):
    with pytest.raises(InvalidEntryTypeError):
        index.add_entry("Ceci n'est pas une entrée")


def test_add_duplicate_entry(index, sample_entries):
    task, _, _ = sample_entries

    index.add_entry(task)

    with pytest.raises(EntryAlreadyExistsError):
        index.add_entry(task)

    assert index.count == 1


def test_get_entry(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    result = index.get_entry(task.id)

    assert result is task


def test_get_entry_not_found(index):
    with pytest.raises(EntryNotFoundError):
        index.get_entry("identifiant-inexistant")


def test_get_entry_invalid_id(index):
    with pytest.raises(EntryNotFoundError):
        index.get_entry(None)


def test_remove_entry(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    index.remove_entry(task.id)

    assert index.count == 0
    assert index.is_empty is True


def test_remove_entry_not_found(index):
    with pytest.raises(EntryNotFoundError):
        index.remove_entry("identifiant-inexistant")


def test_remove_entry_invalid_id(index):
    with pytest.raises(EntryNotFoundError):
        index.remove_entry(None)


def test_remove_entry_updates_date_index(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    index.remove_entry(task.id)

    assert index.search_by_date(task.log_date) == []
    assert task.log_date not in index._by_date


def test_remove_entry_updates_type_index(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    index.remove_entry(task.id)

    assert index.search_by_type(Task) == []
    assert Task not in index._by_type


def test_remove_entry_updates_signifier_index(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    index.remove_entry(task.id)

    assert index.search_by_signifier(Signifier.PRIORITY) == []
    assert Signifier.PRIORITY not in index._by_signifier


def test_remove_one_entry_keeps_other_entries(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    index.remove_entry(task.id)

    assert index.count == 2
    assert event in index.entries
    assert note in index.entries


def test_search_by_date(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_date(date(2026, 12, 16))

    assert len(results) == 2
    assert task in results
    assert event in results


def test_search_by_date_no_result(index):
    results = index.search_by_date(date(2026, 12, 16))

    assert results == []


def test_search_by_date_invalid_date(index):
    with pytest.raises(InvalidDateError):
        index.search_by_date(datetime.now())


def test_search_by_date_invalid_type(index):
    with pytest.raises(InvalidDateError):
        index.search_by_date("2026-12-16")


def test_search_by_type_task(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_type(Task)

    assert results == [task]


def test_search_by_type_event(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_type(Event)

    assert results == [event]


def test_search_by_type_note(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_type(Note)

    assert results == [note]


def test_search_by_type_no_result(index):
    assert index.search_by_type(Task) == []


def test_search_by_type_invalid_type(index):
    with pytest.raises(InvalidEntryTypeError):
        index.search_by_type(str)


def test_search_by_type_invalid_object(index):
    with pytest.raises(InvalidEntryTypeError):
        index.search_by_type("Task")


def test_search_by_signifier_priority(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_signifier(Signifier.PRIORITY)

    assert results == [task]


def test_search_by_signifier_idea(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_signifier(Signifier.IDEA)

    assert results == [event]


def test_search_by_signifier_no_result(index):
    assert index.search_by_signifier(Signifier.PRIORITY) == []


def test_search_by_signifier_invalid(index):
    with pytest.raises(InvalidSignifierError):
        index.search_by_signifier("*")


def test_search_by_keyword_in_name(index, sample_entries):
    task, event, note = sample_entries

    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_keyword("courses")

    assert results == [task]


def test_search_by_keyword_case_insensitive(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    results = index.search_by_keyword("COURSES")

    assert results == [task]


def test_search_by_keyword_no_result(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    results = index.search_by_keyword("inexistant")

    assert results == []


def test_search_by_keyword_empty(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    assert index.search_by_keyword("") == []
    assert index.search_by_keyword("   ") == []


def test_search_by_keyword_empty_description(index):
    task = Task("Test", "", date.today())
    index.add_entry(task)

    results = index.search_by_keyword("test")

    assert results == [task]


def test_entries_returns_list(index, sample_entries):
    task, _, _ = sample_entries
    index.add_entry(task)

    assert isinstance(index.entries, list)


def test_count_after_add_and_remove(index, sample_entries):
    task, event, _ = sample_entries

    index.add_entry(task)
    index.add_entry(event)

    assert index.count == 2

    index.remove_entry(task.id)

    assert index.count == 1


def test_len_after_add_and_remove(index, sample_entries):
    task, _, _ = sample_entries

    index.add_entry(task)
    assert len(index) == 1

    index.remove_entry(task.id)
    assert len(index) == 0


def test_search_by_date_range(index, sample_entries):
    """Vérifie la recherche sur une plage de dates et ses erreurs."""
    task, event, note = sample_entries
    index.add_entry(task)
    index.add_entry(event)
    index.add_entry(note)

    results = index.search_by_date_range(
        date(2026, 12, 16), date(2026, 12, 17)
    )
    assert len(results) == 3

    only_second_day = index.search_by_date_range(
        date(2026, 12, 17), date(2026, 12, 20)
    )
    assert only_second_day == [note]

    with pytest.raises(InvalidDateError):
        index.search_by_date_range("2026-12-16", date(2026, 12, 17))
    with pytest.raises(InvalidDateError):
        index.search_by_date_range(datetime.now(), date(2026, 12, 17))
    with pytest.raises(InvalidDateError):
        index.search_by_date_range(date(2026, 12, 18), date(2026, 12, 16))
