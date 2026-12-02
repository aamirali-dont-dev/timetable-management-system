from models import Days, normalize_code, normalize_day


def display_timetable(sessions, title="== UNIVERSITY TIMETABLE =="):

    print(title)

    if not sessions:
        print("No classes available.")
        return

    sorted_sessions = sorted(
        sessions,
        key=lambda s: (Days.index(s.get_day()), s.get_start()) )

    for s in sorted_sessions:
        print("Session ID:", s.get_session_id())
        print(s)
        print("------------------------------")


# FILTERS: return the matching sessions as a list (used by the GUI and the views below)
# Each one normalizes the input first, so "t01" matches T01 and "mon" matches Monday.
# Invalid input (e.g. "Saturday") raises ValueError for the caller to handle.

def filter_by_teacher(sessions, teacher_id):
    teacher_id = normalize_code(teacher_id)
    matches = []
    for m in sessions:
        if m.get_teacher().get_code() == teacher_id:
            matches.append(m)
    return matches


def filter_by_section(sessions, section_id):
    section_id = normalize_code(section_id)
    matches = []
    for m in sessions:
        if m.get_section_id() == section_id:
            matches.append(m)
    return matches


def filter_by_day(sessions, day):
    day = normalize_day(day)
    matches = []
    for m in sessions:
        if m.get_day() == day:
            matches.append(m)
    return matches


# FILTERED VIEWS: print the result of a filter (used by the console)

def display_by_teacher(sessions, teacher_id):
    teacher_id = normalize_code(teacher_id)
    matches = filter_by_teacher(sessions, teacher_id)
    if not matches:
        print(f"No classes registered for {teacher_id}")
        return
    display_timetable(matches, f"Classes for {teacher_id}")


def display_by_section(sessions, section_id):
    section_id = normalize_code(section_id)
    matches = filter_by_section(sessions, section_id)
    if not matches:
        print(f"No classes registered for {section_id}")
        return
    display_timetable(matches, f"Classes for {section_id}")


def display_by_day(sessions, day):
    day = normalize_day(day)
    matches = filter_by_day(sessions, day)
    if not matches:
        print(f"No classes registered for {day}")
        return
    display_timetable(matches, f"Classes on {day}")


# Small test
if __name__ == "__main__":
    from models import Teacher, Course, ClassSession

    teacher1 = Teacher("T01", "Faiza")
    teacher2 = Teacher("T02", "Ali")

    course1 = Course("FIN-201", "Financial Accounting")
    course2 = Course("FIN-202", "Corporate Finance")

    # sessions in an unsorted order
    s1 = ClassSession(teacher1, course1, "BSFT-3A", "R101", "Tuesday", 600, 660, 2)
    s2 = ClassSession(teacher2, course2, "BSFT-3A", "R102", "Monday", 660, 720, 1)
    s3 = ClassSession(teacher1, course2, "BSFT-3A", "R103", "Monday", 540, 600, 3)
    sessions = [s1, s2, s3]

    display_timetable(sessions)

    # Filters return lists (what the GUI uses)
    print("filter_by_teacher t01 ->", [s.get_session_id() for s in filter_by_teacher(sessions, "t01")])  # [2, 3]
    print("filter_by_day mon     ->", [s.get_session_id() for s in filter_by_day(sessions, "mon")])      # [1, 3]
    print("filter_by_section x   ->", filter_by_section(sessions, "BSFT-9Z"))                           # []

    # Views print (what the console uses)
    display_by_teacher(sessions, "t01")      # s3 then s1 (Monday before Tuesday)
    display_by_section(sessions, "bsft-3a")  # all three, sorted
    display_by_day(sessions, "mon")          # s3 then s2
    display_by_teacher(sessions, "T05")      # "No classes registered..." message

    try:
        display_by_day(sessions, "Saturday")
    except ValueError as e:
        print("Rejected:", e)