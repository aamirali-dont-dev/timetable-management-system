# Automated Timetable Management System

Semester project for Introduction to Object Oriented Programming, BS (Financial Technology), Department of Commerce & Finance, Government College University, Lahore.

A Python application for creating and managing a weekly class timetable. Before any class is saved, the system automatically checks it against existing classes and rejects it if the same teacher, room or student section is already booked at an overlapping time.

## Group members

| Member | Name | Roll number | Part |
| 1 (lead) | [Aamir] | [6911] | Data model and validation (`models.py`), graphical interface (`gui.py`), integration |
| 2 | [Kiran] | [6939] | Conflict detection (`conflicts.py`) |
| 3 | [Hamza] | [6905] | Timetable management (`timetable.py`) |
| 4 | [Nabila] | [6943] | Display, filtering and storage (`display.py`, `storage.py`) |

## How to run

Requires Python 3. The interface uses tkinter, which is included with the standard Python installer on Windows. No other packages are needed.

```bash
python sample_data.py    # optional: load the six sample classes (replaces timetable.json)
python gui.py            # start the program
```

Classes are saved to `timetable.json` after every change and loaded again when the program starts.

## Features

- **Add a class** with its course code and name, teacher ID and name, section, room, day, start time and end time.
- **Validation** of every field: required fields cannot be empty, the day must be Monday to Friday, times must be valid 24-hour times, and the end time must be later than the start time. Teacher, section, room and course identifiers are normalised (for example `r101` becomes `R101`) so they compare reliably, and a teacher ID or course code cannot be reused with a different name.
- **Automatic conflict checking** before every add and update. A class is rejected if, on the same day and at an overlapping time, the same teacher, room or section is already scheduled. The message names the type of clash and shows the existing class. Back-to-back classes (09:00–10:00 and 10:00–11:00) are allowed.
- **Update a class** by selecting it in the table. The update is checked against every other class, excluding the original entry; if it clashes, the original stays unchanged.
- **Remove a class**, after confirmation.
- **View the complete timetable**, sorted by weekday and start time, or **filter** it by teacher, section or day.
- **Save and load**: data is stored in `timetable.json` and reloaded at startup. Damaged records are skipped rather than stopping the program.

## How conflicts are detected

Two classes overlap when they are on the same day and each one starts before the other ends:

```
same day  AND  start_a < end_b  AND  start_b < end_a
```

Using `<` rather than `<=` is what allows back-to-back classes. Times are stored as minutes since midnight (09:30 is 570), so the check is a plain number comparison. When two classes overlap, the teacher, room and section are compared by their codes, and every clash found is reported.

## Classes and their responsibilities

| Class | File | Responsibility |
|---|---|---|
| `Entity` | `models.py` | Base class for anything with a code and a name. Validates and stores both as private attributes. |
| `Teacher` | `models.py` | Inherits from `Entity`; a teacher identified by an ID such as `T01`. Overrides `__str__`. |
| `Course` | `models.py` | Inherits from `Entity`; a course identified by a code such as `ACC-101`. Overrides `__str__`. |
| `ClassSession` | `models.py` | One scheduled class. Holds a `Teacher` and a `Course` (composition), validates every value in its constructor, and cannot be changed after creation. Converts to and from a dictionary for saving. |
| `Timetable` | `timetable.py` | Owns the list of classes. The only place classes are added, updated or removed, always after checking for conflicts. Assigns a unique ID to each class. |
| `TimetableApp` | `gui.py` | The main window: table, filter bar and class form. Passes user input to `Timetable` and shows the results. |

Supporting modules:

| Module | Contents |
|---|---|
| `models.py` | Helper functions shared by every module: time conversion, day and code normalisation, name checking |
| `conflicts.py` | `check_conflicts()`, which returns a list of conflict messages (empty when there are none) |
| `storage.py` | `save()` and `load()` for the JSON file |
| `display.py` | Filters by teacher, section and day, and console display of the timetable |
| `sample_data.py` | Creates the sample timetable used for testing and the demonstration |

## OOP concepts used

- **Encapsulation:** all class data is held in private attributes and read through getter methods. Values are validated in the constructor, so an invalid object cannot exist.
- **Inheritance:** `Teacher` and `Course` inherit their shared code-and-name behaviour from `Entity`.
- **Method overriding:** `Teacher`, `Course` and `ClassSession` each override `__str__` to describe themselves.
- **Composition:** a `ClassSession` *has* a `Teacher` and a `Course`, rather than inheriting from them.
- **Immutability:** a `ClassSession` never changes after creation. An update builds a new session and replaces the old one only if it passes the conflict check, so a rejected update cannot leave the timetable half-changed.

## Project files

```
models.py         Entity, Teacher, Course, ClassSession and helper functions
conflicts.py      Conflict detection
timetable.py      Timetable class
storage.py        Save and load (JSON)
display.py        Filters and console display
gui.py            Graphical interface (start here)
sample_data.py    Sample timetable for testing and the demo
timetable.json    Saved timetable data
CONVENTIONS.md    Shared formats and the interface between the parts
```