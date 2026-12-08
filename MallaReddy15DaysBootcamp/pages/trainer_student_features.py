import streamlit as st
from supabase import create_client
import requests
import uuid

SUPABASE_URL = ""
SUPABASE_PUBLISHABLE_KEY = ""

sup_obj = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)

st.title("My Students")

loggedin_trainer_id = st.session_state["id"]

matched_trainer_row = sup_obj.table("trainer_profiles2").select("*").eq("user_id", loggedin_trainer_id).execute()

if len(matched_trainer_row.data) == 0:
    st.warning("Trainer profile not found.")
    st.stop()

trainer_profile_id = matched_trainer_row.data[0]["id"]
trainer_user_id = matched_trainer_row.data[0]["user_id"]

matched_user_row = sup_obj.table("users").select("name").eq("id", trainer_user_id).execute()
trainer_name = matched_user_row.data[0]["name"]

@st.dialog("Add Student")
def AddStudent():

    st.subheader("Student Details")

    student_name = st.text_input("Student Name",placeholder="Enter Student Name")

    student_course = st.selectbox(
        "Student Course",
        [
            "Select Course",
            "Python",
            "Java",
            "AI & ML",
            "Data Science",
            "Full Stack Development",
            "Data Analytics"
        ]
    )

    trainer_name = st.text_input("Trainer Name",value=trainer_name,disabled=True)

    resume = st.file_uploader("Upload Student Resume",type=["pdf","docx","doc"])

    btn = st.button("Add Student")

    if btn:

        if student_name.strip() == "":
            st.warning("Please enter student name")

        elif student_course == "Select Course":
            st.warning("Please select a course")

        elif resume is None:
            st.warning("Please upload student resume")

        else:

            try:

                file_name = ("student_resumes/"+ str(uuid.uuid4())+ "_"+ resume.name)

                upload_res = sup_obj.storage.from_("resumes").upload(
                    file_name,
                    resume.getvalue(),
                    file_options={
                        "content-type": "application/pdf"
                    }
                )

                resume_url = sup_obj.storage.from_("resumes").get_public_url(file_name)

                payload = {
                    "student_name": student_name,
                    "student_course": student_course,
                    "trainer_id": trainer_profile_id,
                    "trainer_name": trainer_name,
                    "resume_url": resume_url
                }

                res = requests.post(
                    "http://127.0.0.1:8000/add_student",
                    json=payload
                )

                if res.status_code == 200:
                    st.success("Student added successfully!")
                    st.rerun()

                else:
                    st.error("Unable to add student")
                    st.write(res.text)

            except Exception as e:
                st.error("Something went wrong!")
                st.write(str(e))

@st.dialog("Edit Student")
def EditStudent():

    st.subheader("Edit Student Details")

    matched_students = sup_obj.table("students").select("*").eq("trainer_id", trainer_profile_id).execute()

    if len(matched_students.data) == 0:
        st.warning("No students found.")
        return

    student_options = {student["student_name"] + " (" + student["student_id"][:8] + ")":student["student_id"]
        for student in matched_students.data
    }

    selected_student = st.selectbox("Select Student",list(student_options.keys()))

    selected_student_id = student_options[selected_student]

    selected_student_data = next(
        student for student in matched_students.data
        if student["student_id"] == selected_student_id
    )

    student_name = st.text_input("Student Name",value=selected_student_data["student_name"])

    course_options = [
        "Python",
        "Java",
        "AI & ML",
        "Data Science",
        "Full Stack Development",
        "Data Analytics"
    ]

    student_course = st.selectbox(
        "Student Course",
        course_options,
        index=course_options.index(
            selected_student_data["student_course"]
        )
    )
    if selected_student_data["resume_url"]:
        st.markdown(f"[View Current Resume]({selected_student_data['resume_url']})")

    new_resume = st.file_uploader("Upload New Resume",type=["pdf","doc","docx"],key="edit_student_resume")

    btn = st.button("Update Student")

    if btn:

        if student_name.strip() == "":
            st.warning("Please enter student name")

        else:

            existing_resume_url = selected_student_data["resume_url"]

            if new_resume is not None:

                file_name = ("student_resumes/"+ str(uuid.uuid4())+ "_"+ new_resume.name)

                upload_res = sup_obj.storage.from_("resumes").upload(
                    file_name,
                    new_resume.getvalue(),
                    file_options={
                        "content-type": "application/pdf"
                    }
                )

                new_resume_url = sup_obj.storage.from_("resumes").get_public_url(file_name)

            else:
                new_resume_url = existing_resume_url

            payload = {
                "student_name": student_name,
                "student_course": student_course,
                "resume_url": new_resume_url
            }

            try:

                res = requests.put(
                    f"http://127.0.0.1:8000/update_student/{selected_student_id}",
                    json=payload
                )

                if res.status_code == 200:
                    st.success("Student updated successfully!")
                    st.rerun()

                else:
                    st.error("Unable to update student")
                    st.write(res.text)

            except Exception as e:
                st.error(str(e))


@st.dialog("Delete Student")
def DeleteStudent():

    st.subheader("Delete Student Details")

    matched_students = sup_obj.table("students").select("*").eq("trainer_id", trainer_profile_id).execute()

    if len(matched_students.data) == 0:
        st.warning("No students found.")
        return

    student_options = {
        student["student_name"] + " (" + student["student_id"][:8] + ")":student["student_id"]
        for student in matched_students.data
    }

    selected_student = st.selectbox("Select Student",list(student_options.keys()))
    selected_student_id = student_options[selected_student]
    btn = st.button("Delete Student")

    if btn:

        st.session_state["confirm_student_delete"] = True

    if st.session_state.get("confirm_student_delete", False):

        st.warning("Are you sure you want to delete this student?")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Yes, Delete"):

                res = requests.delete(
                    f"http://127.0.0.1:8000/delete_student/{selected_student_id}"
                )

                if res.status_code == 200:
                    st.success("Student deleted successfully!")
                    st.session_state["confirm_student_delete"] = False
                    st.rerun()

                else:
                    st.error("Unable to delete student")
                    st.write(res.text)

        with col2:
            if st.button("Cancel"):
                st.session_state["confirm_student_delete"] = False
                st.rerun()


cl1, cl2, cl3 = st.columns(3)

with cl1:

    add_btn = st.button("Add Student")

    if add_btn:
        AddStudent()


with cl2:

    edit_btn = st.button("Edit Student")

    if edit_btn:
        EditStudent()


with cl3:

    delete_btn = st.button("Delete Student")
    if delete_btn:
        DeleteStudent()

st.divider()

st.subheader("My Students List")

matched_students = sup_obj.table("students").select("*").eq("trainer_id", trainer_profile_id).execute()
if len(matched_students.data) == 0:
    st.info("No students added yet.")
else:

    st.write("Total Students:", len(matched_students.data))
    st.divider()

st.subheader("My Students List")

matched_students = sup_obj.table("students").select("*").eq("trainer_id", trainer_profile_id).execute()

if len(matched_students.data) == 0:

    st.info("No students added yet.")

else:

    st.write("Total Students:", len(matched_students.data))

    student_table_data = []

    for student in matched_students.data:

        student_table_data.append({
            "Student ID": student["student_id"],
            "Student Name": student["student_name"],
            "Course": student["student_course"],
            "Trainer Name": student["trainer_name"],
            "Resume": student["resume_url"]
        })

    st.dataframe(
        student_table_data,
        column_config={"Resume": st.column_config.LinkColumn("Resume",display_text="View Resume")},
        use_container_width=True,
        hide_index=True
    )