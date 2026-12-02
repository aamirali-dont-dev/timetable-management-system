# main.py - Lead: console menu for the timetable (the demo runs here)
# The menu only asks questions and shows results.
# Timetable (Member 3) makes every change, after Member 2's conflict check.

from models import (Teacher, Course, ClassSession, Days, minutes_to_time, time_to_minutes,
                    normalize_code, normalize_day, name_cleaner)
from timetable import Timetable
from storage import load, save
from display import display_timetable, display_by_teacher, display_by_section, display_by_day


MENU = """
========== TIMETABLE MANAGEMENT SYSTEM ==========
 1. View full timetable
 2. View classes for a teacher
 3. View classes for a section
 4. View classes for a day
 5. Add a class
 6. Update a class
 7. Remove a class
 0. Exit
================================================="""


def ask(label, clean, current=None):
    # Keep asking until the answer passes its helper (e.g. normalize_code).
    # When updating, pressing Enter keeps the current value.
    while True:
        prompt = f"{label} [{current}]: " if current is not None else f"{label}: "
        text = input(prompt)
        if current is not None and not text.strip():
            return clean(current)
        try:
            return clean(text)
        except ValueError as e:
            print(f"   Invalid {label.lower()}: {e}. Try again.")


class ConsoleApp:
    def __init__(self):
        self.timetable = Timetable(load())
        print(f"Loaded {len(self.timetable.get_all_sessions())} classes from timetable.json")

    # ---------- helpers ----------

    def known_name(self, kind, code, ignore_id=None):
        # Name already saved for this teacher ID / course code, or None
        for s in self.timetable.get_all_sessions():
            if s.get_session_id() == ignore_id:
                continue
            item = s.get_teacher() if kind == "teacher" else s.get_course()
            if item.get_code() == code:
                return item.get_name()
        return None

    def ask_entity(self, kind, current=None, ignore_id=None):
        # Ask for a teacher (or course). A known code reuses its saved name,
        # so one ID always means the same teacher (consistent identifiers).
        if kind == "teacher":
            code_label, name_label, cls = "Teacher ID", "Teacher name", Teacher
        else:
            code_label, name_label, cls = "Course code", "Course name", Course

        code = ask(code_label, normalize_code, current.get_code() if current else None)
        saved = self.known_name(kind, code, ignore_id)
        if saved is not None:
            print(f"   {name_label}: {saved} (already saved for {code})")
            return cls(code, saved)

        default = current.get_name() if current and current.get_code() == code else None
        return cls(code, ask(name_label, name_cleaner, default))

    def ask_times(self, current=None):
        while True:
            start = ask("Start time (HH:MM)", time_to_minutes,
                        minutes_to_time(current.get_start()) if current else None)
            end = ask("End time (HH:MM)", time_to_minutes,
                      minutes_to_time(current.get_end()) if current else None)
            if end > start:
                return start, end
            print(f"   End time {minutes_to_time(end)} must be later than start time "
                  f"{minutes_to_time(start)}. Try again.")

    def ask_class(self, current=None):
        # Build a ClassSession from the user's answers.
        # current = the class being updated (its values are the defaults).
        ignore = current.get_session_id() if current else None
        teacher = self.ask_entity("teacher", current.get_teacher() if current else None, ignore)
        course = self.ask_entity("course", current.get_course() if current else None, ignore)
        section = ask("Section", normalize_code, current.get_section_id() if current else None)
        room = ask("Room", normalize_code, current.get_room_id() if current else None)
        day = ask("Day (Mon-Fri)", normalize_day, current.get_day() if current else None)
        start, end = self.ask_times(current)
        return ClassSession(teacher, course, section, room, day, start, end)

    def ask_id(self):
        text = input("Class ID: ").strip()
        if not text.isdigit():
            print("   Enter the class ID number shown in the timetable.")
            return None
        session = self.timetable.find_session(int(text))
        if session is None:
            print(f"   No class found with ID {text}.")
        return session

    def save_changes(self):
        if save(self.timetable.get_all_sessions()):
            print("   Saved to timetable.json")
        else:
            print("   WARNING: could not save. This change will be lost when the program closes.")

    def show_problems(self, title, problems):
        print(f"\n   {title}")
        for p in problems:
            print(f"   - {p}")

    # ---------- menu options ----------

    def view_all(self):
        display_timetable(self.timetable.get_all_sessions())

    def view_filtered(self, view, label):
        try:
            view(self.timetable.get_all_sessions(), input(f"{label}: "))
        except ValueError as e:
            print(f"   {e}")

    def add_class(self):
        print("--- Add a class ---")
        session = self.ask_class()
        problems = self.timetable.add_session(session)      # conflict check happens here
        if problems:
            self.show_problems("CLASS NOT ADDED: scheduling conflict", problems)
            return
        newest = max(s.get_session_id() for s in self.timetable.get_all_sessions())
        print(f"\n   Class added with ID {newest}: {self.timetable.find_session(newest)}")
        self.save_changes()

    def update_class(self):
        print("--- Update a class ---  (press Enter to keep a value)")
        old = self.ask_id()
        if old is None:
            return
        print(f"   Current: {old}")
        new_session = self.ask_class(current=old)
        problems = self.timetable.update_session(old.get_session_id(), new_session)
        if problems:
            self.show_problems(f"CLASS {old.get_session_id()} NOT UPDATED: scheduling conflict", problems)
            print(f"\n   Class {old.get_session_id()} is unchanged: "
                  f"{self.timetable.find_session(old.get_session_id())}")
            return
        print(f"\n   Class updated: {self.timetable.find_session(old.get_session_id())}")
        self.save_changes()

    def remove_class(self):
        print("--- Remove a class ---")
        session = self.ask_id()
        if session is None:
            return
        print(f"   {session}")
        if input("Remove this class? (y/n): ").strip().lower() != "y":
            print("   Not removed.")
            return
        self.timetable.remove_session(session.get_session_id())
        print(f"   Class {session.get_session_id()} removed.")
        self.save_changes()

    def run(self):
        actions = {
            "1": self.view_all,
            "2": lambda: self.view_filtered(display_by_teacher, "Teacher ID"),
            "3": lambda: self.view_filtered(display_by_section, "Section"),
            "4": lambda: self.view_filtered(display_by_day, "Day (Mon-Fri)"),
            "5": self.add_class,
            "6": self.update_class,
            "7": self.remove_class,
        }
        while True:
            print(MENU)
            choice = input("Choose an option: ").strip()
            if choice == "0":
                print("Goodbye. Your timetable is saved.")
                break
            if choice in actions:
                print()
                actions[choice]()
            else:
                print("Please choose a number from the menu.")


def main():
    try:
        ConsoleApp().run()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed.")


if __name__ == "__main__":
    main()