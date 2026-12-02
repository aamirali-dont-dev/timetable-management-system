import tkinter as tk
from tkinter import ttk, messagebox

from models import Days, minutes_to_time, normalize_code, normalize_day
from timetable import Timetable
from storage import load
from display import filter_by_teacher, filter_by_section, filter_by_day


COLUMNS = [
    ("id", "ID", 50),
    ("day", "Day", 100),
    ("start", "Start", 70),
    ("end", "End", 70),
    ("course", "Course", 240),
    ("teacher", "Teacher", 160),
    ("section", "Section", 100),
    ("room", "Room", 80),
]

FILTERS = {
    "Teacher": (filter_by_teacher, normalize_code, "for teacher"),
    "Section": (filter_by_section, normalize_code, "for section"),
    "Day": (filter_by_day, normalize_day, "on"),
}


def sort_key(session):
    # Weekday order first (Monday before Tuesday), then start time
    return (Days.index(session.get_day()), session.get_start())


def count_text(n):
    return f"{n} class" if n == 1 else f"{n} classes"


class TimetableApp:
    # Main Window

    def __init__(self, root, timetable):
        self.root = root
        self.timetable = timetable
        self.current_filter = None       

        self.root.title("Automated Timetable Management System")
        self.root.geometry("950x480")

        self.build_filter_bar()
        self.table = self.build_table()
        self.status = ttk.Label(self.root, padding=(10, 0, 10, 10))
        self.status.pack(fill="x")

        self.refresh()


    def build_filter_bar(self):
        bar = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        bar.pack(fill="x")

        ttk.Label(bar, text="View classes for").pack(side="left")

        self.filter_choice = ttk.Combobox(bar, values=list(FILTERS), state="readonly", width=10)
        self.filter_choice.current(0)                
        self.filter_choice.pack(side="left", padx=5)

        self.filter_value = ttk.Entry(bar, width=15)
        self.filter_value.pack(side="left", padx=5)
        self.filter_value.bind("<Return>", lambda event: self.apply_filter())   # Enter key = Show

        ttk.Button(bar, text="Show", command=self.apply_filter).pack(side="left", padx=5)
        ttk.Button(bar, text="Show all", command=self.show_all).pack(side="left")

        ttk.Label(bar, text="e.g. T01, BSFT-3A or Mon", foreground="grey").pack(side="left", padx=10)

    def build_table(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        table = ttk.Treeview(frame, columns=[c[0] for c in COLUMNS], show="headings")
        for name, heading, width in COLUMNS:
            table.heading(name, text=heading)
            table.column(name, width=width, anchor="w")

        # Scrollbar for when there are more classes than fit in the window
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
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
            value = clean(typed)     
        except ValueError as e:
            messagebox.showerror("Invalid filter", str(e))
            return

        self.current_filter = (choice, value)
        self.refresh()

    def show_all(self):
        self.filter_value.delete(0, "end")
        self.current_filter = None
        self.refresh()


def main():
    timetable = Timetable(load())
    root = tk.Tk()
    TimetableApp(root, timetable)
    root.mainloop()


if __name__ == "__main__":
    main()