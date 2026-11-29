import streamlit as st
from src.components.header import header_layout_dashboard_login_teacher,header_layout_dashboard_register_teacher,header_layout_teacher_dashboard
from src.ui.home_basic_layout import home_page_dashboard,style_base_layout
from src.components.footer import footer_layout_dashboard
from src.database.db import check_teacher_exists , create_teacher ,teacher_login,get_teacher_subject,get_attendance_for_teacher
from datetime import date
from src.components.create_subject_diologue import create_subject_dialog
from src.components.subject_card import subject_card
from src.components.share_subject_dialog import share_subject_dialog
from src.components.add_photo_dialog import add_photos_dialog
import numpy as np
from src.pipelines.face_recognisition_model import predict_attendence
from src.database.config import supabase
from datetime import datetime
import pandas as pd
from src.components.attendance_dialog_results import attendance_result_dialog
from src.components.voice_attendance_dialog import voice_attendance_dialog

def teacher_screen():
    home_page_dashboard()
    style_base_layout()
    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type=='login':
        teacher_screen_login()
    else:
        teacher_screen_register()

## teacher Dashboard 

def teacher_dashboard():

    teacher_data = st.session_state.teacher_data

    # ---------------- HEADER ----------------
    c1, c2 = st.columns(
    [1.2, 1],
    vertical_alignment="center",
    gap="large"
)

    with c1:
        header_layout_teacher_dashboard()

    with c2:
        st.subheader(
            f"Welcome, {st.session_state.teacher_data['name']}"
        )

        if st.button(
            "Logout",
            type="secondary",
            key="loginbackbtn"
        ):
            st.session_state["isLoggedin"] = False
            st.session_state.pop("teacher_data", None)
            st.session_state.pop("current_teacher_tab", None)
            st.rerun()
    st.divider()

    # ---------------- TAB NAVIGATION ----------------

    
    
    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = "take_attendance"

    tab1, tab2, tab3 = st.columns(3)

    with tab1:
        type1 = (
            "primary"
            if st.session_state.current_teacher_tab == "take_attendance"
            else "secondary"
        )

        if st.button(
            "Take Attendance",
            type=type1,
            width="stretch",
            icon=":material/ar_on_you:"
        ):
            st.session_state.current_teacher_tab = "take_attendance"
            st.rerun()


    with tab2:
        type2 = (
            "primary"
            if st.session_state.current_teacher_tab == "manage_subjects"
            else "secondary"
        )

        if st.button(
            "Manage Subjects",
            type=type2,
            width="stretch",
            icon=":material/menu_book:"
        ):
            st.session_state.current_teacher_tab = "manage_subjects"
            st.rerun()


    with tab3:
        type3 = (
            "primary"
            if st.session_state.current_teacher_tab == "attendance_records"
            else "secondary"
        )

        if st.button(
            "Attendance Records",
            type=type3,
            width="stretch",
            icon=":material/cards_stack:"
        ):
            st.session_state.current_teacher_tab = "attendance_records"
            st.rerun()


    st.divider()

    # ---------------- TAKE ATTENDANCE ----------------
    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendence()
    if st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()
    if st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()

    footer_layout_dashboard()

## Intermediate function after login state chnage to dashboard
def login_teacher(username , password):
    if not username or not password:
        return False
    teacher = teacher_login(username , password)
    if teacher:
        st.session_state.user_role = "teacher"
        st.session_state.teacher_data = teacher
        st.session_state.isLoggedin = True
        return True

    return False

def teacher_screen_login():
    header_layout_dashboard_login_teacher()
   
    st.markdown("""
            <style>
            @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis&family=Outfit:wght@400;500;600;700&display=swap');
    
            .teacher-page-title {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: clamp(20px, 4vw, 48px) !important;
                font-weight: 400 !important;
                line-height: 1.2 !important;
                letter-spacing: -1px !important;
                color: #24243D !important;
                text-align: center !important;
                margin: 15px 0 30px 0 !important;
            }

            /* Input fields */
            .stTextInput input {
                height: 55px !important;
                width : 100px !important;
                font-size: 17px !important;
                padding: 12px 20px !important;
                border-radius: 12px !important;
            }

            /* Input labels */
            .stTextInput label {
                font-size: 17px !important;
                margin-bottom: 8px;
            }
            </style>
            """, unsafe_allow_html=True)
    teacher_username = st.text_input("Enter your username",placeholder="john Doe")
    teacher_password = st.text_input("Enter your password",type="password")

    st.divider()

    btncol1,btncol2 = st.columns(2)

    with btncol1:
        if st.button('Login',type="primary",icon=":material/passkey:",shortcut="Enter",width="stretch"):
            if login_teacher(teacher_username,teacher_password):
                st.toast("Welcome Back!",icon="🤗")
                import time
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid login Credentials")
    with btncol2:
        if st.button("Register",type="secondary",width="stretch",shortcut="Shift+Enter"):
            st.session_state.teacher_login_type="register"
            st.rerun()

    footer_layout_dashboard()


## Function to create a tacher profile 
def teacher_register(teacher_name,teacher_username,teacher_pass,teacher_confirm_pass):
    if not teacher_username or not teacher_pass or not teacher_confirm_pass:
        return False , "All Fields are required !"
    if check_teacher_exists(teacher_username):
        return False , " Username already taken"
    if teacher_pass != teacher_confirm_pass:
        return False , "Password doesn't match"
    try:
        create_teacher(teacher_username,teacher_pass,teacher_name)
        return True , "Successfully Registered ! Redirect to login...."
    except Exception as e :
        return False , "Registration failed !Unexpected Error"

def teacher_screen_register():
    header_layout_dashboard_register_teacher()
    st.markdown("""
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis&family=Outfit:wght@400;500;600;700&display=swap');
        
                .teacher-page-title {
                    font-family: 'Climate Crisis', sans-serif !important;
                    font-size: clamp(20px, 4vw, 48px) !important;
                    font-weight: 400 !important;
                    line-height: 1.2 !important;
                    letter-spacing: -1px !important;
                    color: #24243D !important;
                    text-align: center !important;
                    margin: 15px 0 30px 0 !important;
                }
    
                /* Input fields */
                .stTextInput input {
                    height: 55px !important;
                    width : 100px !important;
                    font-size: 17px !important;
                    padding: 12px 20px !important;
                    border-radius: 12px !important;
                }
    
                /* Input labels */
                .stTextInput label {
                    font-size: 17px !important;
                    margin-bottom: 8px;
                }
                </style>
                """, unsafe_allow_html=True)
    teacher_username = st.text_input("Enter your username",placeholder="johndoe")
    teacher_name = st.text_input("Enter your name",placeholder="John Doe")
    teacher_pass = st.text_input("Enter your password",type="password")
    teacher_confirm_pass=st.text_input("Conform Your Password",type="password")
    
    st.divider()
    
    btncol1,btncol2 = st.columns(2)
    
    with btncol1:
        if st.button("Register",type="primary",width="stretch",shortcut="Shift+Enter"):
            success , message = teacher_register(teacher_name,teacher_username, teacher_pass,teacher_confirm_pass)
            if success:
                st.success(message)
                import time
                time.sleep(2)
                st.session_state.teacher_login_type="login"
                st.rerun()
            else:
                st.error(message);

         
    with btncol2:
        
        if st.button('Login Instead',type="secondary",icon=":material/passkey:",shortcut="Enter",width="stretch"):
            st.session_state.teacher_login_type="login"
            st.rerun()
        
    footer_layout_dashboard()
    

def teacher_tab_take_attendence():
    teacher_id = st.session_state.teacher_data["teacher_id"]

    st.header("Take AI Attendance")

    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subject(teacher_id)

    if not subjects:
        st.warning("You have not created any subjects yet!")
        return

    subjects_options = {
        f"{s['subject_name']} - {s['subject_code']}": s['subject_id']
        for s in subjects
    }

    col1, col2 = st.columns([3, 1], vertical_alignment="bottom")

    with col1:
        selected_subject_label = st.selectbox(
            "Select Subject",
            options=list(subjects_options.keys())
        )

    with col2:
        if st.button(
            "Add Photos",
            type="primary",
            icon=":material/photo_library:"
        ):
            add_photos_dialog()

    selected_subjects_id = subjects_options[selected_subject_label]

    st.divider()

    if st.session_state.attendance_images:
        st.header("Added Photos")
        gallery_cols = st.columns(2)

        for idx, img in enumerate(st.session_state.attendance_images):
            with gallery_cols[idx % 2]:
                st.image(img, width="stretch")

    has_photos = bool(st.session_state.attendance_images)

    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button(
            "Clear all photos",
            type="primary",
            width="stretch",
            icon=":material/delete:",
            disabled=not has_photos
        ):
            st.session_state.attendance_images = []
            st.rerun()

    with c2:
        if st.button(
            "Run face analysis",
            type="secondary",
            width="stretch",
            icon=":material/analytics:",
            disabled=not has_photos
        ):

            with st.spinner("Deep Scanning classroom photos...."):

                all_detected_id = {}

                # Face recognition
                for idx, img in enumerate(st.session_state.attendance_images):

                    img_np = np.array(img.convert("RGB"))

                    detected, _, _ = predict_attendence(img_np)

                    if detected:
                        for sid in detected.keys():
                            student_id = int(sid)

                            all_detected_id.setdefault(
                                student_id, []
                            ).append(f"Photo {idx + 1}")

                # Fetch enrolled students
                enrolled_res = (
                    supabase.table("subject_students")
                    .select("*, students(*)")
                    .eq("subject_id", selected_subjects_id)
                    .execute()
                )

                enrolled_students = enrolled_res.data or []

                if not enrolled_students:
                    st.warning("No students enrolled in this course.")

                else:
                    results = []
                    attendance_to_log = []

                    current_timestamp = datetime.now().strftime(
                        "%Y-%m-%dT%H:%M:%S"
                    )

                    # Generate attendance results
                    for node in enrolled_students:

                        student = node["students"]

                        if not student:
                            continue

                        student_id = int(student["student_id"])

                        sources = all_detected_id.get(student_id, [])

                        is_present = len(sources) > 0

                        results.append({
                            "Name": student["name"],
                            "ID": student["student_id"],
                            "Source": ", ".join(sources) if is_present else "-",
                            "Status": "✅ Present" if is_present else "❌ Absent"
                        })

                        attendance_to_log.append({
                            "student_id": student["student_id"],
                            "subject_id": selected_subjects_id,
                            "timestamps": current_timestamp,
                            "ispresent": bool(is_present)
                        })

                    # Show confirmation dialog only when results exist
                    if results:
                        attendance_result_dialog(
                            pd.DataFrame(results),
                            attendance_to_log
                        )
                    else:
                        st.warning("No valid student records found.")

    with c3:
        if st.button(
            "Use Voice Attendance",
            type="primary",
            icon=":material/mic:"
        ):
            voice_attendance_dialog(selected_subjects_id)

def teacher_tab_manage_subjects():
    teacher_data = st.session_state.teacher_data
    teacher_id = teacher_data['teacher_id']

    col1, col2 = st.columns(
        [2, 1],
        vertical_alignment="center"
    )

    with col1:
        st.header("Manage Subjects")

    with col2:
        if st.button(
            "Create New Subject",
            width="stretch",
            type="primary",
            icon=":material/add:"
        ):
            create_subject_dialog(teacher_id)

    #list all subject that has been created

    subjects = get_teacher_subject(teacher_id)

    if subjects:

        for sub in subjects:

            stats = [
                ("👥", "Students", sub['total_students']),
                ("📚", "Classes", sub['total_classes']),
            ]

            def share_btn():
                if st.button(
                    f"Share Code: {sub['subject_name']}",
                    key=f"share_{sub['subject_code']}",
                    icon=":material/share:"
                ):
                    share_subject_dialog(
                        sub['subject_name'],
                        sub['subject_code']
                    )

            st.space()

            subject_card(
                name=sub['subject_name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=stats,
                footer_callback=share_btn
            )

    else:
        st.info("NO SUBJECTS FOUND. CREATE ONE ABOVE")


    
def teacher_tab_attendance_records():
    st.header("Check attendence Records")
    ATTENDANCE_THRESHOLD = 75

    teacher_id = st.session_state.teacher_data["teacher_id"]
    records = get_attendance_for_teacher(teacher_id)

    st.subheader("Attendance Records")

    if not records:
        st.info("No attendance records available yet.")
        return

    # -----------------------------------
    # Prepare attendance data
    # -----------------------------------

    data = []

    for record in records:

        timestamp = record.get("timestamps")
        subject = record.get("subjects") or {}
        student = record.get("students") or {}

        if not timestamp:
            continue

        session_time = pd.to_datetime(timestamp, errors="coerce")

        if pd.isna(session_time):
            continue

        # Group records by subject and timestamp to identify a session
        session_key = session_time.strftime("%Y-%m-%d %H:%M:%S")

        data.append({
            "Session": session_key,
            "Date & Time": session_time.strftime("%d %b %Y, %I:%M %p"),
            "Subject ID": record.get("subject_id"),
            "Subject": subject.get("subject_name", "Unknown"),
            "Subject Code": subject.get("subject_code", "N/A"),
            "Student ID": record.get("student_id"),
            "Student Name": student.get("name", "Unknown"),
            "Present": bool(record.get("ispresent", False))
        })

    df = pd.DataFrame(data)

    if df.empty:
        st.warning("No valid attendance records found.")
        return

    # -----------------------------------
    # Remove duplicate student records
    # for the same subject and session
    # -----------------------------------

    df = df.drop_duplicates(
        subset=["Subject ID", "Session", "Student ID"],
        keep="last"
    )

    # -----------------------------------
    # Session-wise summary
    # -----------------------------------

    summary = (
        df.groupby(
            ["Subject ID", "Session", "Date & Time", "Subject", "Subject Code"],
            dropna=False
        )
        .agg(
            Present_Count=("Present", "sum"),
            Total_Count=("Student ID", "nunique")
        )
        .reset_index()
    )

    summary["Absent_Count"] = (
        summary["Total_Count"] - summary["Present_Count"]
    )

    summary["Attendance Stats"] = (
        summary["Present_Count"].astype(str)
        + " / "
        + summary["Total_Count"].astype(str)
    )

    summary = summary.sort_values(
        by="Session",
        ascending=False
    )

    # -----------------------------------
    # Student-wise attendance percentage
    # -----------------------------------

    student_summary = (
        df.groupby(
            ["Subject ID", "Subject", "Subject Code",
             "Student ID", "Student Name"],
            dropna=False
        )
        .agg(
            Classes_Attended=("Present", "sum"),
            Classes_Recorded=("Session", "nunique")
        )
        .reset_index()
    )

    student_summary["Attendance %"] = (
        student_summary["Classes_Attended"]
        / student_summary["Classes_Recorded"].replace(0, pd.NA)
        * 100
    ).round(2)

    student_summary["Status"] = student_summary[
        "Attendance %"
    ].apply(
        lambda percentage:
            "Below 75%" if percentage < ATTENDANCE_THRESHOLD
            else "Eligible"
    )

    # -----------------------------------
    # Dashboard metrics
    # -----------------------------------

    total_sessions = len(summary)
    total_students = df["Student ID"].nunique()
    total_present = int(df["Present"].sum())
    total_records = len(df)

    overall_percentage = (
        total_present / total_records * 100
        if total_records else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sessions", total_sessions)
    col2.metric("Students", total_students)
    col3.metric("Present Records", total_present)
    col4.metric("Overall Attendance", f"{overall_percentage:.1f}%")

    st.divider()

    # -----------------------------------
    # Session-wise records
    # -----------------------------------

    st.subheader("Session-wise Attendance")

    display_summary = summary[
        [
            "Date & Time",
            "Subject",
            "Subject Code",
            "Present_Count",
            "Absent_Count",
            "Total_Count",
            "Attendance Stats"
        ]
    ].rename(columns={
        "Present_Count": "Present",
        "Absent_Count": "Absent",
        "Total_Count": "Total Students"
    })

    st.dataframe(
        display_summary,
        hide_index=True,
        width="stretch"
    )

    # -----------------------------------
    # Student-wise attendance
    # -----------------------------------

    st.divider()
    st.subheader("Student Attendance Percentage")

    low_attendance = student_summary[
        student_summary["Attendance %"] < ATTENDANCE_THRESHOLD
    ]

    if not low_attendance.empty:
        st.warning(
            f"{len(low_attendance)} student-subject records are below "
            f"the {ATTENDANCE_THRESHOLD}% attendance threshold."
        )
    else:
        st.success("All student-subject records meet the 75% threshold.")

    st.dataframe(
        student_summary[
            [
                "Student Name",
                "Student ID",
                "Subject",
                "Subject Code",
                "Classes_Attended",
                "Classes_Recorded",
                "Attendance %",
                "Status"
            ]
        ].rename(columns={
            "Classes_Attended": "Classes Attended",
            "Classes_Recorded": "Total Classes"
        }),
        hide_index=True,
        width="stretch"
    )

    # -----------------------------------
    # Export CSV and Excel
    # -----------------------------------

    st.divider()
    st.subheader("Export Attendance Records")

    export_df = student_summary[
        [
            "Student Name",
            "Student ID",
            "Subject",
            "Subject Code",
            "Classes_Attended",
            "Classes_Recorded",
            "Attendance %",
            "Status"
        ]
    ].rename(columns={
        "Classes_Attended": "Classes Attended",
        "Classes_Recorded": "Total Classes"
    })

    col1, col2 = st.columns(2)

    with col1:
        csv_data = export_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name="attendance_records.csv",
            mime="text/csv",
            width="stretch"
        )

    with col2:
        import io

        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:
            display_summary.to_excel(
                writer,
                sheet_name="Session Summary",
                index=False
            )

            export_df.to_excel(
                writer,
                sheet_name="Student Attendance",
                index=False
            )

        st.download_button(
            "Download Excel",
            data=excel_buffer.getvalue(),
            file_name="attendance_records.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch"
        )
