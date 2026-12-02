# gui.py - Lead: tkinter front end for the timetable
# Step G1: a window that shows the saved timetable in a table.
# Step G2: a filter bar to view classes for one teacher, section or day.
# Step G3: a form to add a class, with validation, clash checks and saving.
# Step G4: click a row to load it, then update or remove that class.

import tkinter as tk
from tkinter import ttk, messagebox

from models import (Days, Teacher, Course, ClassSession, minutes_to_time,
                    time_to_minutes, normalize_code, normalize_day, name_cleaner)
from timetable import Timetable
from storage import load, save
from display import filter_by_teacher, filter_by_section, filter_by_day


COLUMNS = [
    ("id", "ID", 40),
    ("day", "Day", 85),
    ("start", "Start", 55),
    ("end", "End", 55),
    ("course", "Course", 220),
    ("teacher", "Teacher", 130),
    ("section", "Section", 80),
    ("room", "Room", 65),
]

# Filter choice -> (function that filters, function that cleans the input, word for messages)
FILTERS = {
    "Teacher": (filter_by_teacher, normalize_code, "for teacher"),
    "Section": (filter_by_section, normalize_code, "for section"),
    "Day": (filter_by_day, normalize_day, "on"),
}


# Form fields: (key, label shown, example shown next to the box)
FORM_FIELDS = [
    ("teacher_id", "Teacher ID", "e.g. T01"),
    ("teacher_name", "Teacher name", "e.g. Ayesha"),
    ("course_code", "Course code", "e.g. ACC-101"),
    ("course_name", "Course name", "e.g. Financial Accounting"),
    ("section", "Section", "e.g. BSFT-3A"),
    ("room", "Room", "e.g. R101"),
    ("start", "Start time", "24-hour, e.g. 09:00"),
    ("end", "End time", "24-hour, e.g. 10:30"),
]


def checked(label, clean, text):
    # Run one helper on one field. If it fails, say WHICH field was wrong.
    try:
        return clean(text)
    except ValueError as e:
        raise ValueError(f"{label}: {e}")


def sort_key(session):
    # Weekday order first (Monday before Tuesday), then start time
    return (Days.index(session.get_day()), session.get_start())


def count_text(n):
    return f"{n} class" if n == 1 else f"{n} classes"


class TimetableApp:
    """The main window. Holds the Timetable and every widget on screen."""

    def __init__(self, root, timetable):
        self.root = root
        self.timetable = timetable
        self.current_filter = None        # None = showing everything, else (choice, value)
        self.selected_id = None           # ID of the class loaded into the form, or None

        self.root.title("Automated Timetable Management System")
        self.root.geometry("1340x520")

        self.build_filter_bar()

        body = ttk.Frame(self.root, padding=10)        # holds the form (left) and the table (right)
        body.pack(fill="both", expand=True)
        self.build_form(body)
        self.table = self.build_table(body)
        self.status = ttk.Label(self.root, padding=(10, 0, 10, 10))
        self.status.pack(fill="x")

        self.refresh()

    def build_filter_bar(self):
        bar = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        bar.pack(fill="x")

        ttk.Label(bar, text="View classes for").pack(side="left")

        self.filter_choice = ttk.Combobox(bar, values=list(FILTERS), state="readonly", width=10)
        self.filter_choice.current(0)                 # start with "Teacher" selected
        self.filter_choice.pack(side="left", padx=5)

        self.filter_value = ttk.Entry(bar, width=15)
        self.filter_value.pack(side="left", padx=5)
        self.filter_value.bind("<Return>", lambda event: self.apply_filter())   # Enter key = Show

        ttk.Button(bar, text="Show", command=self.apply_filter).pack(side="left", padx=5)
        ttk.Button(bar, text="Show all", command=self.show_all).pack(side="left")

        ttk.Label(bar, text="e.g. T01, BSFT-3A or Mon", foreground="grey").pack(side="left", padx=10)

    def build_form(self, parent):
        form = ttk.LabelFrame(parent, text="Class details", padding=10)
        form.pack(side="left", fill="y", padx=(0, 10))

        self.entries = {}
        for row, (key, label, hint) in enumerate(FORM_FIELDS):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", pady=3)
            entry = ttk.Entry(form, width=24)
            entry.grid(row=row, column=1, pady=3)
            ttk.Label(form, text=hint, foreground="grey").grid(row=row, column=2, sticky="w", padx=5)
            self.entries[key] = entry

        # Day is a dropdown, so only Monday-Friday can be picked
        day_row = len(FORM_FIELDS)
        ttk.Label(form, text="Day").grid(row=day_row, column=0, sticky="w", pady=3)
        self.day_choice = ttk.Combobox(form, values=Days, state="readonly", width=21)
        self.day_choice.current(0)
        self.day_choice.grid(row=day_row, column=1, pady=3, sticky="w")

        # When a known teacher ID / course code is typed, fill in the saved name
        self.entries["teacher_id"].bind("<FocusOut>", lambda event: self.fill_known_name("teacher"))
        self.entries["course_code"].bind("<FocusOut>", lambda event: self.fill_known_name("course"))

        buttons = ttk.Frame(form)
        buttons.grid(row=day_row + 1, column=0, columnspan=3, pady=(12, 0), sticky="w")
        ttk.Button(buttons, text="Add class", command=self.add_class).pack(side="left")
        self.update_button = ttk.Button(buttons, text="Update class", command=self.update_class, state="disabled")
        self.update_button.pack(side="left", padx=5)
        self.remove_button = ttk.Button(buttons, text="Remove class", command=self.remove_class, state="disabled")
        self.remove_button.pack(side="left")
        ttk.Button(buttons, text="Clear form", command=self.clear_form).pack(side="left", padx=5)

        # Shows which class Update/Remove will act on
        self.selected_label = ttk.Label(form, text="No class selected. Click a row to edit it.", foreground="grey")
        self.selected_label.grid(row=day_row + 2, column=0, columnspan=3, sticky="w", pady=(8, 0))

    def build_table(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(side="left", fill="both", expand=True)

        table = ttk.Treeview(frame, columns=[c[0] for c in COLUMNS], show="headings")
        for name, heading, width in COLUMNS:
            table.heading(name, text=heading)
            table.column(name, width=width, anchor="w")

        # Scrollbar for when there are more classes than fit in the window
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        table.bind("<<TreeviewSelect>>", lambda event: self.load_selected())   # click a row
        return table

    def show_sessions(self, sessions, status_text):
        # Clear the old rows, then add one row per class, sorted
        for row in self.table.get_children():
            self.table.delete(row)

        for s in sorted(sessions, key=sort_key):
            self.table.insert(
                "", "end",
                iid=str(s.get_session_id()),     # row ID = session ID, used later for update/remove
                values=(
                    s.get_session_id(),
                    s.get_day(),
                    minutes_to_time(s.get_start()),
                    minutes_to_time(s.get_end()),
                    str(s.get_course()),
                    str(s.get_teacher()),
                    s.get_section_id(),
                    s.get_room_id(),
                ),
            )

        self.status.config(text=status_text)

        # If the selected class was removed or filtered out, forget it
        if self.selected_id is not None and not self.table.exists(str(self.selected_id)):
            self.set_selected(None)

    def refresh(self):
        # Redraw the table using whatever view is currently active.
        # Later steps call this after every add, update or remove.
        all_sessions = self.timetable.get_all_sessions()

        if self.current_filter is None:
            if all_sessions:
                text = f"Showing all {count_text(len(all_sessions))}"
            else:
                text = "No classes saved yet."
            self.show_sessions(all_sessions, text)
            return

        choice, value = self.current_filter
        filter_func, _, word = FILTERS[choice]
        matches = filter_func(all_sessions, value)
        if matches:
            text = f"Showing {count_text(len(matches))} {word} {value}"
        else:
            text = f"No classes found {word} {value}"
        self.show_sessions(matches, text)

    def apply_filter(self):
        choice = self.filter_choice.get()
        typed = self.filter_value.get()

        if not typed.strip():
            messagebox.showinfo("Nothing to filter by", f"Type a {choice.lower()} to view, or press Show all.")
            return

        _, clean, _ = FILTERS[choice]
        try:
            value = clean(typed)          # e.g. "t01" -> "T01", "mon" -> "Monday"
        except ValueError as e:
            messagebox.showerror("Invalid filter", str(e))
            return

        self.current_filter = (choice, value)
        self.refresh()

    def show_all(self):
        self.filter_value.delete(0, "end")
        self.current_filter = None
        self.refresh()

    # FORM

    def known_names(self, kind, ignore_id=None):
        # {code: name} for every teacher (or course) already in the timetable.
        # ignore_id skips one class (used by Update in the next step).
        names = {}
        for s in self.timetable.get_all_sessions():
            if s.get_session_id() == ignore_id:
                continue
            item = s.get_teacher() if kind == "teacher" else s.get_course()
            names[item.get_code()] = item.get_name()
        return names

    def fill_known_name(self, kind):
        if kind == "teacher":
            code_key, name_key = "teacher_id", "teacher_name"
        else:
            code_key, name_key = "course_code", "course_name"
        try:
            code = normalize_code(self.entries[code_key].get())
        except ValueError:
            return                                   # not a valid code yet: nothing to fill
        known = self.known_names(kind).get(code)
        if known and not self.entries[name_key].get().strip():
            self.entries[name_key].insert(0, known)

    def read_form(self, session_id=None):
        # Turn the form into a ClassSession. Raises ValueError naming the field that is wrong.
        text = {key: entry.get() for key, entry in self.entries.items()}

        teacher_id = checked("Teacher ID", normalize_code, text["teacher_id"])
        teacher_name = checked("Teacher name", name_cleaner, text["teacher_name"])
        course_code = checked("Course code", normalize_code, text["course_code"])
        course_name = checked("Course name", name_cleaner, text["course_name"])
        section = checked("Section", normalize_code, text["section"])
        room = checked("Room", normalize_code, text["room"])
        day = checked("Day", normalize_day, self.day_choice.get())
        start = checked("Start time", time_to_minutes, text["start"])
        end = checked("End time", time_to_minutes, text["end"])

        if end <= start:
            raise ValueError(f"End time ({minutes_to_time(end)}) must be later than "
                             f"start time ({minutes_to_time(start)}).")

        # Consistent identifiers: one ID always means the same teacher / course
        known = self.known_names("teacher", ignore_id=session_id).get(teacher_id)
        if known and known != teacher_name:
            raise ValueError(f"Teacher {teacher_id} is already saved as '{known}'. "
                             f"Use that name, or a different teacher ID.")
        known = self.known_names("course", ignore_id=session_id).get(course_code)
        if known and known != course_name:
            raise ValueError(f"Course {course_code} is already saved as '{known}'. "
                             f"Use that name, or a different course code.")

        return ClassSession(Teacher(teacher_id, teacher_name), Course(course_code, course_name),
                            section, room, day, start, end, session_id)

    def save_changes(self):
        # Save after every successful change. Warn if the file could not be written.
        if not save(self.timetable.get_all_sessions()):
            messagebox.showwarning(
                "Not saved",
                "The change was made, but it could not be saved to timetable.json.\n"
                "It will be lost when the program closes.")

    def add_class(self):
        try:
            session = self.read_form()
        except ValueError as e:
            self.status.config(text="Class not added: check the details.")
            messagebox.showerror("Check the class details", str(e))
            return

        ids_before = {s.get_session_id() for s in self.timetable.get_all_sessions()}
        problems = self.timetable.add_session(session)      # checks clashes before saving
        if problems:
            self.status.config(text=f"Class not added: {len(problems)} scheduling conflict(s).")
            messagebox.showerror("Class not added: scheduling conflict", "\n\n".join(problems))
            return

        self.save_changes()
        self.refresh()

        # Find the new class's ID and highlight its row
        new_id = [s.get_session_id() for s in self.timetable.get_all_sessions()
                  if s.get_session_id() not in ids_before][0]
        if self.table.exists(str(new_id)):
            self.table.selection_set(str(new_id))
            self.table.see(str(new_id))
            self.status.config(text=f"Added class {new_id}.")
        else:
            self.status.config(text=f"Added class {new_id}. It isn't in the current view; press Show all to see it.")

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.day_choice.current(0)
        self.set_selected(None)
        self.table.selection_remove(self.table.selection())

    # update and remove

    def set_selected(self, session_id):
        # Remember which class the form is editing, and turn Update/Remove on or off
        self.selected_id = session_id
        if session_id is None:
            self.update_button.config(state="disabled")
            self.remove_button.config(state="disabled")
            self.selected_label.config(text="No class selected. Click a row to edit it.")
        else:
            self.update_button.config(state="normal")
            self.remove_button.config(state="normal")
            self.selected_label.config(text=f"Editing class {session_id}. Change the details, then Update.")

    def load_selected(self):
        # Copy the clicked row's class into the form
        chosen = self.table.selection()
        if not chosen:
            return
        session = self.timetable.find_session(int(chosen[0]))     # row ID = session ID
        if session is None:
            return

        values = {
            "teacher_id": session.get_teacher().get_code(),
            "teacher_name": session.get_teacher().get_name(),
            "course_code": session.get_course().get_code(),
            "course_name": session.get_course().get_name(),
            "section": session.get_section_id(),
            "room": session.get_room_id(),
            "start": minutes_to_time(session.get_start()),
            "end": minutes_to_time(session.get_end()),
        }
        for key, entry in self.entries.items():
            entry.delete(0, "end")
            entry.insert(0, values[key])
        self.day_choice.set(session.get_day())
        self.set_selected(session.get_session_id())

    def update_class(self):
        session_id = self.selected_id
        if session_id is None:
            return
        try:
            new_session = self.read_form(session_id)
        except ValueError as e:
            self.status.config(text=f"Class {session_id} not updated: check the details.")
            messagebox.showerror("Check the class details", str(e))
            return

        # Timetable checks clashes, ignoring this class's old version.
        # If anything clashes, the old class is left exactly as it was.
        problems = self.timetable.update_session(session_id, new_session)
        if problems:
            self.status.config(text=f"Class {session_id} not updated: it is unchanged.")
            messagebox.showerror(f"Class {session_id} not updated: scheduling conflict",
                                 "\n\n".join(problems) + f"\n\nClass {session_id} has been left unchanged.")
            return

        self.save_changes()
        self.refresh()
        if self.table.exists(str(session_id)):
            self.table.selection_set(str(session_id))
            self.table.see(str(session_id))
            self.status.config(text=f"Updated class {session_id}.")
        else:
            self.status.config(text=f"Updated class {session_id}. It isn't in the current view; press Show all to see it.")

    def remove_class(self):
        session_id = self.selected_id
        if session_id is None:
            return
        session = self.timetable.find_session(session_id)
        if session is None:
            self.set_selected(None)
            return

        # Removing can't be undone, so confirm first
        if not messagebox.askyesno("Remove class", f"Remove class {session_id}?\n\n{session}"):
            return

        if not self.timetable.remove_session(session_id):
            messagebox.showerror("Not removed", f"No class found with ID {session_id}.")
            return

        self.save_changes()
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.set_selected(None)
        self.refresh()
        self.status.config(text=f"Removed class {session_id}.")


def main():
    timetable = Timetable(load())
    root = tk.Tk()
    TimetableApp(root, timetable)
    root.mainloop()


if __name__ == "__main__":
    main()