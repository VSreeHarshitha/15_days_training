import streamlit as st
from supabase import create_client
import uuid
import requests
SUPABASE_URL = ""
SUPABASE_PUBLISHABLE_KEY = ""
sup_obj = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)
st.title("Trainer Tasks")
if "id" not in st.session_state:
    st.error("Please login first.")
    st.stop()
loggedin_trainer_id = st.session_state["id"]
matched_trainer_row = (sup_obj.table("trainer_profiles2").select("*").eq("user_id", loggedin_trainer_id).execute())

if not matched_trainer_row.data:
    st.warning("Trainer profile not found.")
    st.stop()

trainer_profile_id = matched_trainer_row.data[0]["id"]
# delete task
@st.dialog("Delete Task")
def DeleteTask():
    st.subheader("Delete Task")
    tasks_id = st.text_input("Enter Task ID")
    btn = st.button("Delete")
    if btn:
        if not tasks_id:
            st.warning("Please enter Task ID.")
        else:
            res = requests.delete(f"http://127.0.0.1:8000/delete_task/{tasks_id}",params={"trainer_id": trainer_profile_id})
            st.write("Status Code:", res.status_code)
            st.write("Response:", res.text)
            st.write("Content Type:", res.headers.get("content-type"))
            if res.status_code == 200:
                st.success("Task deleted successfully!")
                st.rerun()
            else:
                st.error("Task deletion failed!")
# edit task
@st.dialog("Edit Task")
def EditTask():
    st.subheader("Edit")
    tasks_id = st.text_input("Enter Task ID")
    new_title = st.text_input("Enter New Task Title")
    new_file = st.file_uploader("Upload Replacement Document",type=["pdf", "doc", "docx"])
    btn = st.button("Update")
    if btn:
        if not tasks_id:
            st.warning("Please enter Task ID.")
        elif not new_title:
            st.warning("Please enter task title.")
        elif new_file is None:
            st.warning("Please upload a document.")
        else:
            file_name = str(uuid.uuid4()) + "_" + new_file.name
            tasks_path = f"{trainer_profile_id}/{file_name}"
            file_bytes = new_file.getvalue()
            sup_obj.storage.from_("trainer_tasks").upload(tasks_path,file_bytes,file_options={"content-type": new_file.type})
            file_url = sup_obj.storage.from_("trainer_tasks").get_public_url(tasks_path)
            payload = {
                "tasks_title": new_title,
                "tasks_size": len(file_bytes),
                "tasks_type": new_file.type,
                "tasks_path": tasks_path,
                "task_file_url": file_url,
                "trainer_id": trainer_profile_id
            }
            res = requests.put(f"http://127.0.0.1:8000/update_task/{tasks_id}",json=payload)
            st.write("Status Code:", res.status_code)
            st.write("Response:", res.text)
            if res.status_code == 200:
                st.success("Task updated successfully!")
                st.rerun()
            else:
                st.error("Task update failed!")
# add task
@st.dialog("Add Task")
def AddTask():
    st.subheader("Task Form")
    title = st.text_input("Task Title")
    file = st.file_uploader("Upload Task",type=["pdf", "doc", "docx"])
    btn = st.button("Add")
    if btn:
        if not title:
            st.warning("Please enter task title.")
        elif file is None:
            st.warning("Please upload task file.")
        else:
            file_name = str(uuid.uuid4()) + "_" + file.name
            tasks_path = f"{trainer_profile_id}/{file_name}"
            file_bytes = file.getvalue()
            sup_obj.storage.from_("trainer_tasks").upload(tasks_path,file_bytes,file_options={"content-type": file.type})
            file_url = sup_obj.storage.from_("trainer_tasks").get_public_url(tasks_path)
            payload = {
                "tasks_title": title,
                "tasks_size": len(file_bytes),
                "tasks_type": file.type,
                "trainer_id": trainer_profile_id,
                "tasks_path": tasks_path,
                "task_file_url": file_url
            }
            res = requests.post("http://127.0.0.1:8000/add_task",json=payload)
            st.write("Status Code:", res.status_code)
            st.write("Response:", res.text)
            st.write("Content Type:", res.headers.get("content-type"))
            if res.status_code == 200:
                st.success("Task added successfully!")
                st.rerun()

            else:
                st.error("Task addition failed!")
# buttons
cl1, cl2, cl3 = st.columns(3)
with cl1:
    if st.button("Add Task"):
        AddTask()
with cl2:
    if st.button("Edit Task"):
        EditTask()
with cl3:
    if st.button("Delete Task"):
        DeleteTask()
# uploaded tasks
st.subheader("Uploaded Tasks")
tasks_response = sup_obj.table("tasks").select("*").eq("trainer_id", trainer_profile_id).order("tasks_title").execute()
if tasks_response.data:
    for task in tasks_response.data:
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            st.write("📄", task["tasks_title"])
            st.write("Task ID:", task["tasks_id"])
        with col2:
            file_size = task["tasks_size"] / 1024
            st.write(f"{file_size:.2f} KB")
        with col3:
            if st.button("Preview", key=f"preview_{task['tasks_id']}"):
                st.session_state["selected_task"] = task
                st.rerun()
else:
    st.info("No tasks uploaded yet.")
# PDF Preview
@st.dialog("PDF Preview", width="large")
def preview_tasks_dialog(task):
    try:
        signed_url_response = (
    sup_obj.storage.from_("trainer_tasks").create_signed_url(
        task["tasks_path"].strip(), 3600
    )
)

        pdf_url = signed_url_response["signedURL"]
        st.markdown(f"""<iframe src="{pdf_url}" width="100%" height="650px" style="border:none;"></iframe>""",unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Preview failed: {e}")
if "selected_task" in st.session_state:
    preview_tasks_dialog(st.session_state["selected_task"])
