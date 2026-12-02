# sample_data.py - creates timetable.json with sample classes for testing and the demo.

from models import Teacher, Course, ClassSession, time_to_minutes
from timetable import Timetable
from storage import save


def make(teacher, course, section, room, day, start, end):
    return ClassSession(teacher, course, section, room, day,
                        time_to_minutes(start), time_to_minutes(end))


if __name__ == "__main__":
    ayesha = Teacher("T01", "Ayesha")
    bilal = Teacher("T02", "Bilal")
    sana = Teacher("T03", "Sana")

    accounts = Course("ACC-101", "Financial Accounting")
    finance = Course("FIN-201", "Corporate Finance")
    python_course = Course("CS-110", "Introduction to Python")

    tt = Timetable()
    classes = [
        make(ayesha, accounts,      "BSFT-3A", "R101", "Monday",    "09:00", "10:00"),
        make(ayesha, accounts,      "BSFT-3B", "R101", "Monday",    "10:00", "11:00"),
        make(bilal,  finance,       "BSFT-3A", "R102", "Monday",    "11:00", "12:30"),
        make(sana,   python_course, "BSFT-3B", "LAB-1", "Tuesday",  "09:00", "11:00"),
        make(bilal,  finance,       "BSFT-3B", "R102", "Wednesday", "14:00", "15:30"),
        make(sana,   python_course, "BSFT-3A", "LAB-1", "Thursday", "09:00", "11:00"),
    ]

    for c in classes:
        problems = tt.add_session(c)
        if problems:
            print("Not added:", c)
            for p in problems:
                print("   ", p)

    if save(tt.get_all_sessions()):
        print(f"Saved {len(tt.get_all_sessions())} sample classes to timetable.json")
