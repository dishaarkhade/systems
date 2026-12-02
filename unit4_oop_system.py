"""UNIT 4: Student Academic Management System using OOP
Concepts: abstraction, encapsulation, inheritance, polymorphism, CSV/TXT persistence.
Run: python unit4_oop_system.py
"""
import os
import csv
from abc import ABC, abstractmethod


class InvalidMarksError(Exception):
    pass


class StudentNotFoundError(Exception):
    pass


class DuplicateStudentError(Exception):
    pass


class Person(ABC):
    def __init__(self, name, department):
        if not name.strip():
            raise ValueError("Student name cannot be empty.")
        self._name = name
        self._department = department

    @abstractmethod
    def get_role(self):
        pass


class Subject:
    def __init__(self, title, score=0):
        self.__title = title
        self.__score = 0
        self.set_score(score)

    def get_title(self):
        return self.__title

    def get_score(self):
        return self.__score

    def set_score(self, score):
        try:
            score = float(score)
        except (TypeError, ValueError):
            raise InvalidMarksError("Marks must be numeric.")
        if not 0 <= score <= 100:
            raise InvalidMarksError("Marks must be between 0 and 100.")
        self.__score = score

    def is_passed(self):
        return self.__score >= 40


class Attendance:
    def __init__(self, attended=0, total=1):
        self.__attended = 0
        self.__total = 1
        self.update(attended, total)

    def update(self, attended, total):
        attended, total = int(attended), int(total)
        if total <= 0 or not 0 <= attended <= total:
            raise ValueError("Attendance must satisfy 0 <= attended <= total.")
        self.__attended = attended
        self.__total = total

    def get_percentage(self):
        return round(self.__attended / self.__total * 100, 2)

    def get_counts(self):
        return self.__attended, self.__total

    def is_eligible(self):
        return self.get_percentage() >= 75


class Student(Person):
    SUBJECTS = ["Python", "DSA", "Math"]

    def __init__(self, roll, name, department):
        super().__init__(name, department)
        self.__roll = int(roll)
        if self.__roll <= 0:
            raise ValueError("Roll number must be positive.")
        self.__subjects = {name: Subject(name) for name in self.SUBJECTS}
        self.__attendance = Attendance()

    def get_role(self):
        return "Student"

    def get_roll_no(self):
        return self.__roll

    def get_name(self):
        return self._name

    def get_department(self):
        return self._department

    def set_name(self, name):
        if not name.strip():
            raise ValueError("Name cannot be empty.")
        self._name = name.strip()

    def set_marks(self, subject, score):
        if subject not in self.__subjects:
            raise ValueError("Unknown subject.")
        self.__subjects[subject].set_score(score)

    def get_marks(self):
        return {name: obj.get_score() for name, obj in self.__subjects.items()}

    def update_attendance(self, attended, total):
        self.__attendance.update(attended, total)

    def attendance_counts(self):
        return self.__attendance.get_counts()

    def attendance_percentage(self):
        return self.__attendance.get_percentage()

    def calculate_average(self):
        values = [subject.get_score() for subject in self.__subjects.values()]
        return round(sum(values) / len(values), 2)

    def grade(self):
        average = self.calculate_average()
        if average >= 90:
            return "A+"
        elif average >= 80:
            return "A"
        elif average >= 70:
            return "B"
        elif average >= 60:
            return "C"
        elif average >= 50:
            return "D"
        return "F"

    def display_report(self):
        lines = [
            f"Roll: {self.__roll}",
            f"Name: {self._name}",
            f"Department: {self._department}"
        ]
        lines.extend(f"{name}: {score:.2f}/100"
                     for name, score in self.get_marks().items())
        eligibility = "ELIGIBLE" if self.__attendance.is_eligible() else "SHORTAGE"
        lines.extend([
            f"Average: {self.calculate_average():.2f}%",
            f"Grade: {self.grade()}",
            f"Attendance: {self.attendance_percentage():.2f}% ({eligibility})"
        ])
        return "\n".join(lines)


class AcademicSystem:
    def __init__(self):
        os.makedirs("oop_data", exist_ok=True)
        self.csv_file = os.path.join("oop_data", "students_records.csv")
        self.txt_file = os.path.join("oop_data", "academic_reports.txt")
        self.students = {}
        self.load_records()

    def add_student(self, student):
        roll = student.get_roll_no()
        if roll in self.students:
            raise DuplicateStudentError("Roll number already exists.")
        self.students[roll] = student
        self.save_records()

    def search_student(self, roll):
        try:
            roll = int(roll)
        except ValueError:
            raise StudentNotFoundError("Invalid roll number.")
        if roll not in self.students:
            raise StudentNotFoundError("Student not found.")
        return self.students[roll]

    def update_student(self, roll):
        student = self.search_student(roll)
        print("1.Name  2.Marks  3.Attendance")
        choice = input("Choose field: ").strip()
        if choice == "1":
            student.set_name(input("New name: "))
        elif choice == "2":
            for subject in Student.SUBJECTS:
                student.set_marks(subject, input(f"{subject} marks: "))
        elif choice == "3":
            total = int(input("Total classes: "))
            attended = int(input("Classes attended: "))
            student.update_attendance(attended, total)
        else:
            print("Invalid option.")
            return
        self.save_records()
        print("Record updated.")

    def delete_student(self, roll):
        student = self.search_student(roll)
        confirm = input(f"Delete {student.get_name()}? (Y/N): ").strip().upper()
        if confirm == "Y":
            del self.students[student.get_roll_no()]
            self.save_records()
            print("Student deleted.")

    def save_records(self):
        try:
            with open(self.csv_file, "w", newline="", encoding="utf-8") as file:
                fields = ["Roll_No", "Name", "Department", "Python", "DSA",
                          "Math", "Attended", "Total_Classes"]
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                for student in self.students.values():
                    marks = student.get_marks()
                    attended, total = student.attendance_counts()
                    writer.writerow({
                        "Roll_No": student.get_roll_no(),
                        "Name": student.get_name(),
                        "Department": student.get_department(),
                        "Python": marks["Python"], "DSA": marks["DSA"],
                        "Math": marks["Math"], "Attended": attended,
                        "Total_Classes": total
                    })

            ranked = self.merit_list()
            with open(self.txt_file, "w", encoding="utf-8") as file:
                file.write("STUDENT ACADEMIC REPORTS\n")
                file.write("=" * 45 + "\n\n")
                for student in ranked:
                    file.write(student.display_report())
                    file.write("\n" + "-" * 45 + "\n")
        except (OSError, PermissionError) as error:
            print("[FILE ERROR]", error)

    def load_records(self):
        if not os.path.exists(self.csv_file):
            return
        try:
            with open(self.csv_file, "r", newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    student = Student(
                        int(row["Roll_No"]), row["Name"], row["Department"]
                    )
                    for subject in Student.SUBJECTS:
                        student.set_marks(subject, float(row[subject]))
                    student.update_attendance(
                        int(row["Attended"]), int(row["Total_Classes"])
                    )
                    self.students[student.get_roll_no()] = student
        except (OSError, ValueError, KeyError, InvalidMarksError) as error:
            print("[LOAD ERROR]", error)

    def merit_list(self):
        return sorted(
            self.students.values(),
            key=lambda student: student.calculate_average(),
            reverse=True
        )


def main():
    system = AcademicSystem()
    while True:
        print("\nSTUDENT ACADEMIC MANAGEMENT SYSTEM")
        print("1.Add  2.Search  3.Update  4.Delete  5.Merit List  6.Exit")
        choice = input("Enter choice: ").strip()
        try:
            if choice == "1":
                roll = int(input("Roll number: "))
                name = input("Name: ")
                department = input("Department: ")
                student = Student(roll, name, department)
                for subject in Student.SUBJECTS:
                    student.set_marks(subject, input(f"{subject} marks: "))
                total = int(input("Total classes: "))
                attended = int(input("Classes attended: "))
                student.update_attendance(attended, total)
                system.add_student(student)
                print("Student added.")
            elif choice == "2":
                student = system.search_student(input("Enter roll number: "))
                print(student.display_report())
            elif choice == "3":
                system.update_student(input("Roll number to update: "))
            elif choice == "4":
                system.delete_student(input("Roll number to delete: "))
            elif choice == "5":
                for rank, student in enumerate(system.merit_list(), 1):
                    print(f"\nRANK {rank}\n{student.display_report()}")
            elif choice == "6":
                system.save_records()
                print("Records saved. Goodbye!")
                break
            else:
                print("Choose a number from 1 to 6.")
        except (ValueError, InvalidMarksError, DuplicateStudentError,
                StudentNotFoundError) as error:
            print("[ERROR]", error)
        except (KeyboardInterrupt, EOFError):
            system.save_records()
            print("\nRecords saved. Exiting.")
            break


if __name__ == "__main__":
    main()
