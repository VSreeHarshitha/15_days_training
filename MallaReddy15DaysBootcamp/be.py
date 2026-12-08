from fastapi import FastAPI
from supabase import create_client 
fastapi_obj=FastAPI()


SUPABASE_URL=""
SUPABASE_PUBLISHABLE_KEY=""

sup_obj=create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)

# uvicorn filename:obj_name --reload 
# uvicorn be:fastapi_obj --reload

@fastapi_obj.delete("/delete_task/{tasks_id}")
def delete_task(tasks_id: str, trainer_id: str):
    res_from_task_table = sup_obj.table("tasks").delete().eq("tasks_id", tasks_id).eq("trainer_id", trainer_id).execute()
    if len(res_from_task_table.data) == 0:
        return {"msg": "Task not deleted"}
    return {"msg": "Task deleted successfully"}



@fastapi_obj.delete("/delete_task/{tasks_id}")
def delete_task(tasks_id: str):

    res_from_task_table = sup_obj.table("tasks").delete().eq("tasks_id", tasks_id).execute()

    if len(res_from_task_table.data) == 0:
        return {"msg": "Task not deleted"}

    return {"msg": "Task deleted successfully"}

@fastapi_obj.put("/update_task/{tasks_id}")
def update_task(tasks_id: str, incoming_data_from_task: dict):

    res_from_task_table = sup_obj.table("tasks").update(incoming_data_from_task).eq("tasks_id", tasks_id).execute()

    if len(res_from_task_table.data) == 0:
        return {"msg": "Task not updated"}

    return {"msg": "Task updated successfully"}

@fastapi_obj.post("/add_task")
def add_task(incoming_data_from_task: dict):

    res_from_task_table = sup_obj.table("tasks").insert(incoming_data_from_task).execute()

    if len(res_from_task_table.data) == 0:
        return {"msg": "Task not added"}

    return {"msg": "Task added successfully"}

@fastapi_obj.post("/add_student")
def add_student(incoming_student_data: dict):
    res = sup_obj.table("students").insert(incoming_student_data).execute()
    main_res = res.data[0]
    return {
        "msg": "Student added successfully",
        "data": main_res
    }

@fastapi_obj.put("/update_student/{student_id}")
def update_student(student_id: str, incoming_student_data: dict):

    res = sup_obj.table("students").update(incoming_student_data).eq("student_id", student_id).execute()
    if not res.data:
        return {"msg": "Student not found"}

    return {
        "msg": "Student updated successfully",
        "data": res.data[0]
    }

@fastapi_obj.delete("/delete_student/{student_id}")
def delete_student(student_id: str):

    res = sup_obj.table("students").delete().eq(
        "student_id", student_id
    ).execute()

    if not res.data:
        return {"msg": "Student not found"}

    return {
        "msg": "Student deleted successfully"
    }

@fastapi_obj.put("/update_trainer_profile/{incoming_loggedin_trainer_for_updated_id}")
def UpdateProfile(incoming_loggedin_trainer_for_updated_id:str,payload:dict):
    res= sup_obj.table("trainer_profiles2").update(payload).eq("user_id",incoming_loggedin_trainer_for_updated_id).execute()
    main_res=res.data[0]
    return {
        "data":main_res
        }

@fastapi_obj.delete("/delete_trainer/{loggedin_trainer_id}")
def delete_trainer__(loggedin_trainer_id : str):
    sup_obj.table("users").delete().eq("id",loggedin_trainer_id).execute()
    return {
        "msg":"trainer deleted successfully....."
    }


@fastapi_obj.post("/trainer_profiles_create")
def create_profile(incoming_data_from_create_profile_dailog_box:dict):
    res_from_trainer_profiles_table=sup_obj.table("trainer_profiles2").insert(incoming_data_from_create_profile_dailog_box).execute()
    print(res_from_trainer_profiles_table)
    main_res=res_from_trainer_profiles_table.data[0]
    return {
        "spec":main_res["trainer_spec"],
        "exp":main_res["trainer_exp"],
        "url":main_res["trainer_linked_url"],
        "img":main_res["profile_img_url"]
    }



@fastapi_obj.post("/login")
def login__(incoming_data_from_login_form :dict):
    matched_row_from_table=sup_obj.table("users").select("*").eq("email",incoming_data_from_login_form["email"]).eq("password",incoming_data_from_login_form["password"]).eq("role",incoming_data_from_login_form["role"]).execute()
    print(matched_row_from_table,"matched row")

    list__=matched_row_from_table.data  #list__=[{}]

    return {
        "message":"login successful",
        "id":list__[0]["id"],
        "role":list__[0]["role"],
        "email":list__[0]["email"]
    }

@fastapi_obj.post("/registration")
def reg__(incoming_data_from_reg_form : dict): # type annotation
    print(incoming_data_from_reg_form) 
    # data insertimg to tavle in supabase 

    res_from_table=sup_obj.table("users").insert(incoming_data_from_reg_form).execute()
    print(res_from_table,"res from supabase")

    if res_from_table.data:
        return {
            "message":"successfully registered"
        }



