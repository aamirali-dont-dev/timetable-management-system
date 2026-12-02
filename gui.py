import tkinter as tk
from tkinter import ttk

from models import Days, minutes_to_time
from timetable import Timetable
from storage import load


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


def sort_key(session):
    # Weekday order first (Monday before Tuesday), then start time
    return (Days.index(session.get_day()), session.get_start())


class TimetableApp:
    #The main window.

    def __init__(self, root, timetable):
        self.root = root
        self.timetable = timetable

        self.root.title("Automated Timetable Management System")
        self.root.geometry("950x450")

        self.table = self.build_table()
        self.status = ttk.Label(self.root, padding=(10, 0, 10, 10))
        self.status.pack(fill="x")

        self.show_sessions(self.timetable.get_all_sessions())

    def build_table(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        table = ttk.Treeview(frame, columns=[c[0] for c in COLUMNS], show="headings")
        for name, heading, width in COLUMNS:
            table.heading(name, text=heading)
            table.column(name, width=width, anchor="w")

        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return table

    def show_sessions(self, sessions):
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

        if sessions:
            self.status.config(text=f"{len(sessions)} classes shown")
        else:
            self.status.config(text="No classes saved yet.")


def main():
    timetable = Timetable(load())
    root = tk.Tk()
    TimetableApp(root, timetable)
    root.mainloop()


if __name__ == "__main__":
    main()