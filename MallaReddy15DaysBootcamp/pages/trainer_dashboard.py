import streamlit as st 


# if "status" in st.session_state: # loggin aite if execute avvali / session_state status key undali
#     st.title("Welcome To Trainer_Dashboard")
#     st.write("Role :-- ",st.session_state["role"])
#     st.write("User_ID :-- ",st.session_state["id"])


# elif  st.session_state["role"] = "Trainer": # if Student !=Trainer     
#     st.warning("You are not supposed to access this dashboard cause yiu are with another role") 

# else: # login avvakapotey
#     st.warning("You are not loggedin pls login to access this dashboard") 


if not st.session_state.get("status", False): # login avvakaptey
    st.warning("pls login first")
    # st.switch_page(fe.py)
elif st.session_state.get("role") != "Trainer": # logfedin but not trainer
    st.warning("acces denied")
else: # login + role ==Trainer aite
    st.title("Welcome To Trainer_Dashboard")
    st.write("Role :-- ",st.session_state["role"])
    st.write("User_ID :-- ",st.session_state["id"])    

    st.divider()

    cl1,cl2=st.columns(2)

    with cl1:
        t_p_btn=st.button("Trainer_Profile")
        if t_p_btn:
            st.switch_page("pages/trainer_profile.py")
        
    with cl2:
        if st.button("My_Students"):
            st.switch_page("pages/trainer_student_features.py")   

    cl3,cl4=st.columns(2)

    with cl3:
        if st.button("Notes", key="notes_btn"):
            st.switch_page("pages/notes_page.py")
    with cl4:
        if st.button("Tasks", key="tasks_btn"):
            st.switch_page("pages/tasks_page.py")       
