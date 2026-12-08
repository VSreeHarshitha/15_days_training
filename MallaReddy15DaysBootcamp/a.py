# import streamlit as st 
# print(st)
# # import requests

# from supabase import create_client 


# SUPABASE_URL=""
# SUPABASE_PUBLISHABLE_KEY="""

# sup_obj=create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

# pic=st.file_uploader("Upload Profile Picture",["jpeg","png","jpg"]) pic.name
# if pic:
#     st.image(pic,width=150)
#     file_name="trainer_profile_pics/"+pic.name #
#     #  trainer_profile_pics/+vamsiEnduriresume
#     #  file_name="trainer_profile_pics/vamsiEnduriresume"

#     sup_obj.storage.from_("profiles").upload(file_name,pic.getvalue())
#     img_url=sup_obj.storage.from_("profiles").get_public_url(file_name)
#     st.success("Image Uploaded Successfully!")
#     st.write(img_url)


import streamlit as st 
from supabase import create_client 


SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""

sup_obj=create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

pic=st.file_uploader("Upload image",type=["png","jpeg","jpg"])

if pic:
    st.image(pic,width=200)
    st.write(pic.name)

btn=st.button("Upload")

if btn:
    file_name="trainer_profile_pics/"+pic.name
    sup_obj.storage.from_("profiles").upload(file_name,pic.getvalue())
    img_url=sup_obj.storage.from_("profiles").get_public_url(file_name)

    st.write(img_url)
    
