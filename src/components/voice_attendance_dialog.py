
import streamlit as st
import pandas as pd

from datetime import datetime

from src.database.config import supabase
from src.pipelines.voice_recognition import process_bulk_audio
from src.components.attendance_dialog_results import show_attendance_results


@st.dialog("Voice Attendance")
def voice_attendance_dialog(select_subject_id):

    # Initialize session state
    if "voice_attendance_results" not in st.session_state:
        st.session_state.voice_attendance_results = None

    st.write(
        "Record audio of students saying 'I am present'. "
        "SnapClass will identify registered students."
    )

    # Audio recording
    audio_data = st.audio_input("Record classroom audio")

    if st.button(
        "Analyse Audio",
        type="primary",
        width="stretch"
    ):

        # Validate recording
        if audio_data is None:
            st.warning("Please record classroom audio first.")
            return

        with st.spinner("Processing the audio..."):

            try:
                # Fetch enrolled students
                enrolled_res = (
                    supabase.table("subject_students")
                    .select("*, students(*)")
                    .eq("subject_id", select_subject_id)
                    .execute()
                )

                enrolled_students = enrolled_res.data or []

                if not enrolled_students:
                    st.warning("No students enrolled in this course.")
                    return

                # Prepare voice candidates
                candidate_dict = {
                    node["students"]["student_id"]:
                    node["students"]["voice_login"]
                    for node in enrolled_students
                    if node.get("students")
                    and node["students"].get("voice_login")
                }

                if not candidate_dict:
                    st.error(
                        "No enrolled students have registered voice profiles."
                    )
                    return

                # Get audio bytes
                audio_bytes = audio_data.getvalue()

                if not audio_bytes:
                    st.warning("The audio recording is empty.")
                    return

                # Run voice recognition
                detected_scores = process_bulk_audio(
                    audio_bytes,
                    candidate_dict
                )

                results = []
                attendance_records = []

                current_timestamp = datetime.now().strftime(
                    "%Y-%m-%dT%H:%M:%S"
                )

                # Prepare attendance report
                for node in enrolled_students:

                    student = node.get("students")

                    if not student:
                        continue

                    student_id = student["student_id"]

                    scores = detected_scores.get(
                        student_id, 0.0
                    )

                    is_present = scores > 0

                    results.append({
                        "Name": student["name"],
                        "ID": student_id,
                        "Source": (
                            f"{scores:.2f}"
                            if is_present else "-"
                        ),
                        "Status": (
                            "✅ Present"
                            if is_present
                            else "❌ Absent"
                        )
                    })

                    attendance_records.append({
                        "student_id": student_id,
                        "subject_id": select_subject_id,
                        "timestamps": current_timestamp,
                        "ispresent": bool(is_present)
                    })

                # Store report for confirmation
                st.session_state.voice_attendance_results = (
                    pd.DataFrame(results),
                    attendance_records
                )

                st.rerun()

            except Exception as e:

                print(f"Voice attendance error: {e}")

                st.error(
                    "Unable to process voice attendance. "
                    "Please try again."
                )

    # Display attendance review
    if st.session_state.voice_attendance_results is not None:

        st.divider()

        df_results, logs = (
            st.session_state.voice_attendance_results
        )

        show_attendance_results(df_results, logs)
