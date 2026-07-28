"""Tests for the agentic PlannerAgent."""

from datetime import datetime

from pawpal_system import Priority, Scheduler, Task
from planner_agent import PlannerAgent


def _at(hour, minute=0):
    """Helper: a datetime today at the given time."""
    return datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)


def test_agent_resolves_a_conflict():
    """Two tasks booked at the same time end up at different times."""
    scheduler = Scheduler()
    scheduler.schedule_task(Task(id="t1", title="Meds", priority=Priority.HIGH, due_date=_at(12)))
    scheduler.schedule_task(Task(id="t2", title="Cleanup", priority=Priority.LOW, due_date=_at(12)))

    report = PlannerAgent(scheduler).make_plan(datetime.now())

    times = [t.due_date for t in report["plan"]]
    assert len(times) == len(set(times))  # no two tasks share the same time


def test_clean_plan_has_full_confidence():
    """A day with no conflicts scores 1.0 confidence."""
    scheduler = Scheduler()
    scheduler.schedule_task(Task(id="t1", title="Feed", due_date=_at(8)))
    scheduler.schedule_task(Task(id="t2", title="Walk", due_date=_at(10)))

    report = PlannerAgent(scheduler).make_plan(datetime.now())

    assert report["confidence"] == 1.0


def test_conflict_lowers_confidence():
    """Having to fix a conflict drops confidence below 1.0."""
    scheduler = Scheduler()
    scheduler.schedule_task(Task(id="t1", title="Meds", priority=Priority.HIGH, due_date=_at(12)))
    scheduler.schedule_task(Task(id="t2", title="Cleanup", priority=Priority.LOW, due_date=_at(12)))

    report = PlannerAgent(scheduler).make_plan(datetime.now())

    assert report["confidence"] < 1.0


def test_empty_day_has_empty_plan():
    """A day with no tasks returns an empty plan and full confidence."""
    report = PlannerAgent(Scheduler()).make_plan(datetime.now())

    assert report["plan"] == []
    assert report["confidence"] == 1.0
