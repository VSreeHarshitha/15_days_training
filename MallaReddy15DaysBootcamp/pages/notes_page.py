import streamlit as st
from supabase import create_client
import uuid

SUPABASE_URL = ""
SUPABASE_PUBLISHABLE_KEY = ""

sup_obj = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)

st.title("Trainer Notes")

if "id" not in st.session_state:
    st.error("Please login first.")
    st.stop()

loggedin_trainer_id = st.session_state["id"]

matched_trainer_row = (sup_obj.table("trainer_profiles2").select("*").eq("user_id", loggedin_trainer_id).execute())

if not matched_trainer_row.data:
    st.warning("Trainer profile not found.")
    st.stop()

trainer_profile_id = matched_trainer_row.data[0]["id"]
#delete notes
@st.dialog("Delete Notes")
def delete_notes_dialog():

    notes_response = (sup_obj.table("notes").select("*").eq("trainer_id", trainer_profile_id).execute())

    if not notes_response.data:
        st.info("No notes available to delete.")
        return

    notes_list = notes_response.data

    selected_note = st.selectbox(
        "Select Notes to Delete",
        notes_list,
        format_func=lambda x: x["notes_title"],
        key="delete_selected_note"
    )

    st.warning(
        f"Are you sure you want to delete {selected_note['notes_title']}?"
    )

    if st.button("Confirm Delete", key="confirm_delete_btn"):

        try:

            # Delete record from database
            sup_obj.table("notes").delete().eq(
                "notes_id", selected_note["notes_id"]
            ).execute()

            # Delete PDF from Storage
            sup_obj.storage.from_("trainer_notes").remove(
                [selected_note["notes_path"]]
            )

            st.success("Notes deleted successfully!")

            st.rerun()

        except Exception as e:
            st.error(f"Delete failed: {e}")
#edit notes
@st.dialog("Edit Notes")
def edit_notes_dialog():

    notes_response = (sup_obj.table("notes").select("*").eq("trainer_id", trainer_profile_id).execute())

    if not notes_response.data:
        st.info("No notes available to edit.")
        return

    notes_list = notes_response.data
    selected_note = st.selectbox("Select Notes",notes_list,format_func=lambda x: x["notes_title"],key="edit_selected_note")
    new_title = st.text_input("Enter New Notes Title",value=selected_note["notes_title"],key="edit_notes_title")
    new_file = st.file_uploader("Upload Replacement PDF",type=["pdf"],key="edit_notes_upload")

    if st.button("Update Notes", key="update_notes_btn"):

        if not new_title:
            st.warning("Please enter notes title.")

        elif new_file is None:
            st.warning("Please upload a replacement PDF.")

        else:
            try:
                old_notes_path = selected_note["notes_path"]

                new_file_name = (str(uuid.uuid4()) + "_" + new_file.name)
                new_notes_path = (f"{trainer_profile_id}/{new_file_name}")
                new_file_bytes = new_file.getvalue()
                sup_obj.storage.from_("trainer_notes").upload(path=new_notes_path, file=new_file_bytes, file_options={
                        "content-type": "application/pdf"
                    }
                )

                updated_data = {
                    "notes_title": new_title,
                    "notes_size": len(new_file_bytes),
                    "notes_type": "application/pdf",
                    "notes_path": new_notes_path
                }
                sup_obj.table("notes").update(updated_data).eq("notes_id", selected_note["notes_id"]).execute()
                sup_obj.storage.from_("trainer_notes").remove([old_notes_path])
                st.success("Notes updated successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Update failed: {e}")

@st.dialog("Upload Notes")
def add_notes_dialog():
    notes_title = st.text_input("Enter Notes Title")
    uploaded_file = st.file_uploader("Upload PDF Notes",type=["pdf","doc","docx"],key="notes_upload")

    if st.button("Upload", key="upload_notes_btn"):

        if not notes_title:
            st.warning("Please enter notes title.")

        elif uploaded_file is None:
            st.warning("Please upload a PDF file.")

        else:
            try:
                file_name = uploaded_file.name
                unique_file_name = (str(uuid.uuid4()) + "_" + file_name)
                notes_path = (f"{trainer_profile_id}/{unique_file_name}")
                file_bytes = uploaded_file.getvalue()
                sup_obj.storage.from_("trainer_notes").upload(path=notes_path,file=file_bytes,file_options={
                        "content-type": "application/pdf"})
                notes_data = {
                    "notes_title": notes_title,
                    "notes_size": len(file_bytes),
                    "notes_type": "application/pdf",
                    "trainer_id": trainer_profile_id,
                    "notes_path": notes_path
                }
                sup_obj.table("notes").insert(notes_data).execute()
                st.success("Notes uploaded successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Upload failed: {e}")

cl1, cl2, cl3 = st.columns(3)

with cl1:

    if st.button("Add File", key="add_file_btn"):
        add_notes_dialog()

with cl2:

    edit_btn = st.button("Edit File", key="edit_file_btn")
    if edit_btn:
        edit_notes_dialog()

with cl3:

    delete_btn = st.button("Delete File", key="delete_file_btn")
    if delete_btn:
        delete_notes_dialog()

st.subheader("Uploaded Notes")

notes_response = (sup_obj.table("notes").select("*").eq("trainer_id", trainer_profile_id).order("notes_title").execute())

if notes_response.data:

    for note in notes_response.data:

        col1, col2, col3 = st.columns([3, 1, 1])

        with col1:
            st.write("📄", note["notes_title"])

        with col2:
            file_size = note["notes_size"] / 1024
            st.write(f"{file_size:.2f} KB")

        with col3:
            if st.button("Preview", key=f"preview_{note['notes_id']}"):
                st.session_state["selected_note"] = note

else:
    st.info("No notes uploaded yet.")

@st.dialog("PDF Preview", width="large")
def preview_notes_dialog(note):

    try:
        signed_url_response = (sup_obj.storage.from_("trainer_notes").create_signed_url(note["notes_path"], 3600))
        pdf_url = signed_url_response["signedURL"]

        st.markdown(f"""<iframe src="{pdf_url}" width="100%" height="650px" style="border:none;"> </iframe>""",unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Preview failed: {e}")
if "selected_note" in st.session_state:
    preview_notes_dialog(st.session_state["selected_note"])