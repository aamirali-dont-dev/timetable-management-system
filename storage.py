# storage.py

import json
from models import ClassSession, Teacher, Course


def save(sessions, filename="timetable.json"):

    data = []

    for s in sessions:
        data.append(s.to_dict())

    try:
        with open(filename, "w") as file:
            json.dump(data, file, indent=4)

        return True
    
    except Exception as e:
        print("Error saving timetable:", e)
        return False


def load(filename="timetable.json"):

    sessions = []

    try:
        with open(filename, "r") as file:
            data = json.load(file)

    except FileNotFoundError:
        print("File not found!")
        return []

    except Exception as e:
        print("Error loading file:", e)
        return []

    for item in data:

        try:
            s = ClassSession.from_dict(item)
            sessions.append(s)

        except Exception as e:
            print("Damaged record skipped:", e)

    return sessions



# Small test
if __name__ == "__main__":

    teacher = Teacher("T01", "Faiza")
    course = Course("FIN-201", "Financial Accounting")

    s1 = ClassSession(
        teacher, course, "BSFT-3A", "R101",
        "Monday", 540, 600, 1
    )

    s2 = ClassSession(
        teacher, course, "BSFT-3A", "R102",
        "Tuesday", 600, 660, 2
    )

    save([s1, s2], "test_timetable.json")

    loaded = load("test_timetable.json")

    print("Save to a normal file:", save([s1, s2], "test_timetable.json"))       # True
    print("Save to a missing folder:", save([s1, s2], "no_such_folder/test.json"))  # error message, then False

    for s in loaded:
        print(s)