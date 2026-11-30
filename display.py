#member#4
# display.py

from models import Days, Teacher, Course, ClassSession, normalize_code, normalize_day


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

# FILTERED VIEWS
def display_by_teacher(sessions, teacher_id):
    
    filtered_view_t = []

    teacher_id = normalize_code(teacher_id)

    for m in sessions:
        if m.get_teacher().get_code() == teacher_id:
            filtered_view_t.append(m)

    if not filtered_view_t:   
        print(f"No classes registered for {teacher_id}")
        return
    
    display_timetable(filtered_view_t, f"Classes for {teacher_id}")

def display_by_section(sessions, section_id):

    filtered_view_s = []
    section_id = normalize_code(section_id)


    for m in sessions:
        if m.get_section_id() == section_id:
            filtered_view_s.append(m)
    if not filtered_view_s:    
        print(f"No classes registered for {section_id}")
        return
    
    display_timetable(filtered_view_s, f"Classes for {section_id}")

def display_by_day(sessions, days):

    filtered_view_d = []

    days = normalize_day(days)

    for m in sessions:
        if m.get_day() == days:
            filtered_view_d.append(m)
    if not filtered_view_d:    
        print(f"No classes registered for {days}")
        return
    
    display_timetable(filtered_view_d, f"Classes for {days}")


# Small test
if __name__ == "__main__":

    teacher1 = Teacher("T01", "Faiza")
    teacher2 = Teacher("T02", "Ali")

    course1 = Course("FIN-201", "Financial Accounting")
    course2 = Course("FIN-202", "Corporate Finance")

    # sessions in an unsorted order
    s1 = ClassSession(
        teacher1, course1, "BSFT-3A", "R101",
        "Tuesday", 600, 660, 2 )

    s2 = ClassSession(
        teacher2, course2, "BSFT-3A", "R102",
        "Monday", 660, 720, 1 )

    s3 = ClassSession(
        teacher1, course2, "BSFT-3A", "R103",
        "Monday", 540, 600, 3 )

    display_timetable([s1, s2, s3])

    display_by_teacher([s1, s2, s3], "t01")      # s3 then s1 (Monday before Tuesday)
    display_by_section([s1, s2, s3], "bsft-3a")  # all three, sorted
    display_by_day([s1, s2, s3], "mon")          # s3 then s2
    display_by_teacher([s1, s2, s3], "T05")      # "No classes found..." message

    try:
        display_by_day([s1, s2, s3], "Saturday")
    except ValueError as e:
        print("Rejected:", e)