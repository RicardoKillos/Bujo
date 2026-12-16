import pytest
from datetime import date, datetime, time

from main.entries import Entry, Task, Event, Note, TaskStatus, Signifier
from main.exceptions import (
    EmptyNameError,
    InvalidDateError,
    InvalidSignifierError,
    InvalidTaskTransitionError,
)


# --------------------------------------------------
# TESTS DE LA CLASSE ENTRY
# --------------------------------------------------

def test_entry_is_abstract():
    with pytest.raises(TypeError):
        Entry("Test", "Description", date.today())


def test_entry_creation_with_note():
    note = Note("Test", "Description", date.today())

    assert note.name == "Test"
    assert note.description == "Description"
    assert note.log_date == date.today()


def test_entry_name_is_stripped():
    note = Note("  Test  ", "Description", date.today())

    assert note.name == "Test"


def test_entry_empty_name():
    with pytest.raises(EmptyNameError):
        Note("", "Description", date.today())


def test_entry_name_only_spaces():
    with pytest.raises(EmptyNameError):
        Note("   ", "Description", date.today())


def test_entry_invalid_date():
    with pytest.raises(InvalidDateError):
        Note("Test", "Description", datetime.now())


def test_entry_unique_ids():
    note1 = Note("Test 1", "Description", date.today())
    note2 = Note("Test 2", "Description", date.today())

    assert note1.id != note2.id


def test_entry_creation_date():
    note = Note("Test", "Description", date.today())

    assert isinstance(note.creation_date, datetime)


def test_entry_move_to_log():
    note = Note("Test", "Description", date.today())
    new_date = date(2026, 12, 20)

    note.move_to_log(new_date)

    assert note.log_date == new_date


def test_entry_move_to_log_invalid_date():
    note = Note("Test", "Description", date.today())

    with pytest.raises(InvalidDateError):
        note.move_to_log(datetime.now())


def test_entry_signifier():
    note = Note(
        "Test",
        "Description",
        date.today(),
        Signifier.PRIORITY
    )

    assert note.signifier == Signifier.PRIORITY


def test_entry_signifier_setter():
    note = Note("Test", "Description", date.today())

    note.signifier = Signifier.IDEA

    assert note.signifier == Signifier.IDEA


def test_entry_signifier_can_be_removed():
    note = Note("Test", "Description", date.today(), Signifier.IDEA)

    note.signifier = None

    assert note.signifier is None


def test_entry_invalid_signifier():
    with pytest.raises(InvalidSignifierError):
        Note("Test", "Description", date.today(), "*")


def test_entry_invalid_signifier_setter():
    note = Note("Test", "Description", date.today())

    with pytest.raises(InvalidSignifierError):
        note.signifier = "*"


def test_entry_prefix_without_signifier():
    note = Note("Test", "Description", date.today())

    assert note.prefix() == "–"


def test_entry_prefix_with_signifier():
    note = Note("Test", "Description", date.today(), Signifier.PRIORITY)

    assert note.prefix() == "* –"


def test_entry_format_line():
    note = Note("Test", "Description", date.today())

    assert note.format_line() == "– Test"


def test_entry_str():
    note = Note("Test", "Description", date.today())

    assert str(note) == "– Test\n  Description : Description"


# --------------------------------------------------
# TESTS DE LA CLASSE TASK
# --------------------------------------------------

def test_task_creation():
    task = Task("Faire les courses", "Acheter du pain", date.today())

    assert task.name == "Faire les courses"
    assert task.description == "Acheter du pain"
    assert task.status == TaskStatus.TODO


def test_task_initial_symbol():
    task = Task("Test", "Description", date.today())

    assert task.symbol() == "•"


def test_task_mark_as_completed():
    task = Task("Test", "Description", date.today())

    task.mark_as_completed()

    assert task.status == TaskStatus.DONE
    assert task.symbol() == "×"


def test_task_mark_as_migrated():
    task = Task("Test", "Description", date.today())

    task.mark_as_migrated()

    assert task.status == TaskStatus.MIGRATED
    assert task.symbol() == ">"


def test_task_mark_as_scheduled():
    task = Task("Test", "Description", date.today())

    task.mark_as_scheduled()

    assert task.status == TaskStatus.SCHEDULED
    assert task.symbol() == "<"


def test_task_mark_as_cancelled():
    task = Task("Test", "Description", date.today())

    task.mark_as_cancelled()

    assert task.status == TaskStatus.CANCELLED
    assert task.symbol() == "~"


def test_task_mark_as_todo():
    task = Task("Test", "Description", date.today())

    task.mark_as_completed()
    task.mark_as_todo()

    assert task.status == TaskStatus.TODO
    assert task.symbol() == "•"


def test_task_cancelled_cannot_be_completed():
    task = Task("Test", "Description", date.today())
    task.mark_as_cancelled()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_completed()


def test_task_only_todo_can_be_migrated():
    task = Task("Test", "Description", date.today())
    task.mark_as_completed()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_migrated()


def test_task_only_todo_can_be_scheduled():
    task = Task("Test", "Description", date.today())
    task.mark_as_completed()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_scheduled()


def test_task_completed_cannot_be_cancelled():
    task = Task("Test", "Description", date.today())
    task.mark_as_completed()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_cancelled()


def test_task_already_cancelled_cannot_be_cancelled():
    task = Task("Test", "Description", date.today())
    task.mark_as_cancelled()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_cancelled()


def test_task_cancelled_cannot_be_migrated():
    task = Task("Test", "Description", date.today())
    task.mark_as_cancelled()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_migrated()


def test_task_cancelled_cannot_be_scheduled():
    task = Task("Test", "Description", date.today())
    task.mark_as_cancelled()

    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_scheduled()


def test_task_str():
    task = Task("Faire les courses", "Acheter du pain", date.today())

    result = str(task)

    assert "• Faire les courses" in result
    assert "Description : Acheter du pain" in result
    assert "Statut : À faire" in result


# --------------------------------------------------
# TESTS DE LA CLASSE EVENT
# --------------------------------------------------

def test_event_creation():
    event_date = date(2026, 12, 20)

    event = Event(
        "Anniversaire",
        "Anniversaire de Paul",
        date.today(),
        event_date
    )

    assert event.name == "Anniversaire"
    assert event.event_date == event_date
    assert event.event_time is None


def test_event_creation_with_time():
    event_time = time(14, 30)

    event = Event(
        "Rendez-vous",
        "Chez le médecin",
        date.today(),
        date(2026, 12, 20),
        event_time
    )

    assert event.event_time == event_time


def test_event_invalid_date():
    with pytest.raises(InvalidDateError):
        Event(
            "Test",
            "Description",
            date.today(),
            datetime.now()
        )


def test_event_invalid_time():
    with pytest.raises(InvalidDateError):
        Event(
            "Test",
            "Description",
            date.today(),
            date.today(),
            "14:30"
        )


def test_event_symbol():
    event = Event(
        "Test",
        "Description",
        date.today(),
        date.today()
    )

    assert event.symbol() == "○"


def test_event_format_line_without_time():
    event = Event(
        "Anniversaire",
        "Description",
        date.today(),
        date(2026, 12, 20)
    )

    assert event.format_line() == "○ Anniversaire (2026-12-20)"


def test_event_format_line_with_time():
    event = Event(
        "Rendez-vous",
        "Description",
        date.today(),
        date(2026, 12, 20),
        time(14, 30)
    )

    assert event.format_line() == "○ Rendez-vous (2026-12-20 à 14:30)"


def test_event_str():
    event = Event(
        "Anniversaire",
        "Description",
        date.today(),
        date(2026, 12, 20)
    )

    result = str(event)

    assert "○ Anniversaire" in result
    assert "Description : Description" in result
    assert "Date : 2026-12-20" in result


# --------------------------------------------------
# TESTS DE LA CLASSE NOTE
# --------------------------------------------------

def test_note_creation():
    note = Note("Idée", "Une nouvelle idée", date.today())

    assert note.name == "Idée"
    assert note.description == "Une nouvelle idée"


def test_note_symbol():
    note = Note("Idée", "Description", date.today())

    assert note.symbol() == "–"


def test_note_str():
    note = Note("Idée", "Une nouvelle idée", date.today())

    result = str(note)

    assert "– Idée" in result
    assert "Description : Une nouvelle idée" in result


def test_note_with_signifier():
    note = Note(
        "Idée",
        "Description",
        date.today(),
        Signifier.IDEA
    )

    assert str(note).startswith("! – Idée")


# --------------------------------------------------
# TESTS DES ENUMERATIONS
# --------------------------------------------------

def test_task_status_values():
    assert TaskStatus.TODO.value == "À faire"
    assert TaskStatus.DONE.value == "Terminée"
    assert TaskStatus.MIGRATED.value == "Migrée"
    assert TaskStatus.SCHEDULED.value == "Planifiée"
    assert TaskStatus.CANCELLED.value == "Abandonnée"


def test_signifier_values():
    assert Signifier.PRIORITY.value == "*"
    assert Signifier.IDEA.value == "!"
