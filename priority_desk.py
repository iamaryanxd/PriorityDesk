# PriorityDesk - A Student Planner that Ranks Assignments and Campus Events
# Course: Computational Thinking and Programming (2026CSAE100)
# Milestone 2 - Final Version
#
# What the program does:
#   - stores assignments and campus events in CSV files
#   - ranks everything with a simple urgency + importance score
#   - warns when an event leaves too little time for an assignment
#   - analyses the data (summary tables + text bar chart) and writes a TXT report

import csv
import os
from datetime import datetime, date

# ---------------------------------------------------------------
# SETTINGS (constants) - change these to tune the program
# ---------------------------------------------------------------
ASSIGN_FILE = "assignments.csv"
EVENT_FILE = "events.csv"
REPORT_FILE = "priority_report.txt"
DATE_FORMAT = "%d-%m-%Y"          # example: 10-12-2026

STUDY_HOURS_PER_DAY = 4           # hours a student can study each day
W_URGENCY = 0.6                   # weight 1
W_IMPORTANCE = 0.4                # weight 2
PRIORITY_POINTS = {"High": 6, "Medium": 4, "Low": 2}

ASSIGN_HEADERS = ["Subject", "Name", "Deadline", "Priority", "Effort"]
EVENT_HEADERS = ["Name", "Date", "Duration", "Relevance"]


# ---------------------------------------------------------------
# OBJECT MODEL (Activity 6)
# Item is the parent class. Assignment and Event inherit from it.
# ---------------------------------------------------------------
class Item:
    def __init__(self, name, when):
        self.name = name
        self.when = when              # a date object

    def kind(self):
        return "Item"

    def days_left(self, today):
        return (self.when - today).days

    def urgency(self, today):
        # closer date -> bigger urgency (0 to 10). Overdue = 10.
        days = self.days_left(today)
        if days < 0:
            return 10
        return 10 / (days + 1)

    def importance(self):
        return 0                      # children change this

    def score(self, today):
        value = W_URGENCY * self.urgency(today) + W_IMPORTANCE * self.importance()
        return round(value, 2)


class Assignment(Item):
    def __init__(self, subject, name, when, priority, effort):
        Item.__init__(self, name, when)
        self.subject = subject
        self._priority = priority     # "private" - use get/set methods
        self._effort = effort

    def kind(self):
        return "Assignment"

    def get_priority(self):
        return self._priority

    def set_priority(self, new_priority):
        if new_priority in PRIORITY_POINTS:
            self._priority = new_priority
            return True
        return False

    def get_effort(self):
        return self._effort

    def set_effort(self, new_effort):
        if new_effort > 0:
            self._effort = new_effort
            return True
        return False

    def importance(self):
        # priority label + effort (effort counts up to 8 hours)
        return PRIORITY_POINTS[self._priority] + min(self._effort, 8) / 2

    def to_row(self):
        return [self.subject, self.name, self.when.strftime(DATE_FORMAT),
                self._priority, self._effort]


class Event(Item):
    def __init__(self, name, when, duration, relevance):
        Item.__init__(self, name, when)
        self.duration = duration      # hours
        self.relevance = relevance    # 1 to 5

    def kind(self):
        return "Event"

    def importance(self):
        return self.relevance * 2     # 2 to 10

    def to_row(self):
        return [self.name, self.when.strftime(DATE_FORMAT),
                self.duration, self.relevance]


# ---------------------------------------------------------------
# VALIDATION (pure functions - they only check, they never ask)
# Each returns the cleaned value, or None if the input is bad.
# ---------------------------------------------------------------
def parse_date(text):
    text = text.strip().replace("/", "-")      # accept 10/12/2026 too
    try:
        return datetime.strptime(text, DATE_FORMAT).date()
    except ValueError:
        return None


def parse_priority(text):
    text = text.strip().title()
    if text in PRIORITY_POINTS:
        return text
    return None


def parse_number(text, low, high):
    try:
        value = float(text)
    except ValueError:
        return None
    if low <= value <= high:
        return value
    return None


def parse_whole(text, low, high):
    try:
        value = int(text)
    except ValueError:
        return None
    if low <= value <= high:
        return value
    return None


# ---------------------------------------------------------------
# INPUT FUNCTIONS (keep asking until the answer is valid)
# ---------------------------------------------------------------
def ask_text(prompt):
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("  Error: this cannot be empty. Try again.")


def ask_date(prompt):
    while True:
        result = parse_date(input(prompt))
        if result is not None:
            return result
        print("  Error: enter a real date as DD-MM-YYYY (e.g. 10-12-2026).")


def ask_priority(prompt):
    while True:
        result = parse_priority(input(prompt))
        if result is not None:
            return result
        print("  Error: type High, Medium or Low.")


def ask_number(prompt, low, high):
    while True:
        result = parse_number(input(prompt), low, high)
        if result is not None:
            return result
        print(f"  Error: enter a number between {low} and {high}.")


def ask_whole(prompt, low, high):
    while True:
        result = parse_whole(input(prompt), low, high)
        if result is not None:
            return result
        print(f"  Error: enter a whole number between {low} and {high}.")


# ---------------------------------------------------------------
# FILE HANDLING
# ---------------------------------------------------------------
def make_file_if_missing(filename, headers):
    if not os.path.exists(filename):
        with open(filename, "w", newline="") as file:
            csv.writer(file).writerow(headers)


def load_assignments():
    make_file_if_missing(ASSIGN_FILE, ASSIGN_HEADERS)
    items = []
    with open(ASSIGN_FILE, "r", newline="") as file:
        for row in csv.DictReader(file):
            try:
                when = parse_date(row["Deadline"])
                priority = parse_priority(row["Priority"])
                effort = float(row["Effort"])
                if when is None or priority is None:
                    raise ValueError
                items.append(Assignment(row["Subject"], row["Name"],
                                        when, priority, effort))
            except (ValueError, KeyError, TypeError, AttributeError):
                print("  (Skipped a damaged row in assignments.csv)")
                continue              # skip this row, keep reading
    return items


def load_events():
    make_file_if_missing(EVENT_FILE, EVENT_HEADERS)
    items = []
    with open(EVENT_FILE, "r", newline="") as file:
        for row in csv.DictReader(file):
            try:
                when = parse_date(row["Date"])
                duration = float(row["Duration"])
                relevance = int(row["Relevance"])
                if when is None:
                    raise ValueError
                items.append(Event(row["Name"], when, duration, relevance))
            except (ValueError, KeyError, TypeError, AttributeError):
                print("  (Skipped a damaged row in events.csv)")
                continue
    return items


def save_assignments(items):
    with open(ASSIGN_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(ASSIGN_HEADERS)
        for item in items:
            writer.writerow(item.to_row())


def save_events(items):
    with open(EVENT_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(EVENT_HEADERS)
        for item in items:
            writer.writerow(item.to_row())


# ---------------------------------------------------------------
# MODULE 1: ASSIGNMENT MANAGER
# ---------------------------------------------------------------
def add_assignment(assignments):
    print("\n--- Add Assignment ---")
    subject = ask_text("Subject: ").title()
    name = ask_text("Assignment name: ")
    existing_names = [work.name.lower() for work in assignments]
    if name.lower() in existing_names:
        print("  Error: an assignment with this name already exists. Nothing added.")
        return
    when = ask_date("Deadline (DD-MM-YYYY): ")
    priority = ask_priority("Priority (High/Medium/Low): ")
    effort = ask_number("Effort needed in hours (0.5 - 50): ", 0.5, 50)
    assignments.append(Assignment(subject, name, when, priority, effort))
    save_assignments(assignments)
    print("Assignment added successfully!")


def show_assignments(assignments):
    print(f"{'No.':<4}{'Subject':<10}{'Name':<26}{'Deadline':<12}{'Priority':<9}{'Hours':>5}")
    for number, item in enumerate(assignments, 1):
        print(f"{number:<4}{item.subject:<10}{item.name:<26}"
              f"{item.when.strftime(DATE_FORMAT):<12}{item.get_priority():<9}"
              f"{item.get_effort():>5}")


# ---------------------------------------------------------------
# MODULE 2: EVENT MANAGER
# ---------------------------------------------------------------
def add_event(events):
    print("\n--- Add Campus Event ---")
    name = ask_text("Event name: ")
    when = ask_date("Event date (DD-MM-YYYY): ")
    duration = ask_number("Duration in hours (0.5 - 24): ", 0.5, 24)
    relevance = ask_whole("How relevant is it to you? (1 = low, 5 = high): ", 1, 5)
    events.append(Event(name, when, duration, relevance))
    save_events(events)
    print("Event added successfully!")


def show_events(events):
    print(f"{'No.':<4}{'Name':<26}{'Date':<12}{'Hours':>5}{'Relevance':>11}")
    for number, item in enumerate(events, 1):
        print(f"{number:<4}{item.name:<26}{item.when.strftime(DATE_FORMAT):<12}"
              f"{item.duration:>5}{item.relevance:>11}")


def show_all(assignments, events):
    print("\n--- Student Planner ---")
    print("\nASSIGNMENTS")
    if len(assignments) == 0:
        print("  (none yet)")
    else:
        show_assignments(assignments)
    print("\nCAMPUS EVENTS")
    if len(events) == 0:
        print("  (none yet)")
    else:
        show_events(events)


def delete_entry(assignments, events):
    print("\n--- Delete an Entry ---")
    print("1. Delete an assignment")
    print("2. Delete an event")
    choice = input("Enter your choice: ").strip()
    if choice == "1":
        the_list = assignments
    elif choice == "2":
        the_list = events
    else:
        print("Invalid choice!")
        return
    if len(the_list) == 0:
        print("Nothing to delete.")
        return
    if choice == "1":
        show_assignments(the_list)
    else:
        show_events(the_list)
    number = ask_whole("Number to delete (0 to cancel): ", 0, len(the_list))
    if number == 0:
        print("Cancelled.")
        return
    removed = the_list.pop(number - 1)
    if choice == "1":
        save_assignments(the_list)
    else:
        save_events(the_list)
    print(f"Deleted: {removed.name}")


# ---------------------------------------------------------------
# MODULE 3: PRIORITY RANKING ENGINE
# ---------------------------------------------------------------
def get_score_of(pair):
    return pair[0]                    # pair is (score, item)


def rank_items(assignments, events, today):
    """Return a list of (score, item) tuples, highest score first."""
    ranked = []
    for item in assignments + events:
        if item.kind() == "Event" and item.days_left(today) < 0:
            continue                  # event already happened - skip it
        ranked.append((item.score(today), item))
    ranked.sort(key=get_score_of, reverse=True)
    return ranked


def describe_days(item, today):
    days = item.days_left(today)
    if days < 0:
        return f"OVERDUE by {-days}d"
    if days == 0:
        return "TODAY"
    return f"in {days}d"


def show_ranking(assignments, events, today):
    print("\n--- Priority Ranking ---")
    ranked = rank_items(assignments, events, today)
    if len(ranked) == 0:
        print("Nothing to rank yet. Add some assignments or events first.")
        return
    print(f"{'Rank':<5}{'Type':<12}{'Name':<26}{'When':<12}{'Left':<16}{'Score':>6}")
    for rank, (score, item) in enumerate(ranked, 1):
        print(f"{rank:<5}{item.kind():<12}{item.name:<26}"
              f"{item.when.strftime(DATE_FORMAT):<12}{describe_days(item, today):<16}{score:>6}")
    best = ranked[0][1]
    print(f"\nDo this first: {best.name} ({best.kind()}, {describe_days(best, today)})")


# ---------------------------------------------------------------
# MODULE 4: CONFLICT DETECTOR
# ---------------------------------------------------------------
def find_conflicts(assignments, events, today):
    """Return a list of (event, assignment, free_hours) for every conflict."""
    conflicts = []
    for event in events:
        if event.days_left(today) < 0:
            continue                  # old event
        for work in assignments:
            days = work.days_left(today)
            if days < 0:
                continue              # overdue - handled in the report
            if event.when > work.when:
                continue              # event is after the deadline
            free_hours = days * STUDY_HOURS_PER_DAY - event.duration
            if free_hours < work.get_effort():
                conflicts.append((event, work, free_hours))
    return conflicts


def show_conflicts(assignments, events, today):
    print("\n--- Conflict Detector ---")
    conflicts = find_conflicts(assignments, events, today)
    if len(conflicts) == 0:
        print("No conflicts found. Your events fit before your deadlines.")
        return
    print(f"{len(conflicts)} conflict(s) found:\n")
    for event, work, free_hours in conflicts:
        shortage = work.get_effort() - max(free_hours, 0)
        print(f"WARNING: '{event.name}' ({event.duration}h on "
              f"{event.when.strftime(DATE_FORMAT)})")
        print(f"   clashes with '{work.name}' due {work.when.strftime(DATE_FORMAT)}")
        print(f"   free study time = {free_hours:g}h, needed = {work.get_effort():g}h, "
              f"short by {shortage:g}h")


# ---------------------------------------------------------------
# MODULE 5: REPORT GENERATOR
# ---------------------------------------------------------------
def build_report(assignments, events, today):
    ranked = rank_items(assignments, events, today)
    lines = []
    lines.append("PRIORITYDESK REPORT - " + today.strftime(DATE_FORMAT))
    lines.append("=" * 50)

    lines.append("\nTOP 5 PRIORITIES")
    if len(ranked) == 0:
        lines.append("  Nothing to show.")
    for rank, (score, item) in enumerate(ranked[:5], 1):
        lines.append(f"  {rank}. {item.name} [{item.kind()}] - {describe_days(item, today)} "
                     f"(score {score})")

    lines.append("\nOVERDUE ASSIGNMENTS")
    found = False
    for work in assignments:
        if work.days_left(today) < 0:
            lines.append(f"  ! {work.name} ({work.subject}) was due {work.when.strftime(DATE_FORMAT)}")
            found = True
    if not found:
        lines.append("  None - great!")

    lines.append("\nEVENT CONFLICTS")
    conflicts = find_conflicts(assignments, events, today)
    if len(conflicts) == 0:
        lines.append("  None.")
    for event, work, free_hours in conflicts:
        lines.append(f"  ! {event.name} vs {work.name}: only {free_hours:g}h free, "
                     f"{work.get_effort():g}h needed")

    lines.append("\nEVENTS YOU CAN SAFELY SKIP (relevance 1-2)")
    found = False
    for event in events:
        if event.relevance <= 2 and event.days_left(today) >= 0:
            lines.append(f"  - {event.name} on {event.when.strftime(DATE_FORMAT)}")
            found = True
    if not found:
        lines.append("  None.")
    return lines


def generate_report(assignments, events, today):
    print()
    lines = build_report(assignments, events, today)
    for line in lines:
        print(line)
    answer = input("\nSave this report to a TXT file? (y/n): ").strip().lower()
    if answer == "y":
        with open(REPORT_FILE, "w") as file:
            file.write("\n".join(lines) + "\n")
        print("Report saved as", REPORT_FILE)


# ---------------------------------------------------------------
# MODULE 6: DATA ANALYSIS (Activity 7)
# ---------------------------------------------------------------
def hours_by_subject(assignments):
    totals = {}                       # dictionary counting pattern
    for work in assignments:
        if work.subject in totals:
            totals[work.subject] += work.get_effort()
        else:
            totals[work.subject] = work.get_effort()
    return totals


def count_by_priority(assignments):
    counts = {"High": 0, "Medium": 0, "Low": 0}
    for work in assignments:
        counts[work.get_priority()] += 1
    return counts


def busy_days(assignments, events):
    """Dates that have 2 or more things happening (pattern identification)."""
    per_day = {}
    for item in assignments + events:
        key = item.when.strftime(DATE_FORMAT)
        per_day[key] = per_day.get(key, 0) + 1
    busy = {}
    for day, count in per_day.items():
        if count >= 2:
            busy[day] = count
    return busy


def draw_text_bar(value, biggest, width=20):
    if biggest == 0:
        return ""
    return "#" * int(round(value / biggest * width))


def show_analysis(assignments, events, today):
    print("\n--- Data Analysis ---")
    if len(assignments) == 0:
        print("Add some assignments first.")
        return

    totals = hours_by_subject(assignments)
    biggest = max(totals.values())
    print("\nTable 1: Effort hours by subject")
    print(f"{'Subject':<12}{'Hours':>6}  Bar")
    for subject, hours in totals.items():
        print(f"{subject:<12}{hours:>6g}  {draw_text_bar(hours, biggest)}")

    counts = count_by_priority(assignments)
    print("\nTable 2: Assignments by priority")
    for label in ["High", "Medium", "Low"]:
        print(f"{label:<12}{counts[label]:>6}")

    total_hours = sum(totals.values())
    average = total_hours / len(assignments)
    heaviest = max(totals, key=totals.get)
    print("\nKey insights")
    print(f"  - Total work pending: {total_hours:g} hours across {len(assignments)} assignments")
    print(f"  - Average effort per assignment: {average:.1f} hours")
    print(f"  - Heaviest subject: {heaviest} ({totals[heaviest]:g}h, "
          f"{totals[heaviest] / total_hours * 100:.0f}% of all work)")

    busy = busy_days(assignments, events)
    if len(busy) == 0:
        print("  - No day has two or more items.")
    else:
        text = ", ".join(f"{day} ({count} items)" for day, count in sorted(busy.items()))
        print("  - Busy days:", text)

    # workload in the next 7 days compared with study capacity
    week_hours = 0
    for work in assignments:
        if 0 <= work.days_left(today) <= 7:
            week_hours += work.get_effort()
    capacity = 7 * STUDY_HOURS_PER_DAY
    print(f"  - Work due in the next 7 days: {week_hours:g}h "
          f"(you can study about {capacity}h)")
    if week_hours > capacity:
        print("    -> Overloaded week! Skip low-relevance events.")
    else:
        print("    -> This week looks manageable.")



# ---------------------------------------------------------------
# FUTURE IMPROVEMENT (placeholder - Activity 3 module not built yet)
# ---------------------------------------------------------------
def weekly_timetable():
    pass                              # planned: suggest study slots per day


# ---------------------------------------------------------------
# MAIN MENU
# ---------------------------------------------------------------
def show_menu():
    print("\n===== PriorityDesk - Student Planner =====")
    print("1. Add Assignment")
    print("2. Add Campus Event")
    print("3. Show All Entries")
    print("4. Delete Entry")
    print("5. Rank All Items")
    print("6. Detect Conflicts")
    print("7. Generate Priority Report")
    print("8. Data Analysis")
    print("9. Exit")


def main():
    assignments = load_assignments()
    events = load_events()
    while True:
        today = date.today()
        show_menu()
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            add_assignment(assignments)
        elif choice == "2":
            add_event(events)
        elif choice == "3":
            show_all(assignments, events)
        elif choice == "4":
            delete_entry(assignments, events)
        elif choice == "5":
            show_ranking(assignments, events, today)
        elif choice == "6":
            show_conflicts(assignments, events, today)
        elif choice == "7":
            generate_report(assignments, events, today)
        elif choice == "8":
            show_analysis(assignments, events, today)
        elif choice == "9":
            print("Thank you!")
            break
        else:
            print("Invalid choice! Please enter a number from 1 to 9.")


if __name__ == "__main__":
    main()
