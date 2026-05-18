# ==========================================================
# PHASE 2 : SUBJECT MASTER CONFIGURATION (UI VERSION)
# Logic SAME — only converted for Streamlit
# ==========================================================

import streamlit as st
import json

def run_subject_engine(data):

    st.subheader("📘 Phase 2: Subject Master Setup")

    # ------------------------------------------------
    # CORE SUBJECTS
    # ------------------------------------------------
    st.markdown("### 🔹 Core Subjects")

    core_count = st.number_input("Enter number of CORE subjects", min_value=1, step=1)

    core_subjects = []

    for i in range(core_count):
        sub = st.text_input(f"Core Subject {i+1}", key=f"core_{i}")

        if sub:
            sub = sub.strip().upper()
            if sub not in core_subjects:
                core_subjects.append(sub)

    # ------------------------------------------------
    # GENERAL SUBJECTS
    # ------------------------------------------------
    st.markdown("### 🔹 General Subjects")

    gen_count = st.number_input("Enter number of GENERAL subjects", min_value=1, step=1)

    general_subjects = []
    general_limits = {}
    general_faculty = {}
    general_year_map = {}

    for i in range(gen_count):

        st.markdown(f"#### General Subject {i+1}")

        sub = st.text_input(f"Name", key=f"gen_name_{i}")

        year_input = st.text_input(
            f"Years (ex: 1 or 1,2)", key=f"gen_year_{i}"
        )

        faculty = st.text_input(
            f"Faculty name", key=f"gen_faculty_{i}"
        )

        limit = st.number_input(
            f"Weekly limit", min_value=1, step=1, key=f"gen_limit_{i}"
        )

        if sub:
            sub = sub.strip().upper()

            try:
                years = [int(y.strip()) for y in year_input.split(",") if y.strip()]
            except:
                years = []

            general_subjects.append(sub)
            general_year_map[sub] = years
            general_faculty[sub] = faculty.lower()
            general_limits[sub] = limit

    # ------------------------------------------------
    # HEAVY SUBJECT LIMIT
    # ------------------------------------------------
    st.markdown("### 🔹 Heavy Subject Daily Limit")

    heavy_subjects = {}

    for sub in core_subjects:

        limit = st.number_input(
            f"Max periods per day for {sub}",
            min_value=1,
            step=1,
            key=f"heavy_{sub}"
        )

        heavy_subjects[sub] = limit

    # ------------------------------------------------
    # SAVE BUTTON
    # ------------------------------------------------
    if st.button("💾 Save Phase 2 Data"):

        result = {
            "core_subjects": core_subjects,
            "general_subjects": general_subjects,
            "general_year_map": general_year_map,
            "general_limits": general_limits,
            "general_faculty": general_faculty,
            "heavy_subjects": heavy_subjects
        }

        # Save JSON
        with open("subjects_config2.json", "w") as f:
            json.dump(result, f, indent=4)

        st.success("✅ Phase 2 configuration saved")

        # Return for next phase
        return result

    return None