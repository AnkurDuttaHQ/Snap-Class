from src.database.config import supabase
import bcrypt


def hash_pass(pwd):
    
    return bcrypt.hashpw(
        pwd.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")



def check_pass(pwd, hashed):
    try:
        return bcrypt.checkpw(
            pwd.encode("utf-8"),
            hashed.encode("utf-8")
        )
    except (ValueError, TypeError, AttributeError):
        return False



def check_teacher_exists(username):

    response = (
        supabase
        .table("teachers")
        .select("username")
        .eq("username", username)
        .execute()
    )

    return len(response.data) > 0


def create_teacher(username, password, name):

    username = username.strip()
    name = name.strip()

    if not username or not password or not name:
        return None

    if check_teacher_exists(username):
        return None

    hashed_password = hash_pass(password)

    data = {
        "username": username,
        "password": hashed_password,
        "name": name
    }

    response = (
        supabase
        .table("teachers")
        .insert(data)
        .execute()
    )

    return response.data



def teacher_login(username, password):

    username = username.strip()

    if not username or not password:
        return None

    response = (
        supabase
        .table("teachers")
        .select("teacher_id, username, password, name")
        .eq("username", username)
        .execute()
    )

    if not response.data:
        return None

    teacher = response.data[0]

    if check_pass(password, teacher["password"]):

        return {
            "teacher_id": teacher["teacher_id"],
            "username": teacher["username"],
            "name": teacher["name"]
        }

    return None

def get_teacher(username):

    response = (
        supabase
        .table("teachers")
        .select("username, name")
        .eq("username", username)
        .execute()
    )

    if response.data:
        return response.data[0]

    return None

def get_all_students():
    response = supabase.table("students").select("*").execute()
    return response.data

def create_student(new_name,face_embedding=None,voice_embedding=None):
    data = {'name':new_name,'face_login':face_embedding,'voice_login':voice_embedding}
    response = supabase.table("students").insert(data).execute()
    return response.data

def create_subject(code,name,section,teacher_id):
    data ={"subject_code":code,"subject_name":name,"section":section,"teacher_id":teacher_id}
    response = supabase.table("subjects").insert(data).execute()
    return response.data

def get_teacher_subject(teacher_id):
    response = supabase.table("subjects").select("* ,subject_students(count),attendence_logs(timestamps)").eq("teacher_id" , teacher_id).execute()
    subject = response.data

    for sub in subject:
        sub["total_students"] = sub.get("subject_students",[{}])[0].get('count',0) if sub.get("subject_students") else 0
        attendence = sub.get("attendence_logs",[])
        unique_sessions = len(set(log['timestamps'] for log in attendence))
        sub["total_classes"] = unique_sessions

        sub.pop("Subject_students",None)
        sub.pop("attendence_logs",None)

    return subject

def enroll_student_tosubject(subject_id,student_id):
    data = {"subject_id":subject_id,"student_id":student_id}
    response = supabase.table("subject_students").insert(data).execute()
    return response.data


def unenroll_student_tosubject(subject_id, student_id):

    response = (
        supabase
        .table("subject_students")
        .delete()
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .execute()
    )

    return response.data


def get_student_subjects(student_id):

    response = (
        supabase
        .table("subject_students")
        .select("*, subjects(*)")
        .eq("student_id", student_id)
        .execute()
    )

    return response.data or []


def get_student_attendence(student_id):

    response = (
        supabase
        .table("attendence_logs")
        .select("*, subjects(*)")
        .eq("student_id", student_id)
        .execute()
    )

    return response.data or []


def create_attendance(logs):
    response = supabase.table("attendence_logs").insert(logs).execute()
    return response.data


def get_attendance_for_teacher(teacher_id):
    response = (
        supabase.table("attendence_logs")
        .select("""
            student_id,
            subject_id,
            timestamps,
            ispresent,
            subjects!inner(
                subject_id,
                subject_name,
                subject_code,
                teacher_id
            ),
            students(
                student_id,
                name
            )
        """)
        .eq("subjects.teacher_id", teacher_id)
        .order("timestamps", desc=True)
        .execute()
    )

    return response.data or []
