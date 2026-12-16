import pytest

from datetime import date, datetime
from pathlib import Path

from main.daily_log import DailyLog
from main.entries import Note, Task, Event
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


def test_create_daily_log():
    daily_log = DailyLog(date.today())

    assert daily_log.log_date == date.today()
    assert len(daily_log) == 0


def test_create_daily_log_invalid_date():
    with pytest.raises(InvalidDateError):
        DailyLog("2026-12-16")


def test_create_daily_log_datetime():
    with pytest.raises(InvalidDateError):
        DailyLog(datetime.now())


def test_add_entry():
    today = date.today()
    daily_log = DailyLog(today)

    entry = Note("Courses", "Acheter du lait", today)

    entry_id = daily_log.add_entry(entry)

    assert entry_id == entry.id
    assert len(daily_log) == 1


def test_add_invalid_entry():
    daily_log = DailyLog(date.today())

    with pytest.raises(InvalidEntryTypeError):
        daily_log.add_entry("Courses")


def test_add_entry_invalid_date():
    daily_log = DailyLog(date.today())

    entry = Note(
        "Courses",
        "Acheter du lait",
        date(2026, 1, 1)
    )

    with pytest.raises(InvalidDateError):
        daily_log.add_entry(entry)


def test_add_duplicate_entry():
    today = date.today()
    daily_log = DailyLog(today)

    entry = Note("Courses", "Acheter du lait", today)

    daily_log.add_entry(entry)

    with pytest.raises(EntryAlreadyExistsError):
        daily_log.add_entry(entry)


def test_get_entry():
    today = date.today()
    daily_log = DailyLog(today)

    entry = Note("Courses", "Acheter du lait", today)

    daily_log.add_entry(entry)

    result = daily_log.get_entry(entry.id)

    assert result == entry


def test_get_entry_not_found():
    daily_log = DailyLog(date.today())

    with pytest.raises(EntryNotFoundError):
        daily_log.get_entry("12345")


def test_get_entry_invalid_id():
    daily_log = DailyLog(date.today())

    with pytest.raises(EntryNotFoundError):
        daily_log.get_entry("")


def test_remove_entry():
    today = date.today()
    daily_log = DailyLog(today)

    entry = Note("Courses", "Acheter du lait", today)

    daily_log.add_entry(entry)
    daily_log.remove_entry(entry.id)

    assert len(daily_log) == 0


def test_remove_entry_not_found():
    daily_log = DailyLog(date.today())

    with pytest.raises(EntryNotFoundError):
        daily_log.remove_entry("12345")


def test_list_entries():
    today = date.today()
    daily_log = DailyLog(today)

    note = Note("Courses", "Acheter du lait", today)
    task = Task("Sport", "Faire du sport", today)

    daily_log.add_entry(note)
    daily_log.add_entry(task)

    entries = daily_log.list_entries()

    assert len(entries) == 2
    assert note in entries
    assert task in entries


def test_list_tasks():
    today = date.today()
    daily_log = DailyLog(today)

    task = Task("Sport", "Faire du sport", today)
    note = Note("Courses", "Acheter du lait", today)

    daily_log.add_entry(task)
    daily_log.add_entry(note)

    tasks = daily_log.list_tasks()

    assert len(tasks) == 1
    assert task in tasks


def test_list_pending_tasks():
    today = date.today()
    daily_log = DailyLog(today)

    task1 = Task("Sport", "Faire du sport", today)
    task2 = Task("Travail", "Finir le projet", today)

    task2.mark_as_completed()

    daily_log.add_entry(task1)
    daily_log.add_entry(task2)

    pending_tasks = daily_log.list_pending_tasks()

    assert len(pending_tasks) == 1
    assert task1 in pending_tasks


def test_list_events():
    today = date.today()
    daily_log = DailyLog(today)

    event = Event(
        "Rendez-vous",
        "Rendez-vous médical",
        today,
        today
    )

    note = Note("Courses", "Acheter du lait", today)

    daily_log.add_entry(event)
    daily_log.add_entry(note)

    events = daily_log.list_events()

    assert len(events) == 1
    assert event in events


def test_list_notes():
    today = date.today()
    daily_log = DailyLog(today)

    note = Note("Courses", "Acheter du lait", today)
    task = Task("Sport", "Faire du sport", today)

    daily_log.add_entry(note)
    daily_log.add_entry(task)

    notes = daily_log.list_notes()

    assert len(notes) == 1
    assert note in notes


def test_render_empty_daily_log():
    today = date.today()
    daily_log = DailyLog(today)

    result = daily_log.render()

    assert "Daily Log" in result
    assert "(Aucune entrée)" in result


def test_render_daily_log():
    today = date.today()
    daily_log = DailyLog(today)

    note = Note("Courses", "Acheter du lait", today)

    daily_log.add_entry(note)

    result = daily_log.render()

    assert "Daily Log" in result
    assert "Courses" in result


def test_str_daily_log():
    today = date.today()
    daily_log = DailyLog(today)

    result = str(daily_log)

    assert result == daily_log.render()


def test_len_daily_log():
    today = date.today()
    daily_log = DailyLog(today)

    daily_log.add_entry(
        Note("Courses", "Acheter du lait", today)
    )

    daily_log.add_entry(
        Task("Sport", "Faire du sport", today)
    )

    assert len(daily_log) == 2


def test_export_markdown_daily_log(tmp_path: Path):
    """Vérifie l'export Markdown d'un DailyLog vide et rempli."""
    day = date(2026, 12, 16)
    daily_log = DailyLog(day)
    assert "*Aucune entrée.*" in daily_log.export_markdown()

    daily_log.add_entry(Note("Idée", "Tester Markdown", day))
    out_file = tmp_path / "daily.md"
    md = daily_log.export_markdown(out_file)

    assert "## Daily Log : 2026-12-16" in md
    assert "- – Idée" in md
    assert out_file.read_text(encoding="utf-8") == md
