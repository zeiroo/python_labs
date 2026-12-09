from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def make_student(fio, birthdate, group, gpa):
    if not isinstance(fio, str):
        raise ValueError("FIO must be a string")

    if not isinstance(group, str):
        raise ValueError("Group must be a string")

    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("GPA must be a number")

    student = {
        "fio": fio.strip(),
        "birthdate": birthdate,
        "group": group.strip(),
        "gpa": gpa,
    }

    validate_student(student)
    student["gpa"] = float(student["gpa"])
    return student


def validate_student(rec):
    if not isinstance(rec, dict):
        raise ValueError("Student must be a dictionary")

    if set(rec.keys()) != set(STUDENT_FIELDS):
        raise ValueError("Invalid student fields")

    if not isinstance(rec["fio"], str) or not rec["fio"].strip():
        raise ValueError("Invalid FIO")

    if not isinstance(rec["group"], str) or not rec["group"].strip():
        raise ValueError("Invalid group")

    if not isinstance(rec["birthdate"], str):
        raise ValueError("Birthdate must be a string")

    try:
        birthdate = date.fromisoformat(rec["birthdate"])
    except ValueError:
        raise ValueError("Invalid birthdate format")

    if birthdate.isoformat() != rec["birthdate"]:
        raise ValueError("Invalid birthdate format (expected YYYY-MM-DD)")

    if birthdate > date.today():
        raise ValueError("Birthdate cannot be in the future")

    gpa = rec["gpa"]

    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("GPA must be a number")

    if not 0 <= gpa <= 5:
        raise ValueError("GPA must be between 0 and 5")


def student_age(rec, today=None):
    birthdate = date.fromisoformat(rec["birthdate"])
    today = today or date.today()

    age = today.year - birthdate.year

    if (today.month, today.day) < (birthdate.month, birthdate.day):
        age -= 1

    return age


def format_student(rec):
    validate_student(rec)

    fio = rec["fio"].split()
    initials = "".join(part[0].upper() + "." for part in fio[1:])
    parts = f"{fio[0]} {initials}".rstrip()
    age = student_age(rec)

    return f"{parts} ({rec['group']}), {age} лет, GPA {rec['gpa']:.2f}"


def student_to_dict(rec):
    validate_student(rec)
    return rec.copy()


def student_from_dict(d):
    if not isinstance(d, dict):
        raise ValueError("Input must be a dictionary")

    raw_gpa = d.get("gpa")
    if isinstance(raw_gpa, bool) or not isinstance(raw_gpa, (str, int, float)):
        raise ValueError("Invalid GPA")

    try:
        student = {
            "fio": d["fio"],
            "birthdate": d["birthdate"],
            "group": d["group"],
            "gpa": float(raw_gpa),
        }
    except KeyError as error:
        raise ValueError(f"Missing student field: {error}") from error
    except (ValueError, OverflowError) as error:
        raise ValueError("Invalid GPA") from error

    validate_student(student)
    return student


def update_student(rec, **fields):
    validate_student(rec)

    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(key)

    updated = rec.copy()
    updated.update(fields)

    validate_student(updated)
    return updated
