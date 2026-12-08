from datetime import date

import pytest

from main.entries import Task, TaskStatus
from main.exceptions import EmptyNameError, InvalidTaskTransitionError


def test_new_task_is_todo():
    task = Task("Courses", "Acheter du pain", date(2026, 12, 1))
    assert task.status == TaskStatus.TODO


def test_empty_name_raises():
    with pytest.raises(EmptyNameError):
        Task("   ", "desc", date(2026, 12, 1))


def test_two_tasks_have_different_ids():
    t1 = Task("Courses", "", date(2026, 12, 1))
    t2 = Task("Courses", "", date(2026, 12, 1))
    assert t1.id != t2.id


def test_cannot_complete_abandoned_task():
    task = Task("Courses", "", date(2026, 12, 1))
    task._status = TaskStatus.ABANDONED   # temporaire, en attendant cancel()
    with pytest.raises(InvalidTaskTransitionError):
        task.mark_as_completed()
