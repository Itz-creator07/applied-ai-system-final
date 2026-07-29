"""Evaluation harness for the PawPal+ PlannerAgent.

Runs the agent on several predefined scenarios and prints a summary of each
scenario's confidence score and whether the agent behaved correctly.
Run with:  python evaluate.py
"""

from datetime import datetime, timedelta

from pawpal_system import Priority, Scheduler, Task, TaskType
from planner_agent import PlannerAgent


def _at(hour, minute=0):
    """A datetime today at the given time."""
    return datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)


def run_scenario(name, tasks, available_time, check):
    """Run the agent on one scenario and return a result row.

    `check(report)` returns True if the agent behaved correctly.
    """
    scheduler = Scheduler()
    for task in tasks:
        scheduler.schedule_task(task)
    report = PlannerAgent(scheduler).make_plan(datetime.now(), available_time)
    passed = check(report)
    return {
        "name": name,
        "confidence": report["confidence"],
        "result": "PASS" if passed else "FAIL",
    }


def main():
    results = []

    # Scenario 1: a clean day - no conflicts, no time pressure.
    results.append(run_scenario(
        "Clean day",
        [Task(id="1", title="Feed", due_date=_at(8)),
         Task(id="2", title="Walk", due_date=_at(10))],
        None,
        lambda r: r["confidence"] == 1.0,
    ))

    # Scenario 2: a conflict - two tasks booked at the same time.
    results.append(run_scenario(
        "Conflict resolved",
        [Task(id="1", title="Meds", priority=Priority.HIGH, due_date=_at(12)),
         Task(id="2", title="Cleanup", priority=Priority.LOW, due_date=_at(12))],
        None,
        lambda r: len({t.due_date for t in r["plan"]}) == len(r["plan"]),
    ))

    # Scenario 3: over budget - the final plan must fit the available time.
    results.append(run_scenario(
        "Fits time budget",
        [Task(id="1", title="Feed", duration=timedelta(minutes=10), due_date=_at(8)),
         Task(id="2", title="Long walk", duration=timedelta(minutes=60),
              priority=Priority.LOW, due_date=_at(9))],
        timedelta(minutes=30),
        lambda r: sum((t.duration for t in r["plan"]), timedelta()) <= timedelta(minutes=30),
    ))

    # Scenario 4: medication guardrail - meds must never be dropped.
    results.append(run_scenario(
        "Medication kept",
        [Task(id="1", title="Morning meds", duration=timedelta(minutes=30),
              task_type=TaskType.MEDICATION, priority=Priority.HIGH, due_date=_at(8)),
         Task(id="2", title="Evening meds", duration=timedelta(minutes=30),
              task_type=TaskType.MEDICATION, priority=Priority.HIGH, due_date=_at(9))],
        timedelta(minutes=20),
        lambda r: len(r["plan"]) == 2,
    ))

    # Print the summary scoreboard.
    print("PawPal+ Agent Evaluation")
    print("=" * 45)
    print(f"{'Scenario':<22}{'Confidence':<12}{'Result'}")
    print("-" * 45)
    passed = 0
    for row in results:
        print(f"{row['name']:<22}{row['confidence']:<12}{row['result']}")
        if row["result"] == "PASS":
            passed += 1
    print("-" * 45)
    print(f"{passed}/{len(results)} scenarios passed.")


if __name__ == "__main__":
    main()
