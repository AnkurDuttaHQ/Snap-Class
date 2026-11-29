import streamlit as st
import pandas as pd

from src.database.db import create_attendance

def show_attendance_results(df,logs):
    st.write("Please review attendance before confirming.")
    
    st.dataframe(
        df,
        hide_index=True,
        width="stretch"
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Discard", width="stretch"):
            st.session_state.voice_attendance_results = None
            st.session_state.attendance_images = None
            st.rerun()

    with col2:
        if st.button(
            "Confirm & Save",
            width="stretch",
            type="primary"
        ):
            try:
                create_attendance(logs)

                st.toast("Attendance successfully saved!")

                st.session_state.attendance_images = []
                st.session_state.voice_attendance_results = None
                st.rerun()

            except Exception as e:
                print(f"Attendance save error: {e}")

                st.error(
                    "Failed to save attendance. Please try again."
                )
    
@st.dialog("Attendance Reports",)
def attendance_result_dialog(df, logs):
    show_attendance_results(df,logs)

   