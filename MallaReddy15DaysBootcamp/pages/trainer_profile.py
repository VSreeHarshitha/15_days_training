import streamlit as st 
from supabase import create_client 
import requests
import uuid
SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""

sup_obj=create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

st.title("Trainer_profile")

matched_profile_row=sup_obj.table("trainer_profiles2").select("*").eq("user_id",st.session_state["id"]).execute()


if len(matched_profile_row.data) == 0:
    st.write("no profile found for this trainer")
else:
    st.write(matched_profile_row.data[0]) 

@st.dialog("TrainerProfile")
def CreateProfile():
    st.subheader("Trainer_Profile_Form")

    spec=st.text_input("Specialization",placeholder="Enter Specialization")
    exp=st.number_input("Experience")
    l_url=st.text_input("LinkedIn_URL",placeholder="Enter Linked url")
    pic=st.file_uploader("Profile pic upload here ",type=["jpg","jpeg","png"])
    btn=st.button("Create")

    if btn:
        file_name = "trainer_profile_pics/" + pic.name
        sup_obj.storage.from_("profiles").upload(file_name,pic.getvalue(),file_options={"content-type": pic.type})
        img_url = sup_obj.storage.from_("profiles").get_public_url(file_name)
        payload={
            "trainer_spec":spec,
            "trainer_exp":int(exp),
            "trainer_linked_url":l_url,
            "user_id":st.session_state["id"],
            "profile_img_url":img_url
        }

        res=requests.post("http://127.0.0.1:8000/trainer_profiles_create",json=payload)
        st.write("Status Code:",res.status_code)
        st.write("Response:",res.text)
        st.write("Content Type:",res.headers.get("content-type"))
#        st.write(res)
#        main_res=res.json()

#        st.write(main_res)


@st.dialog("UpdateProfile")
def UpdateProfile(incoming_loggedin_trainer_id_for_update_for_profile):
    profile_data = matched_profile_row.data[0]

    st.subheader("Update Trainer Profile")
    spec=st.text_input("Specialization",placeholder="Enter Specialization",value=profile_data["trainer_spec"])
    exp=st.number_input("Experience",value=profile_data["trainer_exp"])
    l_url=st.text_input("LinkedIn_URL",placeholder="Enter Linked url",value=profile_data["trainer_linked_url"])
    if profile_data["profile_img_url"]:
        st.image(profile_data["profile_img_url"],width=200),
        st.caption="Current Profile Image"
    pic=st.file_uploader("Upload New Profile Picture",type=["jpg","jpeg","png"])
    btn=st.button("Update")

    if btn:
        existing_img_url=profile_data["profile_img_url"]
        if pic is not None:
            file_name = "trainer_profile_pics/" + str(uuid.uuid4()) + "_" +pic.name
            sup_obj.storage.from_("profiles").upload(
                file_name,
                pic.getvalue(),
                file_options={
                    "content-type": pic.type
                }
                    )
            new_trainer_profile_img_url = sup_obj.storage.from_("profiles").get_public_url(file_name)
        payload={
                    "trainer_spec":spec,
                    "trainer_exp":int(exp),
                    "trainer_linked_url":l_url,
                    "user_id":st.session_state["id"],
                    "profile_img_url":new_trainer_profile_img_url if pic is not None else existing_img_url#or reassiging the image url like a=10,a=20
                }
        res = requests.put(f"http://127.0.0.1:8000/update_trainer_profile/{incoming_loggedin_trainer_id_for_update_for_profile}", json=payload)
        
        st.success("updated profile successfully")
        if res.status_code == 200:
            st.success("Profile updated successfully!")
            st.rerun()
        else:
            st.error("Profile update failed!")
            st.write(res.status_code)
            st.write(res.text)
    

cl1,cl2,cl3=st.columns(3)


with cl1:
    c_p_btn=st.button("CreateProfile")
    if c_p_btn:
        CreateProfile()

with cl2:
    u_p_btn=st.button("UpdateProfile")
    if u_p_btn:
        if len(matched_profile_row.data) == 0:
            st.warning("No profile found. Please create a profile first.")
        else:
            UpdateProfile(st.session_state["id"])

with cl3:
    d_p_btn=st.button("DeleteProfile")
    if d_p_btn:
        loggedin_trainer_id=st.session_state["id"]
        res=requests.delete(f"http://127.0.0.1:8000/delete_trainer/{loggedin_trainer_id}")
        st.write(res.json())      
        st.rerun()