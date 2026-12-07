# app.py - the website. Run with: streamlit run app.py

import numpy as np
import pandas as pd
import streamlit as st

import records


def make_table(students):
    rows = []
    for roll in sorted(students):
        s = students[roll]
        row = {"Roll No": s.roll, "Name": s.name,
               "Attendance %": s.attendance_percent()}
        row.update(s.get_marks())
        row["Average"] = s.average()
        row["Grade"] = s.grade()
        row["Result"] = s.result()
        rows.append(row)
    return pd.DataFrame(rows)


def view_records(students):
    st.subheader("Student Records")
    table = make_table(students)
    search = st.text_input("Search by name")
    if search:
        table = table[table["Name"].str.contains(search, case=False, regex=False)]
    st.dataframe(table, hide_index=True)
    st.download_button("Download as CSV", table.to_csv(index=False), "report.csv")


def add_student(students):
    st.subheader("Add / Update Student")
    st.write("Using an existing roll number will update that student.")
    with st.form("add_form"):
        roll = st.number_input("Roll Number", min_value=1, step=1)
        name = st.text_input("Name")
        total = st.number_input("Total classes held", min_value=1, step=1, value=50)
        attended = st.number_input("Classes attended", min_value=0, step=1)
        marks = {}
        for subject in records.SUBJECTS:
            marks[subject] = st.number_input(subject + " marks (out of 100)",
                                             min_value=0, max_value=100, step=1)
        submitted = st.form_submit_button("Save")

    if submitted:
        name = name.strip()
        if not records.valid_name(name):
            st.error("Name should contain only letters and spaces.")
        elif attended > total:
            st.error("Classes attended cannot be more than total classes.")
        else:
            for subject in marks:
                marks[subject] = int(marks[subject])
            student = records.Student(int(roll), name, int(attended),
                                      int(total), marks)
            students[student.roll] = student
            records.save_students(students)
            st.success("Saved. " + student.get_details())


def delete_student(students):
    st.subheader("Delete Student")
    roll = st.selectbox("Select roll number", sorted(students), index=None)
    if roll is not None:
        st.write(students[roll].get_details())
        if st.button("Delete"):
            del students[roll]
            records.save_students(students)
            st.rerun()                      # refresh the page


def analysis(students):
    st.subheader("Performance Analysis")
    table = make_table(students)
    averages = np.array(table["Average"])

    col1, col2, col3 = st.columns(3)
    col1.metric("Class Average", round(float(np.mean(averages)), 2))
    col2.metric("Highest Average", float(np.max(averages)))
    col3.metric("Lowest Average", float(np.min(averages)))

    topper = table.loc[table["Average"].idxmax()]
    st.success("Class Topper: " + topper["Name"])

    st.write("**Subject-wise average marks**")
    st.bar_chart(table[list(records.SUBJECTS)].mean())

    st.write("**Average marks of each student**")
    st.bar_chart(table, x="Name", y="Average")

    st.write("**Attendance below 75%**")
    low = table[table["Attendance %"] < 75]
    if low.empty:
        st.write("No student has low attendance.")
    else:
        st.dataframe(low[["Roll No", "Name", "Attendance %"]], hide_index=True)

    grades = set(table["Grade"])            # set: each grade only once
    st.write("Grades obtained in class:", ", ".join(sorted(grades)))


# ---------- main program ----------
st.write("**Name:** Vidhesh Agrawal")
st.write("**Class:** O3")
st.write("**Roll No.:** 62")
st.title("Digital Attendance and Performance System")

menu = st.sidebar.radio("Menu", ["View Records", "Add / Update Student",
                                 "Delete Student", "Performance Analysis"])

try:
    students = records.load_students()
    if menu == "Add / Update Student":
        add_student(students)
    elif not students:
        st.info("No records yet. Add a student first.")
    elif menu == "View Records":
        view_records(students)
    elif menu == "Delete Student":
        delete_student(students)
    else:
        analysis(students)
except (ValueError, KeyError, ZeroDivisionError, OSError) as error:
    st.error("Something is wrong with the data file: " + str(error))
