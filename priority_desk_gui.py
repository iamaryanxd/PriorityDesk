# PriorityDesk GUI - very basic tkinter front end
# Put this file in the SAME folder as priority_desk.py and run:
#     python priority_desk_gui.py
#
# It reuses all the logic (classes, ranking, conflicts, report, analysis)
# from priority_desk.py, so nothing is duplicated.

import io
import tkinter as tk
from contextlib import redirect_stdout
from datetime import date
from tkinter import ttk, messagebox

import priority_desk as pd


class PriorityDeskApp:
    def __init__(self, root):
        self.root = root
        root.title("PriorityDesk - Student Planner")
        root.geometry("800x520")

        self.assignments = pd.load_assignments()
        self.events = pd.load_events()

        self.tabs = ttk.Notebook(root)
        self.tabs.pack(fill="both", expand=True, padx=8, pady=8)

        self.build_add_assignment_tab()
        self.build_add_event_tab()
        self.build_entries_tab()
        self.ranking_box = self.build_text_tab("Ranking")
        self.conflict_box = self.build_text_tab("Conflicts")
        self.report_box = self.build_report_tab()
        self.analysis_box = self.build_text_tab("Analysis")

        self.refresh_all()

    # ------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------
    def make_form(self, parent, labels):
        """Create label + entry rows. Returns a dict of entry widgets."""
        entries = {}
        for row, label in enumerate(labels):
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=10, pady=6)
            entry = ttk.Entry(parent, width=35)
            entry.grid(row=row, column=1, padx=10, pady=6)
            entries[label] = entry
        return entries

    def capture(self, function, *args):
        """Run a function that prints and return its output as a string."""
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            function(*args)
        return buffer.getvalue().strip()

    def set_text(self, box, text):
        box.config(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.config(state="disabled")

    def make_text_box(self, parent):
        frame = ttk.Frame(parent)
        box = tk.Text(frame, font=("Courier New", 10), wrap="none", state="disabled")
        scroll = ttk.Scrollbar(frame, command=box.yview)
        box.config(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        box.pack(side="left", fill="both", expand=True)
        return frame, box

    # ------------------------------------------------------------
    # tab 1: add assignment
    # ------------------------------------------------------------
    def build_add_assignment_tab(self):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text="Add Assignment")

        labels = ["Subject", "Assignment name", "Deadline (DD-MM-YYYY)",
                  "Priority (High/Medium/Low)", "Effort hours (0.5 - 50)"]
        self.a_entries = self.make_form(tab, labels)
        self.a_labels = labels

        ttk.Button(tab, text="Add Assignment",
                   command=self.add_assignment).grid(row=len(labels), column=1,
                                                     sticky="w", padx=10, pady=12)

    def add_assignment(self):
        e = self.a_entries
        subject = e[self.a_labels[0]].get().strip().title()
        name = e[self.a_labels[1]].get().strip()
        when = pd.parse_date(e[self.a_labels[2]].get())
        priority = pd.parse_priority(e[self.a_labels[3]].get())
        effort = pd.parse_number(e[self.a_labels[4]].get(), 0.5, 50)

        if subject == "" or name == "":
            messagebox.showerror("Error", "Subject and name cannot be empty.")
        elif name.lower() in [w.name.lower() for w in self.assignments]:
            messagebox.showerror("Error", "An assignment with this name already exists.")
        elif when is None:
            messagebox.showerror("Error", "Enter a real date as DD-MM-YYYY (e.g. 10-12-2026).")
        elif priority is None:
            messagebox.showerror("Error", "Priority must be High, Medium or Low.")
        elif effort is None:
            messagebox.showerror("Error", "Effort must be a number between 0.5 and 50.")
        else:
            self.assignments.append(pd.Assignment(subject, name, when, priority, effort))
            pd.save_assignments(self.assignments)
            for entry in e.values():
                entry.delete(0, "end")
            messagebox.showinfo("Done", "Assignment added successfully!")
            self.refresh_all()

    # ------------------------------------------------------------
    # tab 2: add event
    # ------------------------------------------------------------
    def build_add_event_tab(self):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text="Add Event")

        labels = ["Event name", "Event date (DD-MM-YYYY)",
                  "Duration hours (0.5 - 24)", "Relevance (1 low - 5 high)"]
        self.e_entries = self.make_form(tab, labels)
        self.e_labels = labels

        ttk.Button(tab, text="Add Event",
                   command=self.add_event).grid(row=len(labels), column=1,
                                                sticky="w", padx=10, pady=12)

    def add_event(self):
        e = self.e_entries
        name = e[self.e_labels[0]].get().strip()
        when = pd.parse_date(e[self.e_labels[1]].get())
        duration = pd.parse_number(e[self.e_labels[2]].get(), 0.5, 24)
        relevance = pd.parse_whole(e[self.e_labels[3]].get(), 1, 5)

        if name == "":
            messagebox.showerror("Error", "Event name cannot be empty.")
        elif when is None:
            messagebox.showerror("Error", "Enter a real date as DD-MM-YYYY (e.g. 10-12-2026).")
        elif duration is None:
            messagebox.showerror("Error", "Duration must be a number between 0.5 and 24.")
        elif relevance is None:
            messagebox.showerror("Error", "Relevance must be a whole number from 1 to 5.")
        else:
            self.events.append(pd.Event(name, when, duration, relevance))
            pd.save_events(self.events)
            for entry in e.values():
                entry.delete(0, "end")
            messagebox.showinfo("Done", "Event added successfully!")
            self.refresh_all()

    # ------------------------------------------------------------
    # tab 3: all entries + delete
    # ------------------------------------------------------------
    def build_entries_tab(self):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text="All Entries")

        ttk.Label(tab, text="ASSIGNMENTS").pack(anchor="w", padx=8, pady=(8, 0))
        self.a_tree = ttk.Treeview(
            tab, columns=("subject", "name", "deadline", "priority", "hours"),
            show="headings", height=6)
        for col, text in zip(self.a_tree["columns"],
                             ["Subject", "Name", "Deadline", "Priority", "Hours"]):
            self.a_tree.heading(col, text=text)
            self.a_tree.column(col, width=120)
        self.a_tree.pack(fill="x", padx=8)
        ttk.Button(tab, text="Delete selected assignment",
                   command=self.delete_assignment).pack(anchor="w", padx=8, pady=4)

        ttk.Label(tab, text="CAMPUS EVENTS").pack(anchor="w", padx=8, pady=(8, 0))
        self.e_tree = ttk.Treeview(
            tab, columns=("name", "date", "hours", "relevance"),
            show="headings", height=6)
        for col, text in zip(self.e_tree["columns"],
                             ["Name", "Date", "Hours", "Relevance"]):
            self.e_tree.heading(col, text=text)
            self.e_tree.column(col, width=150)
        self.e_tree.pack(fill="x", padx=8)
        ttk.Button(tab, text="Delete selected event",
                   command=self.delete_event).pack(anchor="w", padx=8, pady=4)

    def delete_assignment(self):
        selected = self.a_tree.selection()
        if not selected:
            messagebox.showwarning("Delete", "Select an assignment first.")
            return
        index = self.a_tree.index(selected[0])
        removed = self.assignments.pop(index)
        pd.save_assignments(self.assignments)
        messagebox.showinfo("Deleted", f"Deleted: {removed.name}")
        self.refresh_all()

    def delete_event(self):
        selected = self.e_tree.selection()
        if not selected:
            messagebox.showwarning("Delete", "Select an event first.")
            return
        index = self.e_tree.index(selected[0])
        removed = self.events.pop(index)
        pd.save_events(self.events)
        messagebox.showinfo("Deleted", f"Deleted: {removed.name}")
        self.refresh_all()

    # ------------------------------------------------------------
    # text tabs (ranking, conflicts, analysis) and report tab
    # ------------------------------------------------------------
    def build_text_tab(self, title):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text=title)
        frame, box = self.make_text_box(tab)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        return box

    def build_report_tab(self):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text="Report")
        frame, box = self.make_text_box(tab)
        frame.pack(fill="both", expand=True, padx=8, pady=(8, 0))
        ttk.Button(tab, text="Save report to TXT",
                   command=self.save_report).pack(anchor="w", padx=8, pady=8)
        return box

    def save_report(self):
        lines = pd.build_report(self.assignments, self.events, date.today())
        with open(pd.REPORT_FILE, "w") as file:
            file.write("\n".join(lines) + "\n")
        messagebox.showinfo("Saved", f"Report saved as {pd.REPORT_FILE}")

    # ------------------------------------------------------------
    # refresh everything after any change
    # ------------------------------------------------------------
    def refresh_all(self):
        today = date.today()

        # entries tables
        self.a_tree.delete(*self.a_tree.get_children())
        for w in self.assignments:
            self.a_tree.insert("", "end", values=(
                w.subject, w.name, w.when.strftime(pd.DATE_FORMAT),
                w.get_priority(), f"{w.get_effort():g}"))
        self.e_tree.delete(*self.e_tree.get_children())
        for ev in self.events:
            self.e_tree.insert("", "end", values=(
                ev.name, ev.when.strftime(pd.DATE_FORMAT),
                f"{ev.duration:g}", ev.relevance))

        # ranking, conflicts, analysis reuse the original print functions
        self.set_text(self.ranking_box,
                      self.capture(pd.show_ranking, self.assignments, self.events, today))
        self.set_text(self.conflict_box,
                      self.capture(pd.show_conflicts, self.assignments, self.events, today))
        self.set_text(self.analysis_box,
                      self.capture(pd.show_analysis, self.assignments, self.events, today))

        # report
        lines = pd.build_report(self.assignments, self.events, today)
        self.set_text(self.report_box, "\n".join(lines))


if __name__ == "__main__":
    root = tk.Tk()
    PriorityDeskApp(root)
    root.mainloop()
