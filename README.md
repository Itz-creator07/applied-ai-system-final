# 🐾 PawPal+ — An Applied AI System for Pet Care Planning

PawPal+ is an **agentic pet-care planning assistant**. You tell it about your pets and their care tasks, and an AI agent drafts a daily plan, **checks its own work** for scheduling conflicts, **fixes** the problems it finds, and reports **how confident** it is in the final plan.

---

## 📎 Base Project (Modules 1–3)

This capstone extends my **Module 2 project, PawPal+** — an object-oriented pet-care scheduler. The original PawPal+ modeled four classes (`Owner`, `Pet`, `Task`, `Scheduler`) and could sort tasks by time, detect scheduling conflicts, filter tasks by pet or status, and auto-schedule recurring tasks, all verified from a CLI demo and a Streamlit UI. This version keeps that logic layer and adds an **AI agentic layer** on top of it.

---

## ✨ Title and Summary

**What it does:** PawPal+ turns a list of pet-care tasks into a validated daily plan. Its `PlannerAgent` prioritizes tasks, catches double-bookings, reschedules the lower-priority task to resolve them, and surfaces a confidence score and a plain-English log of every decision it made.

**Why it matters:** Busy pet owners forget things and double-book themselves. A plain scheduler just stores tasks; PawPal+ actively *reasons* about the plan and corrects it — and it does so transparently, so the owner can see and trust *why* the schedule looks the way it does.

---

## 🧠 Advanced AI Feature: Agentic Workflow

The AI feature is an **agentic workflow** — an agent that can *plan, act, and check its own work* (`planner_agent.py`):

1. **PLAN** — draft the day's unfinished tasks, highest priority first.
2. **TRIM to budget** — if the owner has limited time, drop the lowest-priority tasks until the plan fits. Medication is a protected guardrail and is never dropped.
3. **CHECK** — inspect the draft for conflicts (two tasks booked at the same time).
4. **FIX** — move the *lower-priority* task 15 minutes later to resolve the clash.
5. **Repeat** — re-check and re-fix in a loop until the plan is clean (capped so it can never loop forever).
6. **Report** — return the final plan, a step-by-step reasoning log, and a **confidence score** (1.0 for a clean plan, minus 0.1 for each fix it had to make).

The feature is **fully integrated**: the same agent drives both the CLI demo (`main.py`) and the "🤖 Smart Plan" button in the Streamlit UI (`app.py`).

---

## 🏗️ Architecture Overview

The full data-flow diagram lives in [`diagrams/architecture.mmd`](diagrams/architecture.mmd) (Mermaid source).

- **Input** — the owner enters pets, tasks, and their available time through the Streamlit UI or the CLI.
- **Process** — the `PlannerAgent` uses the `Scheduler` tools (`pawpal_system.py`) and runs its **plan → check → fix** loop until the plan is valid.
- **Output** — a validated plan, a confidence score, and a reasoning log are shown back to the owner.
- **Checking the AI** — the automated `pytest` suite verifies the agent and scheduler, and the owner (or a reviewer) reviews the final output. This is where testing and humans keep the AI honest.

---

## ⚙️ Setup Instructions

```bash
# 1. (Optional) create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt
```

Dependencies (`requirements.txt`): `streamlit` (UI) and `pytest` (tests). No API keys or internet access are required — the agent is fully self-contained.

---

## ▶️ Running It

```bash
python main.py            # CLI demo (scheduler features + the agent)
python -m streamlit run app.py   # interactive web UI
python -m pytest          # run the automated test suite
```

---

## 💬 Sample Interactions

### Example 1 — The agent resolves a conflict (CLI, `python main.py`)

The demo builds two pets with a deliberate 12:00 double-booking, then lets the agent plan the day:

```text
====================================================
AGENTIC PLANNER (PlannerAgent.make_plan)
====================================================

Agent's reasoning log (plan -> check -> fix):
  Drafted 4 task(s).
  Moved 'Litter cleanup' from 12:00 to 12:15 to fix a conflict.
  Checked the plan - no conflicts remain.

Final validated plan:
  08:00  Morning feeding (10 min) [priority: high] [todo]
  12:00  Midday meds (5 min) [priority: high] [todo]
  12:15  Litter cleanup (15 min) [priority: medium] [todo]
  18:00  Evening walk (30 min) [priority: medium] [todo]

Agent confidence: 0.9
```

The agent noticed that "Midday meds" (high priority) and "Litter cleanup" (medium) were both at 12:00, kept the more important task in place, and moved the other to 12:15.

### Example 2 — A clean day scores full confidence (Streamlit UI)

Adding a single task with no conflicts and clicking **Generate smart plan** produces:

```text
Agent confidence: 100%

Time    Pet      Task          Duration (min)   Priority
14:00   biscuit  midday meds   15               high

Reasoning:
  Drafted 1 task(s).
  Checked the plan - no conflicts remain.
```

With nothing to fix, the confidence stays at 100%.

### Example 3 — The automated tests (`python -m pytest`)

```text
tests/test_pawpal.py ........              [ 66%]
tests/test_planner_agent.py ....           [100%]

============== 12 passed in 0.09s ==============
```

---

## 🧩 Design Decisions and Trade-offs

- **Model-free agent (no LLM/API).** The agent's reasoning is explicit Python, so the project is fully reproducible and testable, and a reviewer can run it anywhere without an API key or internet. The trade-off is that it is not conversational — it reasons over structured data rather than natural language.
- **Exact-time conflict detection.** The agent flags two tasks that share the *same start time*, not tasks whose durations *overlap* (e.g. an 8:00 walk and an 8:15 feeding). This keeps the logic simple and fast and catches the most common mistake (double-booking a slot); true interval-overlap detection could be added later.
- **Separation of concerns.** Logic (`pawpal_system.py`), agent (`planner_agent.py`), and UI (`app.py`) are separate modules. The agent *uses* the scheduler's tools instead of re-implementing them, which keeps the design modular and each part independently testable.
- **Confidence as a transparency signal.** Confidence starts at 1.0 and drops 0.1 per fix, so a plan that needed corrections is flagged as slightly less ideal — giving the owner a quick trust signal.

---

## 🧪 Testing Summary

All **12 automated tests pass** (`python -m pytest`): 8 cover the scheduler logic (sorting, recurrence, conflict detection, edge cases) and 4 cover the agent specifically:

- The agent resolves a conflict so no two tasks share a time.
- A clean plan scores a confidence of exactly 1.0.
- A plan that required a fix scores below 1.0.
- A day with no tasks returns an empty plan with full confidence.

**What worked:** the plan → trim → check → fix loop reliably resolves same-time conflicts, keeps the higher-priority task in place, and never drops medication. **What I'd add next:** overlapping-duration conflict detection (not just exact-time clashes).

### Evaluation harness (`python evaluate.py`)

Beyond the unit tests, an evaluation harness runs the agent on four end-to-end scenarios and prints a reliability scoreboard:

```text
PawPal+ Agent Evaluation
=============================================
Scenario              Confidence  Result
---------------------------------------------
Clean day             1.0         PASS
Conflict resolved     0.9         PASS
Fits time budget      0.9         PASS
Medication kept       0.9         PASS
---------------------------------------------
4/4 scenarios passed.
```

All four scenarios pass — the agent produces a clean plan, resolves a conflict, trims an over-budget day to fit, and never drops medication.

---

## 🪞 Responsible-AI Reflection

My graded reflection — the system's limitations and biases, how it could be misused and prevented, testing surprises, and how I collaborated with AI (one helpful and one flawed suggestion) — is in **[`model_card.md`](model_card.md)**.

---

## 📁 Project Structure

```text
applied-ai-system-final/
├── pawpal_system.py        # logic layer: Owner, Pet, Task, Scheduler
├── planner_agent.py        # AI agentic layer: PlannerAgent (plan → check → fix)
├── app.py                  # Streamlit UI (includes the Smart Plan button)
├── main.py                 # CLI demo
├── model_card.md           # responsible-AI reflection
├── requirements.txt
├── diagrams/
│   ├── architecture.mmd    # system data-flow diagram (required)
│   └── uml_final.mmd       # UML class diagram
├── assets/                 # images
└── tests/
    ├── test_pawpal.py      # scheduler tests
    └── test_planner_agent.py  # agent tests
```
