"""Student Academic Management System - Unit 4
OOP mini project demonstrating abstraction, inheritance, encapsulation,
polymorphism, exception handling, and CSV file storage.

The file student_records_unit4.csv is created beside this program.
"""

import csv
import json
from abc import ABC, abstractmethod
from pathlib import Path

DATA_FILE = Path(__file__).with_name("student_records_unit4.csv")


class AcademicRecord(ABC):
    """Abstract base class for people with academic records."""

    @abstractmethod
    def display_report(self):
        """Display a formatted report for this record."""
        raise NotImplementedError


class Person(AcademicRecord):
    """Base class holding common personal information."""

    def __init__(self, roll_number, name, department):
        self._roll_number = roll_number
        self._name = name
        self._department = department

    @property
    def roll_number(self):
        return self._roll_number

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not value.strip():
            raise ValueError("Name cannot be blank.")
        self._name = value.strip()

    @property
    def department(self):
        return self._department

    @department.setter
    def department(self, value):
        if not value.strip():
            raise ValueError("Department cannot be blank.")
        self._department = value.strip()

    def display_report(self):
        # A basic implementation; Student overrides this method (polymorphism).
        print(f"{self._roll_number}: {self._name} ({self._department})")


class Student(Person):
    """Student has encapsulated marks and an Attendance object."""

    def __init__(self, roll_number, name, department, marks=None, attended=0, sessions=0):
        super().__init__(roll_number, name, department)
        self.__marks = {}
        self.attendance = Attendance(attended, sessions)
        for subject, mark in (marks or {}).items():
            self.add_mark(subject, mark)

    @property
    def marks(self):
        # Return a copy so outside code cannot directly change the private dictionary.
        return self.__marks.copy()

    def add_mark(self, subject, mark):
        subject = subject.strip()
        if not subject:
            raise ValueError("Subject name cannot be blank.")
        try:
            mark = float(mark)
        except (TypeError, ValueError) as error:
            raise ValueError("Mark must be a number from 0 to 100.") from error
        if not 0 <= mark <= 100:
            raise ValueError("Mark must be from 0 to 100.")
        self.__marks[subject] = mark

    def calculate_average(self):
        if not self.__marks:
            return 0.0
        return sum(self.__marks.values()) / len(self.__marks)

    def calculate_grade(self):
        average = self.calculate_average()
        if average >= 90:
            return "A+"
        if average >= 80:
            return "A"
        if average >= 70:
            return "B"
        if average >= 60:
            return "C"
        if average >= 50:
            return "D"
        return "F"

    def display_report(self):
        # Overrides Person.display_report: same method name, student-specific report.
        print(f"\nRoll number: {self.roll_number}")
        print(f"Name       : {self.name}")
        print(f"Department : {self.department}")
        print("Marks:")
        if self.__marks:
            for subject, mark in self.__marks.items():
                print(f"  {subject}: {mark:g}")
        else:
            print("  No marks entered")
        print(f"Average    : {self.calculate_average():.2f}")
        print(f"Grade      : {self.calculate_grade()}")
        print(f"Attendance : {self.attendance.percentage():.1f}% "
              f"({self.attendance.attended}/{self.attendance.sessions})")

    def to_csv_row(self):
        return {
            "roll_number": self.roll_number,
            "name": self.name,
            "department": self.department,
            "marks_json": json.dumps(self.__marks),
            "attended": self.attendance.attended,
            "sessions": self.attendance.sessions,
        }


class Attendance:
    """Track attended classes and total classes."""

    def __init__(self, attended=0, sessions=0):
        self.attended = int(attended)
        self.sessions = int(sessions)
        if self.sessions < 0 or self.attended < 0 or self.attended > self.sessions:
            raise ValueError("Attendance counts must satisfy 0 <= attended <= sessions.")

    def record(self, was_present):
        self.sessions += 1
        if was_present:
            self.attended += 1

    def percentage(self):
        if self.sessions == 0:
            return 0.0
        return self.attended / self.sessions * 100


class AcademicSystem:
    """Manage students and persist records in a CSV file."""

    FIELDNAMES = ["roll_number", "name", "department", "marks_json", "attended", "sessions"]

    def __init__(self, file_path=DATA_FILE):
        self.file_path = Path(file_path)
        self.students = {}
        self.load_records()

    def load_records(self):
        if not self.file_path.exists():
            return
        try:
            with self.file_path.open("r", newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    marks = json.loads(row["marks_json"] or "{}")
                    student = Student(row["roll_number"], row["name"], row["department"],
                                      marks, row["attended"], row["sessions"])
                    self.students[student.roll_number] = student
        except (OSError, csv.Error, json.JSONDecodeError, KeyError, ValueError) as error:
            print(f"Could not read the CSV records: {error}")
            print("Starting with an empty student list. Check the CSV file if records are missing.")
            self.students = {}

    def save_records(self):
        temporary_file = self.file_path.with_suffix(".tmp")
        try:
            with temporary_file.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=self.FIELDNAMES)
                writer.writeheader()
                for student in self.students.values():
                    writer.writerow(student.to_csv_row())
            temporary_file.replace(self.file_path)
            return True
        except OSError as error:
            print(f"Could not save the CSV file: {error}")
            try:
                temporary_file.unlink(missing_ok=True)
            except OSError:
                pass
            return False

    def add_student(self, student):
        if student.roll_number in self.students:
            raise ValueError("That roll number already exists.")
        self.students[student.roll_number] = student
        self.save_records()

    def find_student(self, roll_number):
        student = self.students.get(roll_number)
        if student is None:
            raise LookupError("No student was found with that roll number.")
        return student

    def delete_student(self, roll_number):
        self.find_student(roll_number)
        del self.students[roll_number]
        self.save_records()

    def display_all(self):
        if not self.students:
            print("No student records are available.")
            return
        # Polymorphism: call the same report method on each Student object.
        for student in self.students.values():
            student.display_report()
            print("-" * 35)


def read_nonempty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a value; it cannot be blank.")


def read_number(prompt, minimum, maximum):
    while True:
        try:
            value = float(input(prompt))
            if minimum <= value <= maximum:
                return value
            print(f"Enter a number from {minimum} to {maximum}.")
        except ValueError:
            print("Please enter a valid number.")


def add_student_menu(system):
    roll = read_nonempty("Roll number: ")
    name = read_nonempty("Name: ")
    department = read_nonempty("Department: ")
    student = Student(roll, name, department)
    count = int(read_number("Number of subjects (0-10): ", 0, 10))
    for index in range(count):
        subject = read_nonempty(f"Subject {index + 1}: ")
        mark = read_number(f"Mark for {subject} (0-100): ", 0, 100)
        student.add_mark(subject, mark)
    system.add_student(student)
    print("Student record added and saved.")


def update_student_menu(system):
    student = system.find_student(input("Roll number to update: ").strip())
    print("Press Enter to keep the current name or department.")
    name = input(f"Name [{student.name}]: ").strip()
    department = input(f"Department [{student.department}]: ").strip()
    if name:
        student.name = name
    if department:
        student.department = department
    if input("Add or replace one subject mark? (y/n): ").strip().lower() == "y":
        subject = read_nonempty("Subject: ")
        mark = read_number("Mark (0-100): ", 0, 100)
        student.add_mark(subject, mark)
    system.save_records()
    print("Record updated and saved.")


def attendance_menu(system):
    student = system.find_student(input("Roll number: ").strip())
    answer = input("Was the student present? (y/n): ").strip().lower()
    if answer not in ("y", "n"):
        raise ValueError("Enter y for present or n for absent.")
    student.attendance.record(answer == "y")
    system.save_records()
    print(f"Attendance recorded. Current attendance: {student.attendance.percentage():.1f}%")


def main():
    system = AcademicSystem()
    print(f"Loaded {len(system.students)} student record(s).")
    while True:
        print("\n===== Student Academic Management System =====")
        print("1. Add student")
        print("2. Search student")
        print("3. Update student or marks")
        print("4. Delete student")
        print("5. Display all student reports")
        print("6. Record attendance")
        print("7. Exit")
        choice = input("Choose an option (1-7): ").strip()
        try:
            if choice == "1":
                add_student_menu(system)
            elif choice == "2":
                system.find_student(input("Roll number to search: ").strip()).display_report()
            elif choice == "3":
                update_student_menu(system)
            elif choice == "4":
                system.delete_student(input("Roll number to delete: ").strip())
                print("Student record deleted and saved.")
            elif choice == "5":
                system.display_all()
            elif choice == "6":
                attendance_menu(system)
            elif choice == "7":
                print("Goodbye!")
                break
            else:
                print("Choose a menu option from 1 to 7.")
        except (ValueError, LookupError) as error:
            print(f"Could not complete that action: {error}")
        except (OSError, csv.Error) as error:
            print(f"A file operation failed: {error}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram closed.")
