import pytest
import json

from datetime import date, time
from pathlib import Path

from main.json_exporter import JSONExporter
from main.entries import Task, Event, Note, Signifier, TaskStatus
from main.exceptions import InvalidEntryTypeError
from main.daily_log import DailyLog


@pytest.fixture
def log_date():
    return date(2026, 12, 16)


@pytest.fixture
def daily_log(log_date):
    return DailyLog(log_date)


@pytest.fixture
def exporter(daily_log):
    return JSONExporter(daily_log)


@pytest.fixture
def sample_entries(log_date):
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
        time(14, 30),
        Signifier.IDEA
    )

    note = Note(
        "Idée de projet",
        "Créer une application Python",
        log_date
    )

    return task, event, note


def test_create_json_exporter(daily_log):
    exporter = JSONExporter(daily_log)

    assert exporter.journal is daily_log


def test_entry_to_dict_task(exporter, sample_entries):
    task, _, _ = sample_entries

    result = exporter.entry_to_dict(task)

    assert result["type"] == "Task"
    assert result["name"] == "Faire les courses"
    assert result["description"] == "Acheter du pain et du lait"
    assert result["log_date"] == "2026-12-16"
    assert result["signifier"] == "*"
    assert result["status"] == "TODO"
    assert result["id"] == task.id


def test_entry_to_dict_completed_task(exporter, sample_entries):
    task, _, _ = sample_entries
    task.mark_as_completed()

    result = exporter.entry_to_dict(task)

    assert result["status"] == "DONE"


def test_entry_to_dict_migrated_task(exporter, sample_entries):
    task, _, _ = sample_entries
    task.mark_as_migrated()

    result = exporter.entry_to_dict(task)

    assert result["status"] == "MIGRATED"


def test_entry_to_dict_scheduled_task(exporter, sample_entries):
    task, _, _ = sample_entries
    task.mark_as_scheduled()

    result = exporter.entry_to_dict(task)

    assert result["status"] == "SCHEDULED"


def test_entry_to_dict_cancelled_task(exporter, sample_entries):
    task, _, _ = sample_entries
    task.mark_as_cancelled()

    result = exporter.entry_to_dict(task)

    assert result["status"] == "CANCELLED"


def test_entry_to_dict_event(exporter, sample_entries):
    _, event, _ = sample_entries

    result = exporter.entry_to_dict(event)

    assert result["type"] == "Event"
    assert result["name"] == "Rendez-vous"
    assert result["event_date"] == "2026-12-20"
    assert result["event_time"] == "14:30:00"
    assert result["signifier"] == "!"


def test_entry_to_dict_event_without_time(exporter, log_date):
    event = Event(
        "Anniversaire",
        "Anniversaire de Paul",
        log_date,
        date(2026, 12, 20)
    )

    result = exporter.entry_to_dict(event)

    assert result["event_time"] is None


def test_entry_to_dict_note(exporter, sample_entries):
    _, _, note = sample_entries

    result = exporter.entry_to_dict(note)

    assert result["type"] == "Note"
    assert result["name"] == "Idée de projet"
    assert result["signifier"] is None


def test_entry_to_dict_invalid_entry(exporter):
    with pytest.raises(InvalidEntryTypeError):
        exporter.entry_to_dict("Ceci n'est pas une entrée")


def test_dict_to_entry_task(exporter):
    data = {
        "type": "Task",
        "name": "Faire les courses",
        "description": "Acheter du pain",
        "log_date": "2026-12-16",
        "signifier": "*",
        "status": "TODO"
    }

    result = exporter.dict_to_entry(data)

    assert isinstance(result, Task)
    assert result.name == "Faire les courses"
    assert result.status == TaskStatus.TODO
    assert result.signifier == Signifier.PRIORITY


def test_dict_to_entry_completed_task(exporter):
    data = {
        "type": "Task",
        "name": "Test",
        "description": "Description",
        "log_date": "2026-12-16",
        "status": "DONE"
    }

    result = exporter.dict_to_entry(data)

    assert result.status == TaskStatus.DONE


def test_dict_to_entry_migrated_task(exporter):
    data = {
        "type": "Task",
        "name": "Test",
        "description": "Description",
        "log_date": "2026-12-16",
        "status": "MIGRATED"
    }

    result = exporter.dict_to_entry(data)

    assert result.status == TaskStatus.MIGRATED


def test_dict_to_entry_scheduled_task(exporter):
    data = {
        "type": "Task",
        "name": "Test",
        "description": "Description",
        "log_date": "2026-12-16",
        "status": "SCHEDULED"
    }

    result = exporter.dict_to_entry(data)

    assert result.status == TaskStatus.SCHEDULED


def test_dict_to_entry_cancelled_task(exporter):
    data = {
        "type": "Task",
        "name": "Test",
        "description": "Description",
        "log_date": "2026-12-16",
        "status": "CANCELLED"
    }

    result = exporter.dict_to_entry(data)

    assert result.status == TaskStatus.CANCELLED


def test_dict_to_entry_task_default_status(exporter):
    data = {
        "type": "Task",
        "name": "Test",
        "description": "Description",
        "log_date": "2026-12-16"
    }

    result = exporter.dict_to_entry(data)

    assert result.status == TaskStatus.TODO


def test_dict_to_entry_event(exporter):
    data = {
        "type": "Event",
        "name": "Rendez-vous",
        "description": "Chez le médecin",
        "log_date": "2026-12-16",
        "event_date": "2026-12-20",
        "event_time": "14:30:00",
        "signifier": "!"
    }

    result = exporter.dict_to_entry(data)

    assert isinstance(result, Event)
    assert result.name == "Rendez-vous"
    assert result.event_date == date(2026, 12, 20)
    assert result.event_time == time(14, 30)
    assert result.signifier == Signifier.IDEA


def test_dict_to_entry_event_without_time(exporter):
    data = {
        "type": "Event",
        "name": "Anniversaire",
        "description": "Anniversaire de Paul",
        "log_date": "2026-12-16",
        "event_date": "2026-12-20",
        "event_time": None
    }

    result = exporter.dict_to_entry(data)

    assert isinstance(result, Event)
    assert result.event_time is None


def test_dict_to_entry_note(exporter):
    data = {
        "type": "Note",
        "name": "Idée",
        "description": "Une nouvelle idée",
        "log_date": "2026-12-16",
        "signifier": None
    }

    result = exporter.dict_to_entry(data)

    assert isinstance(result, Note)
    assert result.name == "Idée"
    assert result.description == "Une nouvelle idée"


def test_dict_to_entry_unknown_type(exporter):
    data = {
        "type": "Unknown",
        "name": "Test",
        "log_date": "2026-12-16"
    }

    with pytest.raises(InvalidEntryTypeError):
        exporter.dict_to_entry(data)


def test_export_to_dict_empty_journal(exporter):
    result = exporter.export_to_dict()

    assert result == {"entries": []}


def test_export_to_dict_with_entries(
    exporter,
    daily_log,
    sample_entries
):
    for entry in sample_entries:
        daily_log.add_entry(entry)

    result = exporter.export_to_dict()

    assert len(result["entries"]) == 3


def test_export_to_dict_contains_all_types(
    exporter,
    daily_log,
    sample_entries
):
    for entry in sample_entries:
        daily_log.add_entry(entry)

    result = exporter.export_to_dict()

    types = [entry["type"] for entry in result["entries"]]

    assert "Task" in types
    assert "Event" in types
    assert "Note" in types


def test_save_to_json(
    exporter,
    daily_log,
    sample_entries,
    tmp_path
):
    for entry in sample_entries:
        daily_log.add_entry(entry)

    filepath = tmp_path / "journal.json"

    exporter.save_to_json(filepath)

    assert filepath.exists()

    data = json.loads(filepath.read_text(encoding="utf-8"))

    assert len(data["entries"]) == 3


def test_save_to_json_with_string_path(
    exporter,
    tmp_path
):
    filepath = str(tmp_path / "journal.json")

    exporter.save_to_json(filepath)

    assert Path(filepath).exists()


def test_save_to_json_empty_journal(exporter, tmp_path):
    filepath = tmp_path / "empty.json"

    exporter.save_to_json(filepath)

    data = json.loads(filepath.read_text(encoding="utf-8"))

    assert data == {"entries": []}


def test_load_from_json(
    daily_log,
    log_date,
    sample_entries,
    tmp_path
):
    source_log = DailyLog(log_date)

    for entry in sample_entries:
        source_log.add_entry(entry)

    source_exporter = JSONExporter(source_log)

    filepath = tmp_path / "journal.json"
    source_exporter.save_to_json(filepath)

    destination_log = DailyLog(log_date)
    destination_exporter = JSONExporter(destination_log)

    destination_exporter.load_from_json(filepath)

    assert len(destination_log) == 3


def test_load_from_json_preserves_task_status(
    log_date,
    tmp_path
):
    source_log = DailyLog(log_date)

    task = Task("Test", "Description", log_date)
    task.mark_as_completed()

    source_log.add_entry(task)

    filepath = tmp_path / "journal.json"

    JSONExporter(source_log).save_to_json(filepath)

    destination_log = DailyLog(log_date)

    JSONExporter(destination_log).load_from_json(filepath)

    loaded_task = destination_log.list_tasks()[0]

    assert loaded_task.status == TaskStatus.DONE


def test_load_from_json_preserves_event_time(
    log_date,
    tmp_path
):
    source_log = DailyLog(log_date)

    event = Event(
        "Rendez-vous",
        "Description",
        log_date,
        date(2026, 12, 20),
        time(14, 30)
    )

    source_log.add_entry(event)

    filepath = tmp_path / "journal.json"

    JSONExporter(source_log).save_to_json(filepath)

    destination_log = DailyLog(log_date)

    JSONExporter(destination_log).load_from_json(filepath)

    loaded_event = destination_log.list_events()[0]

    assert loaded_event.event_time == time(14, 30)


def test_load_from_json_empty_file_content(
    daily_log,
    tmp_path
):
    filepath = tmp_path / "empty.json"
    filepath.write_text('{"entries": []}', encoding="utf-8")

    JSONExporter(daily_log).load_from_json(filepath)

    assert len(daily_log) == 0


def test_load_from_json_missing_entries_key(
    daily_log,
    tmp_path
):
    filepath = tmp_path / "empty.json"
    filepath.write_text('{}', encoding="utf-8")

    JSONExporter(daily_log).load_from_json(filepath)

    assert len(daily_log) == 0


def test_json_is_valid(
    exporter,
    daily_log,
    sample_entries
):
    for entry in sample_entries:
        daily_log.add_entry(entry)

    result = exporter.export_to_dict()

    json_string = json.dumps(result, ensure_ascii=False)

    assert isinstance(json_string, str)
    assert json.loads(json_string) == result
