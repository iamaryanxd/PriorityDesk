# Test file for PriorityDesk - run with:  python test_priority_desk.py
# Part 1 tests the functions directly. Part 2 runs the whole program with typed input.
import os
import subprocess
import sys
import tempfile
from datetime import date

from priority_desk import (parse_date, parse_priority, parse_number, parse_whole,
                           Assignment, Event, rank_items, find_conflicts,
                           hours_by_subject, count_by_priority, busy_days)

TODAY = date(2026, 11, 26)        # fixed date so results never change
results = []


def check(number, description, condition):
    result = "Pass" if condition else "Fail"
    results.append((number, description, result))
    print(f"Test {number:>2}: {description:<62} {result}")


print("=== PART 1: function tests ===")
# --- validation ---
check(1, "parse_date('10-12-2026') gives 10 Dec 2026", parse_date("10-12-2026") == date(2026, 12, 10))
check(2, "parse_date accepts slashes '10/12/2026'", parse_date("10/12/2026") == date(2026, 12, 10))
check(3, "parse_date('32/13/2026') is rejected (invalid)", parse_date("32/13/2026") is None)
check(4, "parse_date('29-02-2027') rejected (not a leap year)", parse_date("29-02-2027") is None)
check(5, "parse_priority(' high ') -> 'High' (spaces/case cleaned)", parse_priority(" high ") == "High")
check(6, "parse_priority('abc') is rejected (invalid)", parse_priority("abc") is None)
check(7, "parse_number('abc', 1, 5) rejected (not a number)", parse_number("abc", 1, 5) is None)
check(8, "parse_whole('5', 1, 5) accepted (upper boundary)", parse_whole("5", 1, 5) == 5)
check(9, "parse_whole('6', 1, 5) rejected (just above boundary)", parse_whole("6", 1, 5) is None)
check(10, "parse_number('0', 0.5, 50) rejected (below minimum)", parse_number("0", 0.5, 50) is None)

# --- ranking ---
soon_high = Assignment("Maths", "Soon High", date(2026, 11, 28), "High", 6)
far_low = Assignment("English", "Far Low", date(2026, 12, 20), "Low", 2)
overdue = Assignment("Python", "Late One", date(2026, 11, 24), "Medium", 2)
event_ok = Event("Workshop", date(2026, 12, 1), 2, 5)
event_old = Event("Old Fest", date(2026, 11, 20), 3, 5)

ranked = rank_items([far_low, soon_high], [], TODAY)
check(11, "Near High-priority assignment ranks above far Low one", ranked[0][1].name == "Soon High")
ranked = rank_items([soon_high, overdue], [], TODAY)
check(12, "Overdue assignment gets urgency 10 and ranks first", ranked[0][1].name == "Late One")
ranked = rank_items([], [event_old, event_ok], TODAY)
check(13, "Past event is skipped from the ranking", len(ranked) == 1)
check(14, "Empty lists give an empty ranking (no crash)", rank_items([], [], TODAY) == [])
due_today = Assignment("Maths", "Today", date(2026, 11, 26), "Low", 1)
check(15, "Boundary: item due today has urgency 10", due_today.urgency(TODAY) == 10)

# --- conflicts ---
work = Assignment("Maths", "Six Hour Task", date(2026, 11, 27), "High", 6)
party = Event("Party", date(2026, 11, 27), 3, 1)
check(16, "Conflict: 3h event, 6h task due in 1 day -> flagged", len(find_conflicts([work], [party], TODAY)) == 1)
easy = Assignment("Maths", "Easy Task", date(2026, 12, 10), "Low", 2)
check(17, "No conflict when plenty of time is left", find_conflicts([easy], [party], TODAY) == [])
late_event = Event("Late Event", date(2026, 12, 15), 5, 3)
check(18, "Event AFTER the deadline is not a conflict", find_conflicts([work], [late_event], TODAY) == [])

# --- analysis ---
data = [soon_high, far_low, Assignment("Maths", "Another", date(2026, 12, 2), "High", 4)]
check(19, "hours_by_subject adds hours per subject (Maths = 10)", hours_by_subject(data)["Maths"] == 10)
check(20, "count_by_priority counts 2 High and 1 Low", count_by_priority(data) == {"High": 2, "Medium": 0, "Low": 1})
check(21, "busy_days finds a day with 2 items", "28-11-2026" in busy_days([soon_high], [Event("E", date(2026, 11, 28), 1, 1)]))

# --- encapsulation ---
a = Assignment("Maths", "X", date(2026, 12, 1), "Low", 2)
check(22, "set_priority('Urgent') is refused, old value kept", a.set_priority("Urgent") is False and a.get_priority() == "Low")
check(23, "set_priority('High') is accepted", a.set_priority("High") is True and a.get_priority() == "High")

print("\n=== PART 2: whole-program tests (typed input) ===")
HERE = os.path.dirname(os.path.abspath(__file__))


def run_program(typed_input, start_with_files=True):
    """Run the program in a clean temp folder and return what it printed."""
    folder = tempfile.mkdtemp()
    if start_with_files:
        for name in ["assignments.csv", "events.csv"]:
            with open(os.path.join(HERE, name)) as src, open(os.path.join(folder, name), "w") as dst:
                dst.write(src.read())
    done = subprocess.run([sys.executable, os.path.join(HERE, "priority_desk.py")],
                          input=typed_input, capture_output=True, text=True, cwd=folder)
    return done.stdout + done.stderr, folder


text, folder = run_program("1\nMaths\nTest Task\n10-12-2026\nMedium\n3\n3\n9\n")
check(24, "Add assignment -> success message and shown in list",
      "Assignment added successfully!" in text and "Test Task" in text)
saved = open(os.path.join(folder, "assignments.csv")).read()
check(25, "New assignment is saved in assignments.csv", "Test Task" in saved)

text, folder = run_program("1\nMaths\nBad Date Task\n32/13/2026\n10-12-2026\nabc\nHigh\nxyz\n2\n9\n")
check(26, "Bad date, bad priority and bad effort are re-asked (no crash)",
      text.count("Error:") == 3 and "Assignment added successfully!" in text and "Traceback" not in text)

text, folder = run_program("99\nhello\n\n9\n")
check(27, "Invalid menu choices show an error and the menu returns",
      text.count("Invalid choice!") == 3 and "Thank you!" in text)

text, folder = run_program("3\n5\n6\n7\nn\n8\n9\n", start_with_files=False)
check(28, "Missing CSV files are created; empty data causes no crash",
      "Traceback" not in text and os.path.exists(os.path.join(folder, "assignments.csv")))

with open(os.path.join(HERE, "events.csv")) as f:
    pass
text, folder = run_program("4\n1\n1\n3\n9\n")
check(29, "Delete assignment #1 removes it from the CSV file",
      "Deleted:" in text and "Calculus Assignment 3" not in open(os.path.join(folder, "assignments.csv")).read())

folder = tempfile.mkdtemp()
with open(os.path.join(folder, "assignments.csv"), "w") as f:
    f.write("Subject,Name,Deadline,Priority,Effort\nMaths,Good,10-12-2026,High,3\nBROKEN ROW\nMaths,Bad,99-99-9999,High,3\n")
done = subprocess.run([sys.executable, os.path.join(HERE, "priority_desk.py")], input="3\n9\n",
                      capture_output=True, text=True, cwd=folder)
check(30, "Damaged CSV rows are skipped, good rows still load",
      "Skipped a damaged row" in done.stdout and "Good" in done.stdout and "Traceback" not in done.stderr)

text, folder = run_program("7\ny\n9\n")
check(31, "Report is saved to priority_report.txt",
      os.path.exists(os.path.join(folder, "priority_report.txt")))

text, folder = run_program("1\nMaths\ncalculus assignment 3\n3\n9\n")
check(32, "Duplicate assignment name is refused (in / not in check)",
      "already exists" in text and "Assignment added successfully!" not in text)

passed = sum(1 for r in results if r[2] == "Pass")
print(f"\nSUMMARY: {passed} of {len(results)} tests passed")
