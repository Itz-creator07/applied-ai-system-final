# AI Interactions Log

This file documents the multi-step reasoning of the PawPal+ **PlannerAgent** —
the agentic-workflow feature. The agent plans a day, trims it to the owner's
available time, then checks and fixes scheduling conflicts. Its intermediate
reasoning trace is captured below.

## The PlannerAgent's decision chain

The agent reasons in several steps, using the `Scheduler` as a tool:

1. **PLAN** — draft the day's unfinished tasks, highest priority first.
2. **TRIM to budget** — if the owner has limited time, drop the lowest-priority
   tasks until the plan fits. Medication is a protected guardrail and is never
   dropped, even if that means staying over budget.
3. **CHECK** — look for scheduling conflicts (two tasks at the same time).
4. **FIX** — move the lower-priority task of a clash to a later slot, then
   re-check in a loop until the plan is clean.
5. **REPORT** — return the final plan, a confidence score, and the trace below.

## Example reasoning trace

**Input:** the demo owner's four tasks (60 minutes of care in total) with only a
**40-minute** time budget.

```
python -c "from datetime import datetime, timedelta; from main import build_demo; from planner_agent import PlannerAgent; o, s = build_demo(); a = PlannerAgent(s); r = a.make_plan(datetime.now(), available_time=timedelta(minutes=40)); print(r['log']); print(r['confidence'])"
```

**Agent's intermediate reasoning trace (the multi-step decision chain):**

```text
Drafted 4 task(s).
Dropped 'Litter cleanup' to fit the available time.
Dropped 'Evening walk' to fit the available time.
Checked the plan - no conflicts remain.
```

**Final plan (confidence 0.8):**

```text
08:00  Morning feeding (10 min) [priority: high] [todo]
12:00  Midday meds (5 min) [priority: high] [todo]
```

## What this demonstrates

The agent made a genuine multi-step decision, not a single lookup:

- It recognized the day (60 min) did not fit the budget (40 min).
- It dropped the **two lowest-priority** tasks (Litter cleanup, Evening walk).
- It **kept "Midday meds"** because medication is a protected guardrail — even
  though dropping it would have freed time.
- It reported a **lower confidence (0.8)** to signal that it had to make
  compromises, giving the owner an honest trust signal.

The same reasoning drives both the CLI (`python main.py`) and the "Smart Plan"
button in the Streamlit UI (`app.py`).
