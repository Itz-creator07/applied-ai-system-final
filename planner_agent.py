"""PawPal+ agentic planning layer.

The PlannerAgent plans a day, checks its own work, and fixes problems.
"""

from datetime import timedelta

from pawpal_system import Scheduler, TaskType 


class PlannerAgent:
    """An agent that plans a pet-care day and checks its own work."""

    def __init__(self, scheduler: Scheduler) -> None:
        self.scheduler = scheduler

    def plan_day(self, date):
        """PLAN step: draft the day's unfinished tasks, most important first."""
        # Ask the scheduler (our tool) for every task due on this date.
        tasks = self.scheduler.get_tasks_for_date(date)

        # Keep only the tasks that aren't done yet.
        plan = [t for t in tasks if not t.completed]

        # Sort so the highest-priority tasks come first.
        plan.sort(key=lambda t: t.priority.value, reverse=True)

        return plan

    def check_plan(self, plan):
        """CHECK step: look at a drafted plan and list any problems."""
        problems = []

        # Remember the first task we see at each time slot.
        seen_times = {}
        for task in plan:
            if task.due_date is None:
                continue  # skip tasks with no set time
            if task.due_date in seen_times:
                other = seen_times[task.due_date]
                problems.append(
                    f"Conflict at {task.time_label()}: "
                    f"'{other.title}' and '{task.title}'"
                )
            else:
                seen_times[task.due_date] = task

        return problems

    def fix_plan(self, plan):
        """FIX step: move a lower-priority task off a clashing slot.

        Returns a message describing the fix, or None if nothing needed fixing.
        """
        seen_times = {}
        for task in plan:
            if task.due_date is None:
                continue
            if task.due_date in seen_times:
                other = seen_times[task.due_date]
                # Keep the more important task; move the other one 15 min later.
                if task.priority.value <= other.priority.value:
                    mover = task
                else:
                    mover = other
                old = mover.time_label()
                mover.due_date = mover.due_date + timedelta(minutes=15)
                return (
                    f"Moved '{mover.title}' from {old} to "
                    f"{mover.time_label()} to fix a conflict."
                )
            else:
                seen_times[task.due_date] = task
        return None

    def make_plan(self, date, available_time=None):
        """Agentic loop: PLAN, then CHECK and FIX until the plan is clean.

        Returns a report with the final plan, a log of what the agent did,
        and a confidence score.
        """
        plan = self.plan_day(date)
        log = [f"Drafted {len(plan)} task(s)."]
        fixes = 0

        # If the owner gave a time budget, trim the plan to fit it first.
        if available_time is not None:
            for message in self.trim_to_budget(plan, available_time):
                log.append(message)
                fixes += 1


        # Try up to 5 rounds of checking and fixing.
        for attempt in range(5):
            problems = self.check_plan(plan)
            if not problems:
                log.append("Checked the plan - no conflicts remain.")
                break
            message = self.fix_plan(plan)
            if message:
                log.append(message)
                fixes += 1

        # Confidence: start at 1.0, lose 0.1 for each fix the agent needed.
        # A plan that needed no corrections is one we're most confident in.
        confidence = round(max(0.0, 1.0 - 0.1 * fixes), 2)

        return {"plan": plan, "log": log, "confidence": confidence}


    def trim_to_budget(self, plan, available_time):
        """Drop low-priority tasks until the plan fits the available time.

        Medication is protected and is never dropped, even if that means
        staying over budget. Returns messages describing what it dropped.
        """
        messages = []

        while sum((t.duration for t in plan), timedelta()) > available_time:
            # Everything except medication may be dropped.
            droppable = [t for t in plan if t.task_type != TaskType.MEDICATION]
            if not droppable:
                messages.append("Over budget, but only medication remains - keeping it.")
                break
            droppable.sort(key=lambda t: t.priority.value)  # lowest priority first
            victim = droppable[0]
            plan.remove(victim)
            messages.append(f"Dropped '{victim.title}' to fit the available time.")

        return messages
