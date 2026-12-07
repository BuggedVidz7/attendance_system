# records.py - our own module: classes and file handling

import csv
import re

FILE_NAME = "students.csv"
SUBJECTS = ("Python", "Maths", "Physics")   # tuple: subjects do not change
COLUMNS = ["Roll No", "Name", "Attended", "Total"] + list(SUBJECTS)


class Person:
    def __init__(self, name):
        self.name = name

    def get_details(self):
        return "Name: " + self.name


class Student(Person):                      # inheritance
    def __init__(self, roll, name, attended, total, marks):
        super().__init__(name)
        self.roll = roll
        self.attended = attended
        self.total = total
        self.__marks = marks                # private variable (encapsulation)

    def get_marks(self):
        return self.__marks

    def attendance_percent(self):
        return round(self.attended / self.total * 100, 2)

    def average(self):
        return round(sum(self.__marks.values()) / len(self.__marks), 2)

    def grade(self):
        avg = self.average()
        if avg >= 85:
            return "A"
        elif avg >= 70:
            return "B"
        elif avg >= 55:
            return "C"
        elif avg >= 40:
            return "D"
        else:
            return "F"

    def result(self):
        for mark in self.__marks.values():
            if mark < 40:
                return "Fail"
        return "Pass"

    def get_details(self):                  # method overriding
        return "Roll No: " + str(self.roll) + ", Name: " + self.name


def valid_name(name):
    # only letters and spaces, starting with a letter
    return re.fullmatch(r"[A-Za-z][A-Za-z ]*", name) is not None


def load_students():
    students = {}                           # dictionary: roll no -> Student
    try:
        with open(FILE_NAME, "r", newline="") as file:
            for row in csv.DictReader(file):
                roll = int(row["Roll No"])  # type conversion
                marks = {}
                for subject in SUBJECTS:
                    marks[subject] = int(row[subject])
                students[roll] = Student(roll, row["Name"], int(row["Attended"]),
                                         int(row["Total"]), marks)
    except FileNotFoundError:
        pass                                # no file yet, so no students
    return students


def save_students(students):
    with open(FILE_NAME, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        for roll in sorted(students):
            s = students[roll]
            row = [s.roll, s.name, s.attended, s.total]
            for subject in SUBJECTS:
                row.append(s.get_marks()[subject])
            writer.writerow(row)
