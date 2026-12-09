import csv
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.lab08.models import (
    STUDENT_FIELDS,
    student_from_dict,
    update_student as update_record,
    validate_student,
)

from src.lab08.serialize import students_from_csv

HEADER = STUDENT_FIELDS


def ensure_storage(path: str | Path) -> None:
    """Создать CSV с заголовком, если файла нет"""
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=HEADER)
            writer.writeheader()


def load_students(path: str | Path) -> list[dict]:
    """Прочитать и проверить всех студентов"""
    ensure_storage(path)
    return students_from_csv(path)


def save_students(path: str | Path, students: list[dict]) -> None:
    """Заменить CSV только после полной записи нового файла"""
    for student in students:
        validate_student(student)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with NamedTemporaryFile(
            mode='w', encoding='utf-8', newline='',
            dir=path.parent, suffix='.tmp', delete=False,
        ) as file:
            temp_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=HEADER)
            writer.writeheader()
            writer.writerows(students)
        temp_path.replace(path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def add_student(path: str | Path, student: dict) -> None:
    """Добавить студента без дубликатов по ФИО"""
    validate_student(student)
    student = student_from_dict(student)
    students = load_students(path)
    for existing in students:
        if existing['fio'] == student['fio']:
            raise ValueError('Студент с таким ФИО уже существует')
    students.append(student)
    save_students(path, students)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Вернуть студентов с необязательной сортировкой"""
    if sort_by not in (None, 'fio', 'gpa'):
        raise ValueError('sort_by: допустимы fio, gpa или же None')
    students = load_students(path)
    if sort_by is not None:
        students = sorted(students, key=lambda student: student[sort_by])
    return students


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Найти по подстроке ФИО без учёта регистра"""
    students = load_students(path)
    query = substr.casefold()
    return [student for student in students if query in student['fio'].casefold()]


def remove_student(path: str | Path, fio: str) -> int:
    """Удалить все записи с указанным ФИО"""
    students = load_students(path)
    remaining = [student for student in students if student['fio'] != fio]
    removed = len(students) - len(remaining)
    if removed:
        save_students(path, remaining)
    return removed


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновить первую запись с указанным ФИО"""
    for field in fields:
        if field not in HEADER:
            raise KeyError(field)
    students = load_students(path)
    for index, student in enumerate(students):
        if student['fio'] == fio:
            students[index] = update_record(student, **fields)
            save_students(path, students)
            return True
    return False


def stats(path: str | Path) -> dict:
    """Собрать статистику студентов"""
    students = load_students(path)
    gpas = [student['gpa'] for student in students]
    groups = {}
    for student in students:
        name = student['group']
        groups[name] = groups.get(name, 0) + 1
    top = sorted(students, key=lambda student: (-student['gpa'], student['fio']))[:5]
    return {
        'count': len(students),
        'min_gpa': min(gpas) if gpas else None,
        'max_gpa': max(gpas) if gpas else None,
        'avg_gpa': sum(gpas) / len(gpas) if gpas else None,
        'groups': groups,
        'top_5_students': [
            {'fio': student['fio'], 'gpa': student['gpa']} for student in top
        ],
    }
