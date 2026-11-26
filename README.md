# PriorityDesk – A Student Planner that Ranks Assignments and Campus Events

Python Collaborative Project (Milestone 2) · Computational Thinking and Programming (2026CSAE100) · Bennett University

PriorityDesk helps a student answer **"what should I do first, and what can I safely skip?"**
It stores assignments and campus events in CSV files, ranks them with an explainable score,
warns when an event leaves too little time before a deadline, and produces a report with simple data analysis.

## Features
| # | Feature | What it does |
|---|---------|--------------|
| 1 | Assignment Manager | Add, view, delete assignments (subject, name, deadline, priority, effort) |
| 2 | Event Manager | Add, view, delete campus events (name, date, duration, relevance 1-5) |
| 3 | Priority Ranking | Score = 0.6 x urgency + 0.4 x importance, sorted high to low |
| 4 | Conflict Detector | Flags events that leave less free study time than an assignment needs |
| 5 | Report Generator | Top-5 priorities, overdue work, conflicts, skippable events; saves to TXT |
| 6 | Data Analysis | Tables, text bar chart, key insights, busy days, 7-day workload check |
| 7 | Input Validation | Wrong dates, numbers, priorities or menu choices are re-asked – no crashes |

## How to run
```bash
python priority_desk.py          # start the program (menu-driven)
python test_priority_desk.py     # run the 32 tests
```
Requires Python 3.8+ (no extra packages). Dates are typed as `DD-MM-YYYY` (e.g. `10-12-2026`).
Sample data is in `assignments.csv` and `events.csv`.

## How the score works
* Urgency = `10 / (days left + 1)` (overdue items = 10)
* Importance (assignment) = priority points (High 6, Medium 4, Low 2) + `min(effort, 8) / 2`
* Importance (event) = relevance x 2
* Conflict: `free hours = days left x 4 - event hours`; conflict if free hours < effort needed

## Project structure
```
priority_desk.py        main program (classes: Item, Assignment, Event)
test_priority_desk.py   32 automated tests
assignments.csv         assignment data
events.csv              event data
screenshots/            program output screenshots
diagrams/               flowchart, decision trees, class diagram, card-sort board
```

## Python concepts used
Variables, conditionals, loops (`break`, `continue`, `pass`), lists, tuples, dictionaries, string methods,
`in` / `enumerate()`, functions, classes (inheritance, encapsulation), CSV file handling, exception handling.

## Team
| Name | Enrollment | Contribution |
|------|-----------|--------------|
| Aryan Sharma (Leader) | S26CSEU0440 | Menu, integration, report generator, data analysis |
| Samarth Raghav Singh | S26CSEU0448 | Assignment Manager, CSV storage |
| Sarthak Lakhmani | S26CSEU0443 | Event Manager, CSV storage |
| Gagan Singh | S26CSEU0430 | Priority Ranking Engine |
| Bhoumik Shivhare | S26CSEU0436 | Conflict Detector, validation, testing |
