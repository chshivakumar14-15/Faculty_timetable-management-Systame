elif phase == "Phase 3 - Faculty":

    st.header("👨‍🏫 Faculty + Lab Setup (Auto-Save Fixed)")

    subject_data = load_json("subjects_config2.json")
    phase1_data = load_json("phase1.json")

    core_subjects = subject_data.get("core_subjects", [])
    year_structure = phase1_data.get("year_structure", {})

    if not core_subjects:
        st.error("❌ Complete Phase 2 first")
        st.stop()

    if not year_structure:
        st.error("❌ Complete Phase 1 (Years & Sections) first")
        st.stop()

    # ================= LOAD OLD DATA =================
    old = load_json("faculty_master3.json")

    faculty_db = old.get("faculty_db", {})
    subject_faculty = old.get("subject_faculty", {})
    lab_faculty = old.get("lab_faculty", {})

    # ================= ID SYSTEM =================
    def next_id():
        if faculty_db:
            nums = [int(x.replace("FAC", "")) for x in faculty_db.keys()]
            return f"FAC{max(nums)+1}"
        return "FAC1001"

    def get_id(name):
        for fid, fname in faculty_db.items():
            if fname.lower() == name.lower():
                return fid
        new = next_id()
        faculty_db[new] = name
        return new

    # =====================================================
    # SUBJECT FACULTY LOGIC (WITH DATA LOAD FIX)
    # =====================================================
   for sub in core_subjects:

    st.subheader(f"📘 {sub}")

    old_sub = subject_faculty.get(sub, {})

    # =========================
    # FIX 1: FORCE DEFAULT LOAD
    # =========================
    default_years = [f"Year{y}" for y in old_sub.get("years", [])]

    selected_years = st.multiselect(
        f"{sub} belongs to which years?",
        list(year_structure.keys()),
        default=default_years,   # ✅ IMPORTANT FIX
        key=f"year_{sub}"
    )

    total_sections = 0

    for y in selected_years:
        sections = year_structure.get(y, [])
        st.write(f"{y}: {sections}")
        total_sections += len(sections)

    st.info(f"Total Sections = {total_sections}")

    # =========================
    # FIX 2: LOAD OLD FACULTY
    # =========================
    old_fac = old_sub.get("faculty_distribution", [])

    fcount = st.number_input(
        f"{sub} Faculty Count",
        min_value=1,
        value=max(1, len(old_fac)),   # ✅ FIX
        key=f"fc_{sub}"
    )

    fac_list = []
    total_load = 0

    for i in range(fcount):

        old_name = ""
        old_load = 1

        if i < len(old_fac):
            fid = old_fac[i]["faculty_id"]
            old_name = faculty_db.get(fid, "")
            old_load = old_fac[i]["load"]

        name = st.text_input(
            f"{sub} Faculty {i+1}",
            value=old_name,   # ✅ FIX
            key=f"name_{sub}_{i}"
        )

        load = st.number_input(
            f"{sub} Load {i+1}",
            min_value=1,
            value=int(old_load),   # ✅ FIX
            key=f"load_{sub}_{i}"
        )

        total_load += load

        if name:
            fac_list.append({
                "faculty_id": get_id(name),
                "load": load
            })

    # =========================
    # SAVE STRUCTURE
    # =========================
    subject_faculty[sub] = {
        "years": [int(y.replace("Year", "")) for y in selected_years],
        "faculty_distribution": fac_list
    }

    # =====================================================
    # LAB MODULE (FULL FIX WITH DEFAULTS)
    # =====================================================
    st.subheader("🧪 Lab Setup")

    lab_input = st.text_input(
        "Enter Lab Subjects",
        value=",".join(lab_faculty.keys())
    )

    labs = [x.strip().upper() for x in lab_input.split(",") if x.strip()]

    for lab in labs:

        st.markdown(f"### 🔬 {lab}")

        old_lab = lab_faculty.get(lab, {})

        years = st.text_input(
            f"{lab} Years (1 or 1,2)",
            value=",".join(map(str, old_lab.get("years", []))),
            key=f"laby_{lab}"
        )

        main = st.text_input(
            f"{lab} Main Faculty",
            value=faculty_db.get(old_lab.get("main_faculty", ""), ""),
            key=f"labm_{lab}"
        )

        asst = st.text_input(
            f"{lab} Assistant Faculty",
            value=faculty_db.get(old_lab.get("assistant_faculty", ""), "") if old_lab.get("assistant_faculty") else "",
            key=f"laba_{lab}"
        )

        if main:
            lab_faculty[lab] = {
                "years": [int(x) for x in years.split(",") if x.strip().isdigit()],
                "main_faculty": get_id(main),
                "assistant_faculty": get_id(asst) if asst else None
            }

    # =====================================================
    # SAVE BUTTON (CRITICAL FIX)
    # =====================================================
    if st.button("💾 Save Phase 3"):

        save_json("faculty_master3.json", {
            "faculty_db": faculty_db,
            "subject_faculty": subject_faculty,
            "lab_faculty": lab_faculty
        })

        st.success("✅ Phase 3 saved successfully")

        # 🔥 IMPORTANT FIX (THIS SOLVES YOUR PROBLEM)
        st.session_state.clear()
        st.rerun()