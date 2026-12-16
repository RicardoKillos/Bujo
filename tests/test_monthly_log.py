import pytest
from datetime import date, datetime
from pathlib import Path

from main.monthly_log import MonthlyLog
from main.daily_log import DailyLog
from main.entries import Task, Event, Note
from main.exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


@pytest.fixture
def monthly_log():
    return MonthlyLog(2026, 12)


@pytest.fixture
def daily_logs():
    log1 = DailyLog(date(2026, 12, 1))
    log2 = DailyLog(date(2026, 12, 15))
    log3 = DailyLog(date(2026, 12, 20))

    return log1, log2, log3


@pytest.fixture
def sample_entries():
    log_date = date(2026, 12, 1)

    task = Task(
        "Faire les courses",
        "Acheter du pain",
        log_date
    )

    event = Event(
        "Rendez-vous",
        "Chez le médecin",
        log_date,
        date(2026, 12, 5)
    )

    note = Note(
        "Idée",
        "Créer une application",
        log_date
    )

    return task, event, note


def test_create_monthly_log():
    log = MonthlyLog(2026, 12)

    assert log.year == 2026
    assert log.month == 12
    assert len(log) == 0


def test_create_monthly_log_invalid_year():
    with pytest.raises(InvalidDateError):
        MonthlyLog(0, 12)


def test_create_monthly_log_negative_year():
    with pytest.raises(InvalidDateError):
        MonthlyLog(-2026, 12)


def test_create_monthly_log_invalid_month():
    with pytest.raises(InvalidDateError):
        MonthlyLog(2026, 13)


def test_create_monthly_log_month_zero():
    with pytest.raises(InvalidDateError):
        MonthlyLog(2026, 0)


def test_create_monthly_log_year_boolean():
    with pytest.raises(InvalidDateError):
        MonthlyLog(True, 12)


def test_create_monthly_log_month_boolean():
    with pytest.raises(InvalidDateError):
        MonthlyLog(2026, False)


def test_create_monthly_log_invalid_year_type():
    with pytest.raises(InvalidDateError):
        MonthlyLog("2026", 12)


def test_create_monthly_log_invalid_month_type():
    with pytest.raises(InvalidDateError):
        MonthlyLog(2026, "12")


def test_year_property(monthly_log):
    assert monthly_log.year == 2026


def test_month_property(monthly_log):
    assert monthly_log.month == 12


def test_objectives_property(monthly_log):
    monthly_log.add_objective("Faire du sport")

    assert monthly_log.objectives == ["Faire du sport"]


def test_objectives_returns_copy(monthly_log):
    monthly_log.add_objective("Faire du sport")

    objectives = monthly_log.objectives
    objectives.append("Objectif extérieur")

    assert monthly_log.objectives == ["Faire du sport"]


def test_daily_logs_returns_copy(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))
    monthly_log.add_daily_log(daily_log)

    logs = monthly_log.daily_logs
    logs.clear()

    assert len(monthly_log) == 1


def test_add_objective(monthly_log):
    monthly_log.add_objective("Faire du sport")

    assert monthly_log.objectives == ["Faire du sport"]


def test_add_multiple_objectives(monthly_log):
    monthly_log.add_objective("Faire du sport")
    monthly_log.add_objective("Lire un livre")

    assert len(monthly_log.objectives) == 2


def test_add_objective_strips_spaces(monthly_log):
    monthly_log.add_objective("  Faire du sport  ")

    assert monthly_log.objectives == ["Faire du sport"]


def test_add_empty_objective(monthly_log):
    with pytest.raises(ValueError):
        monthly_log.add_objective("")


def test_add_objective_only_spaces(monthly_log):
    with pytest.raises(ValueError):
        monthly_log.add_objective("   ")


def test_add_objective_invalid_type(monthly_log):
    with pytest.raises(ValueError):
        monthly_log.add_objective(123)


def test_add_duplicate_objective(monthly_log):
    monthly_log.add_objective("Faire du sport")

    with pytest.raises(EntryAlreadyExistsError):
        monthly_log.add_objective("Faire du sport")


def test_remove_objective(monthly_log):
    monthly_log.add_objective("Faire du sport")

    monthly_log.remove_objective("Faire du sport")

    assert monthly_log.objectives == []


def test_remove_objective_not_found(monthly_log):
    with pytest.raises(EntryNotFoundError):
        monthly_log.remove_objective("Objectif inexistant")


def test_remove_one_objective_keeps_others(monthly_log):
    monthly_log.add_objective("Sport")
    monthly_log.add_objective("Lecture")

    monthly_log.remove_objective("Sport")

    assert monthly_log.objectives == ["Lecture"]


def test_add_daily_log(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))

    monthly_log.add_daily_log(daily_log)

    assert len(monthly_log) == 1
    assert date(2026, 12, 1) in monthly_log.daily_logs


def test_add_multiple_daily_logs(monthly_log, daily_logs):
    for daily_log in daily_logs:
        monthly_log.add_daily_log(daily_log)

    assert len(monthly_log) == 3


def test_add_daily_log_invalid_type(monthly_log):
    with pytest.raises(InvalidEntryTypeError):
        monthly_log.add_daily_log("Ce n'est pas un DailyLog")


def test_add_daily_log_wrong_month(monthly_log):
    daily_log = DailyLog(date(2026, 11, 1))

    with pytest.raises(InvalidDateError):
        monthly_log.add_daily_log(daily_log)


def test_add_daily_log_wrong_year(monthly_log):
    daily_log = DailyLog(date(2025, 12, 1))

    with pytest.raises(InvalidDateError):
        monthly_log.add_daily_log(daily_log)


def test_add_duplicate_daily_log(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))

    monthly_log.add_daily_log(daily_log)

    with pytest.raises(EntryAlreadyExistsError):
        monthly_log.add_daily_log(daily_log)


def test_get_daily_log(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))
    monthly_log.add_daily_log(daily_log)

    result = monthly_log.get_daily_log(date(2026, 12, 1))

    assert result is daily_log


def test_get_daily_log_not_found(monthly_log):
    with pytest.raises(EntryNotFoundError):
        monthly_log.get_daily_log(date(2026, 12, 1))


def test_get_daily_log_wrong_month(monthly_log):
    with pytest.raises(InvalidDateError):
        monthly_log.get_daily_log(date(2026, 11, 1))


def test_get_daily_log_wrong_year(monthly_log):
    with pytest.raises(InvalidDateError):
        monthly_log.get_daily_log(date(2025, 12, 1))


def test_get_daily_log_datetime_invalid(monthly_log):
    with pytest.raises(InvalidDateError):
        monthly_log.get_daily_log(datetime.now())


def test_get_daily_log_invalid_type(monthly_log):
    with pytest.raises(InvalidDateError):
        monthly_log.get_daily_log("2026-12-01")


def test_remove_daily_log(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))
    monthly_log.add_daily_log(daily_log)

    monthly_log.remove_daily_log(date(2026, 12, 1))

    assert len(monthly_log) == 0


def test_remove_daily_log_not_found(monthly_log):
    with pytest.raises(EntryNotFoundError):
        monthly_log.remove_daily_log(date(2026, 12, 1))


def test_remove_daily_log_invalid_date(monthly_log):
    with pytest.raises(InvalidDateError):
        monthly_log.remove_daily_log(datetime.now())


def test_remove_daily_log_keeps_other_logs(monthly_log, daily_logs):
    for daily_log in daily_logs:
        monthly_log.add_daily_log(daily_log)

    monthly_log.remove_daily_log(date(2026, 12, 1))

    assert len(monthly_log) == 2
    assert date(2026, 12, 15) in monthly_log.daily_logs
    assert date(2026, 12, 20) in monthly_log.daily_logs


def test_list_daily_logs(monthly_log, daily_logs):
    for daily_log in daily_logs:
        monthly_log.add_daily_log(daily_log)

    results = monthly_log.list_daily_logs()

    assert len(results) == 3


def test_list_daily_logs_chronological_order(monthly_log):
    dates = [
        date(2026, 12, 20),
        date(2026, 12, 1),
        date(2026, 12, 15),
    ]

    for log_date in dates:
        monthly_log.add_daily_log(DailyLog(log_date))

    results = monthly_log.list_daily_logs()

    result_dates = [log.log_date for log in results]

    assert result_dates == sorted(dates)


def test_list_daily_logs_empty(monthly_log):
    assert monthly_log.list_daily_logs() == []


def test_list_entries(monthly_log, sample_entries):
    task, event, note = sample_entries

    daily_log = DailyLog(date(2026, 12, 1))

    daily_log.add_entry(task)
    daily_log.add_entry(event)
    daily_log.add_entry(note)

    monthly_log.add_daily_log(daily_log)

    results = monthly_log.list_entries()

    assert len(results) == 3
    assert task in results
    assert event in results
    assert note in results


def test_list_entries_empty(monthly_log):
    assert monthly_log.list_entries() == []


def test_list_entries_multiple_days(monthly_log):
    log1 = DailyLog(date(2026, 12, 1))
    log2 = DailyLog(date(2026, 12, 2))

    task1 = Task("Tâche 1", "Description", date(2026, 12, 1))
    task2 = Task("Tâche 2", "Description", date(2026, 12, 2))

    log1.add_entry(task1)
    log2.add_entry(task2)

    monthly_log.add_daily_log(log1)
    monthly_log.add_daily_log(log2)

    assert len(monthly_log.list_entries()) == 2


def test_list_tasks(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))

    task = Task("Faire les courses", "Description", date(2026, 12, 1))
    note = Note("Une note", "Description", date(2026, 12, 1))

    daily_log.add_entry(task)
    daily_log.add_entry(note)

    monthly_log.add_daily_log(daily_log)

    assert monthly_log.list_tasks() == [task]


def test_list_tasks_empty(monthly_log):
    assert monthly_log.list_tasks() == []


def test_list_pending_tasks(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))

    task1 = Task("Tâche à faire", "Description", date(2026, 12, 1))
    task2 = Task("Tâche terminée", "Description", date(2026, 12, 1))

    task2.mark_as_completed()

    daily_log.add_entry(task1)
    daily_log.add_entry(task2)

    monthly_log.add_daily_log(daily_log)

    assert monthly_log.list_pending_tasks() == [task1]


def test_list_pending_tasks_empty(monthly_log):
    assert monthly_log.list_pending_tasks() == []


def test_list_events(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))

    event = Event(
        "Rendez-vous",
        "Chez le médecin",
        date(2026, 12, 1),
        date(2026, 12, 5)
    )

    note = Note("Une note", "Description", date(2026, 12, 1))

    daily_log.add_entry(event)
    daily_log.add_entry(note)

    monthly_log.add_daily_log(daily_log)

    assert monthly_log.list_events() == [event]


def test_list_events_empty(monthly_log):
    assert monthly_log.list_events() == []


def test_list_notes(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))

    note = Note("Une note", "Description", date(2026, 12, 1))
    task = Task("Une tâche", "Description", date(2026, 12, 1))

    daily_log.add_entry(note)
    daily_log.add_entry(task)

    monthly_log.add_daily_log(daily_log)

    assert monthly_log.list_notes() == [note]


def test_list_notes_empty(monthly_log):
    assert monthly_log.list_notes() == []


def test_render_empty_monthly_log(monthly_log):
    result = monthly_log.render()

    assert "Monthly Log : 12/2026" in result
    assert "(Aucun DailyLog)" in result


def test_render_with_objectives(monthly_log):
    monthly_log.add_objective("Faire du sport")
    monthly_log.add_objective("Lire un livre")

    result = monthly_log.render()

    assert "Objectifs mensuels :" in result
    assert "- Faire du sport" in result
    assert "- Lire un livre" in result


def test_render_with_daily_logs(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))
    monthly_log.add_daily_log(daily_log)

    result = monthly_log.render()

    assert "Journaux quotidiens :" in result
    assert "Daily Log : 2026-12-01" in result


def test_render_with_entries(monthly_log):
    daily_log = DailyLog(date(2026, 12, 1))

    task = Task("Faire les courses", "Acheter du pain", date(2026, 12, 1))
    daily_log.add_entry(task)

    monthly_log.add_daily_log(daily_log)

    result = monthly_log.render()

    assert "Faire les courses" in result


def test_render_objectives_and_daily_logs(monthly_log):
    monthly_log.add_objective("Faire du sport")

    daily_log = DailyLog(date(2026, 12, 1))
    monthly_log.add_daily_log(daily_log)

    result = monthly_log.render()

    assert "Faire du sport" in result
    assert "Journaux quotidiens :" in result


def test_str_monthly_log(monthly_log):
    result = str(monthly_log)

    assert result == monthly_log.render()


def test_len_monthly_log(monthly_log):
    assert len(monthly_log) == 0

    monthly_log.add_daily_log(DailyLog(date(2026, 12, 1)))

    assert len(monthly_log) == 1


def test_export_markdown_monthly_log(monthly_log, tmp_path: Path):
    """Vérifie l'export Markdown d'un MonthlyLog vide et rempli."""
    assert "*Aucun DailyLog.*" in monthly_log.export_markdown()

    monthly_log.add_objective("Boucler le projet")
    daily = DailyLog(date(2026, 12, 16))
    daily.add_entry(Task("Exporter en MD", "", date(2026, 12, 16)))
    monthly_log.add_daily_log(daily)

    out_file = tmp_path / "monthly.md"
    md = monthly_log.export_markdown(out_file)

    assert "# Monthly Log : 12/2026" in md
    assert "## Objectifs mensuels" in md
    assert "- Boucler le projet" in md
    assert "## Daily Log : 2026-12-16" in md
    assert out_file.read_text(encoding="utf-8") == md
