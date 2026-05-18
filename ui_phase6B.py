import streamlit as st
import json
import os

st.set_page_config(layout="wide")
st.title("🎓 SMART ERP TIMETABLE SYSTEM")

# ================= COMMON =================
def load_json(file):
    if os.path.exists(file):
        with open(file) as f:
            return json.load(f)
    return {}

def save_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

# ================= SIDEBAR =================
phase = st.sidebar.radio(
    "Select Phase",
    [
        "Phase 1 - Input",
        "Phase 2 - Subjects",
        "Phase 3 - Faculty",
        "Phase 4 - Labs",
        "Phase 5 - Training",
        "Phase 6B - Final"
    ]
)

# =========================================================
# PHASE 1
# =========================================================
if phase == "Phase 1 - Input":

    st.header("📥 Basic Setup")

    data = load_json("phase1.json")

    periods = st.number_input("Periods per day", value=data.get("periods", 8))
    lunch = st.number_input("Lunch after period", value=data.get("lunch", 4))
    start_time = st.text_input("Start time", value=data.get("start_time", "09:10 AM"))
    duration = st.number_input("Period duration", value=data.get("duration", 50))
    lunch_duration = st.number_input("Lunch duration", value=data.get("lunch_duration", 40))

    st.subheader("🏫 Years & Sections")

    year_count = st.number_input("Number of Years", min_value=1, value=len(data.get("year_structure", {})) or 2)

    year_structure = {}

    for y in range(1, year_count + 1):

        st.markdown(f"### Year {y}")

        sec_count = st.number_input(
            f"Sections in Year {y}",
            min_value=1,
            value=len(data.get("year_structure", {}).get(f"Year{y}", [])) or 2,
            key=f"sec_count_{y}"
        )

        sections = []

        for i in range(sec_count):
            default = ""
            if f"Year{y}" in data.get("year_structure", {}):
                old = data["year_structure"][f"Year{y}"]
                if i < len(old):
                    default = old[i]

            name = st.text_input(
                f"Section {i+1} name",
                value=default,
                key=f"sec_{y}_{i}"
            )

            if name:
                sections.append(name.upper())

        year_structure[f"Year{y}"] = sections

    if st.button("💾 Save Phase 1"):
        save_json("phase1.json", {
            "periods": int(periods),
            "lunch": int(lunch),
            "start_time": start_time,
            "duration": int(duration),
            "lunch_duration": int(lunch_duration),
            "year_structure": year_structure
        })
        st.success("✅ Phase 1 saved")

# =========================================================
# PHASE 2
# =========================================================
elif phase == "Phase 2 - Subjects":

    st.header("📘 Subject Setup")

    saved = load_json("subjects_config2.json")

    core_saved = saved.get("core_subjects", [])
    general_saved = saved.get("general_subjects", [])
    heavy_saved = saved.get("heavy_subjects", {})
    general_limits_saved = saved.get("general_limits", {})
    general_year_saved = saved.get("general_year_map", {})
    general_faculty_saved = saved.get("general_faculty", {})

    # CORE
    st.subheader("Core Subjects")

    core_count = st.number_input("Number of Core Subjects", value=max(1, len(core_saved)))

    core_subjects = []
    for i in range(core_count):
        sub = st.text_input(f"Core Subject {i+1}", value=core_saved[i] if i < len(core_saved) else "", key=f"core_{i}")
        if sub:
            core_subjects.append(sub.upper())

    # GENERAL
    st.subheader("General Subjects")

    gen_count = st.number_input("Number of General Subjects", value=max(1, len(general_saved)))

    general_subjects = []
    general_year_map = {}
    general_faculty = {}
    general_limits = {}

    for i in range(gen_count):

        name = st.text_input(
            f"General Subject {i+1}",
            value=general_saved[i] if i < len(general_saved) else "",
            key=f"gname_{i}"
        )

        years = st.text_input(
            "Belongs to Years (1 or 1,2)",
            value=",".join(map(str, general_year_saved.get(name.upper(), []))) if name else "",
            key=f"gyear_{i}"
        )

        faculty = st.text_input(
            "Faculty Name",
            value=general_faculty_saved.get(name.upper(), "") if name else "",
            key=f"gfac_{i}"
        )

        limit = st.number_input(
            "Weekly Limit",
            value=int(general_limits_saved.get(name.upper(), 1)) if name else 1,
            key=f"glimit_{i}"
        )

        if name:
            name = name.upper()
            general_subjects.append(name)
            general_year_map[name] = [int(x) for x in years.split(",") if x.strip().isdigit()]
            general_faculty[name] = faculty
            general_limits[name] = int(limit)

    # HEAVY
    st.subheader("Heavy Subject Limits")

    heavy_subjects = {}
    for i, sub in enumerate(core_subjects):
        heavy_subjects[sub] = st.number_input(
            f"{sub} max/day",
            value=int(heavy_saved.get(sub, 1)),
            key=f"h_{i}"
        )

    if st.button("💾 Save Phase 2"):
        save_json("subjects_config2.json", {
            "core_subjects": core_subjects,
            "general_subjects": general_subjects,
            "general_year_map": general_year_map,
            "general_faculty": general_faculty,
            "general_limits": general_limits,
            "heavy_subjects": heavy_subjects
        })
        st.success("✅ Phase 2 saved")

# =========================================================
# PHASE 3 (FACULTY + LAB ✅ FINAL)
# =========================================================
elif phase == "Phase 3 - Faculty":

    st.header("👨‍🏫 Faculty + Lab Setup")

    subject_data = load_json("subjects_config2.json")
    phase1_data = load_json("phase1.json")

    core_subjects = subject_data.get("core_subjects", [])
    year_structure = phase1_data.get("year_structure", {})

    if not core_subjects:
        st.error("❌ Complete Phase 2 first")
        st.stop()

    if not year_structure:
        st.error("❌ Complete Phase 1 first")
        st.stop()

    old = load_json("faculty_master3.json")

    faculty_db = old.get("faculty_db", {})
    subject_faculty = old.get("subject_faculty", {})
    lab_faculty = old.get("lab_faculty", {})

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

    # ================= SUBJECT LOOP =================
    for sub in core_subjects:

        st.subheader(f"📘 {sub}")

        old_sub = subject_faculty.get(sub, {})

        default_years = [f"Year{y}" for y in old_sub.get("years", [])]

        selected_years = st.multiselect(
            f"{sub} belongs to which years?",
            list(year_structure.keys()),
            default=default_years,
            key=f"year_{sub}"
        )

        total_sections = 0

        for y in selected_years:
            sections = year_structure.get(y, [])
            st.write(f"{y}: {sections}")
            total_sections += len(sections)

        st.info(f"Total Sections = {total_sections}")

        old_fac = old_sub.get("faculty_distribution", [])

        fcount = st.number_input(
            f"{sub} Faculty Count",
            min_value=1,
            value=max(1, len(old_fac)),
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
                value=old_name,
                key=f"name_{sub}_{i}"
            )

            load = st.number_input(
                f"{sub} Load {i+1}",
                min_value=1,
                value=int(old_load),
                key=f"load_{sub}_{i}"
            )

            total_load += load

            if name:
                fac_list.append({
                    "faculty_id": get_id(name),
                    "load": load
                })

        subject_faculty[sub] = {
            "years": [int(y.replace("Year", "")) for y in selected_years],
            "faculty_distribution": fac_list
        }

    # ================= LAB MODULE (CORRECT PLACE) =================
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
            f"{lab} Years",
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

    # ================= SAVE =================
    if st.button("💾 Save Phase 3"):

        save_json("faculty_master3.json", {
            "faculty_db": faculty_db,
            "subject_faculty": subject_faculty,
            "lab_faculty": lab_faculty
        })

        st.success("✅ Saved successfully")

        st.rerun()
# =========================================================
# PHASE 4 - LAB INFRASTRUCTURE (STREAMLIT VERSION)
# =========================================================
elif phase == "Phase 4 - Labs":

    st.header("🏢 Lab Infrastructure Setup")

    # LOAD PHASE 3 DATA
    data3 = load_json("faculty_master3.json")
    phase1_data = load_json("phase1.json")

    lab_faculty = data3.get("lab_faculty", {})
    year_structure = phase1_data.get("year_structure", {})

    if not lab_faculty:
        st.error("❌ No labs found. Complete Phase 3 first.")
        st.stop()

    if not year_structure:
        st.error("❌ Complete Phase 1 (Years & Sections) first.")
        st.stop()

    old = load_json("lab_infrastructure4.json")

    section_strength = old.get("section_strength", {})
    lab_infrastructure = old.get("lab_infrastructure", {})

    # ------------------------------------------------
    # SHOW LABS (AUTO)
    # ------------------------------------------------
    st.subheader("🧪 Available Labs (Auto Loaded)")

    for lab in lab_faculty:
        st.write(f"• {lab}")

    # ------------------------------------------------
    # SECTION STRENGTH INPUT
    # ------------------------------------------------
    st.subheader("👨‍🎓 Section Strength Setup")

    updated_section_strength = {}

    for year, sections in year_structure.items():

        st.markdown(f"### {year}")

        for sec in sections:

            key = f"({year}) {sec}"

            strength = st.number_input(
                f"Students in {key}",
                min_value=1,
                value=int(section_strength.get(key, 60)),
                key=f"strength_{year}_{sec}"
            )

            updated_section_strength[key] = strength

    # ------------------------------------------------
    # LAB INFRASTRUCTURE
    # ------------------------------------------------
    st.subheader("🏫 Lab Room Setup")

    updated_lab_infra = {}

    for lab in lab_faculty:

        st.markdown(f"## 🔬 {lab}")

        old_lab = lab_infrastructure.get(lab, {})

        # YEARS
        years_input = st.text_input(
            f"{lab} → Which years? (1 or 1,2)",
            value=",".join(map(str, old_lab.get("years", []))),
            key=f"lab_year_{lab}"
        )

        lab_years = [int(x) for x in years_input.split(",") if x.strip().isdigit()]

        # ROOM COUNT
        room_count = st.number_input(
            f"{lab} → Number of rooms",
            min_value=1,
            value=len(old_lab.get("rooms", [])) or 1,
            key=f"room_count_{lab}"
        )

        rooms = []

        for i in range(room_count):

            old_rooms = old_lab.get("rooms", [])

            default_room = ""
            default_cap = 30

            if i < len(old_rooms):
                default_room = old_rooms[i].get("room_no", "")
                default_cap = old_rooms[i].get("capacity", 30)

            room_no = st.text_input(
                f"Room {i+1} Number",
                value=default_room,
                key=f"room_no_{lab}_{i}"
            )

            capacity = st.number_input(
                f"Room {i+1} Capacity",
                min_value=1,
                value=int(default_cap),
                key=f"room_cap_{lab}_{i}"
            )

            if room_no:
                rooms.append({
                    "room_no": room_no,
                    "capacity": capacity
                })

        # FULL SECTION OPTION
        full_section = st.selectbox(
            f"{lab} → Can full section sit in one room?",
            ["yes", "no"],
            index=0 if old_lab.get("full_section", "yes") == "yes" else 1,
            key=f"full_{lab}"
        )

        updated_lab_infra[lab] = {
            "years": lab_years,
            "rooms": rooms,
            "full_section": full_section
        }

    # ------------------------------------------------
    # SAVE
    # ------------------------------------------------
    if st.button("💾 Save Phase 4"):

        save_json("lab_infrastructure4.json", {
            "section_strength": updated_section_strength,
            "lab_infrastructure": updated_lab_infra
        })

        st.success("✅ Phase 4 saved successfully")

    # ------------------------------------------------
    # SUMMARY (CLEAN VIEW)
    # ------------------------------------------------
    if old:

        st.subheader("📊 Saved Infrastructure Summary")

        st.markdown("### Section Strength")
        for k, v in old.get("section_strength", {}).items():
            st.write(f"{k} → {v} students")

        st.markdown("### Lab Infrastructure")

        for lab, val in old.get("lab_infrastructure", {}).items():

            st.markdown(f"#### {lab}")

            st.write(f"Years: {val.get('years')}")
            st.write(f"Full Section: {val.get('full_section')}")

            for r in val.get("rooms", []):
                st.write(f"Room {r['room_no']} → Capacity {r['capacity']}")
elif phase == "Phase 5 - Training":

    st.header("🎯 Activity & Training Setup")

    # LOAD OLD DATA
    old = load_json("activity_master5.json")

    old_years = old.get("years", [])
    old_activities = old.get("activities", {})
    old_merge = old.get("merge_allowed", [])
    old_training = old.get("training", {})

    # ------------------------------------------------
    # YEARS
    # ------------------------------------------------
    st.subheader("📅 Years")

    years_input = st.text_input(
        "Enter Years (example: 1,2)",
        value=",".join(map(str, old_years))
    )

    years = [int(y.strip()) for y in years_input.split(",") if y.strip().isdigit()]

    # ------------------------------------------------
    # ACTIVITIES
    # ------------------------------------------------
    st.subheader("🏃 Activities")

    activity_count = st.number_input(
        "How many activity types?",
        min_value=1,
        value=max(1, len(old_activities))
    )

    activities = {}

    old_keys = list(old_activities.keys())

    for i in range(activity_count):

        old_name = old_keys[i] if i < len(old_keys) else ""
        old_data = old_activities.get(old_name, {})

        name = st.text_input(f"Activity {i+1} Name", value=old_name, key=f"act_name_{i}")

        faculty = st.text_input(
            "Faculty",
            value=old_data.get("faculty", ""),
            key=f"act_fac_{i}"
        )

        weekly_limit = st.number_input(
            "Weekly Limit",
            min_value=1,
            value=int(old_data.get("weekly_limit", 1)),
            key=f"act_limit_{i}"
        )

        if name:
            activities[name.upper()] = {
                "faculty": faculty,
                "weekly_limit": int(weekly_limit)
            }

    # ------------------------------------------------
    # MERGE OPTION
    # ------------------------------------------------
    st.subheader("🔀 Activity Merge")

    st.info("Example: LIBRARY,MENTORING")

    merge_input = st.text_area(
        "Enter merge groups (one per line)",
        value="\n".join([",".join(m) for m in old_merge])
    )

    merge_list = []

    for line in merge_input.split("\n"):
        if line.strip():
            merge_list.append([x.strip().upper() for x in line.split(",")])

    # ------------------------------------------------
    # TRAINING
    # ------------------------------------------------
    st.subheader("🎓 Training")

    training_enabled = st.selectbox(
        "Is training available?",
        ["yes", "no"],
        index=0 if old_training.get("enabled") else 1
    )

    training_details = []

    if training_enabled == "yes":

        old_details = old_training.get("details", [])

        training_count = st.number_input(
            "Number of training schedules",
            min_value=1,
            value=max(1, len(old_details))
        )

        for i in range(training_count):

            old_t = old_details[i] if i < len(old_details) else {}

            st.markdown(f"### Training {i+1}")

            year = st.number_input(
                "Year",
                min_value=1,
                value=int(old_t.get("year", 1)),
                key=f"t_year_{i}"
            )

            day = st.text_input(
                "Day",
                value=old_t.get("day", ""),
                key=f"t_day_{i}"
            )

            t_type = st.selectbox(
                "Type",
                ["full", "half"],
                index=0 if old_t.get("type") == "full" else 1,
                key=f"t_type_{i}"
            )

            data = {
                "year": year,
                "day": day,
                "type": t_type
            }

            if t_type == "half":
                half = st.selectbox(
                    "Morning / Afternoon",
                    ["morning", "afternoon"],
                    index=0 if old_t.get("half") == "morning" else 1,
                    key=f"t_half_{i}"
                )
                data["half"] = half

            training_details.append(data)

    # ------------------------------------------------
    # SAVE
    # ------------------------------------------------
    if st.button("💾 Save Phase 5"):

        save_json("activity_master5.json", {

            "years": years,

            "activities": activities,

            "merge_allowed": merge_list,

            "training": {
                "enabled": training_enabled == "yes",
                "details": training_details
            }

        })

        st.success("✅ Phase 5 saved successfully")

        st.rerun()

    # ------------------------------------------------
    # SUMMARY
    # ------------------------------------------------
    if old:

        st.subheader("📊 Saved Summary")

        st.write("Years:", old.get("years"))

        st.write("Activities:")
        for k, v in old.get("activities", {}).items():
            st.write(f"{k} → {v['faculty']} ({v['weekly_limit']}/week)")

        st.write("Merge Groups:", old.get("merge_allowed"))

        st.write("Training:", old.get("training"))
elif phase == "Phase 5 - Training":

    st.header("🎯 Activity & Training Setup")

    old = load_json("activity_master5.json")

    old_years = old.get("years", [])
    old_activities = old.get("activities", {})
    old_merge = old.get("merge_allowed", [])
    old_training = old.get("training", {})

    # ---------------- YEARS ----------------
    st.subheader("📅 Years")

    years_input = st.text_input(
        "Enter Years (1,2)",
        value=",".join(map(str, old_years))
    )

    years = [int(y.strip()) for y in years_input.split(",") if y.strip().isdigit()]

    # ---------------- ACTIVITIES ----------------
    st.subheader("🏃 Activities")

    activity_count = st.number_input(
        "Number of activities",
        min_value=1,
        value=max(1, len(old_activities))
    )

    activities = {}
    old_keys = list(old_activities.keys())

    for i in range(activity_count):

        old_name = old_keys[i] if i < len(old_keys) else ""
        old_data = old_activities.get(old_name, {})

        name = st.text_input(f"Activity {i+1}", value=old_name, key=f"a_{i}")

        faculty = st.text_input(
            "Faculty",
            value=old_data.get("faculty", ""),
            key=f"af_{i}"
        )

        limit = st.number_input(
            "Weekly Limit",
            min_value=1,
            value=int(old_data.get("weekly_limit", 1)),
            key=f"al_{i}"
        )

        if name:
            activities[name.upper()] = {
                "faculty": faculty,
                "weekly_limit": int(limit)
            }

    # ---------------- MERGE ----------------
    st.subheader("🔀 Merge Groups")

    merge_input = st.text_area(
        "One group per line (ex: LIBRARY,SPORTS)",
        value="\n".join([",".join(m) for m in old_merge])
    )

    merge_list = []

    for line in merge_input.split("\n"):
        if line.strip():
            merge_list.append([x.strip().upper() for x in line.split(",")])

    # ---------------- TRAINING ----------------
    st.subheader("🎓 Training")

    enabled = st.selectbox(
        "Training available?",
        ["yes", "no"],
        index=0 if old_training.get("enabled") else 1
    )

    training_details = []

    if enabled == "yes":

        old_details = old_training.get("details", [])

        count = st.number_input(
            "Training count",
            min_value=1,
            value=max(1, len(old_details))
        )

        for i in range(count):

            old_t = old_details[i] if i < len(old_details) else {}

            st.markdown(f"### Training {i+1}")

            year = st.number_input(
                "Year",
                min_value=1,
                value=int(old_t.get("year", 1)),
                key=f"ty_{i}"
            )

            day = st.text_input(
                "Day",
                value=old_t.get("day", ""),
                key=f"td_{i}"
            )

            ttype = st.selectbox(
                "Type",
                ["full", "half"],
                index=0 if old_t.get("type") == "full" else 1,
                key=f"tt_{i}"
            )

            data = {
                "year": year,
                "day": day,
                "type": ttype
            }

            if ttype == "half":
                half = st.selectbox(
                    "Morning / Afternoon",
                    ["morning", "afternoon"],
                    index=0 if old_t.get("half") == "morning" else 1,
                    key=f"th_{i}"
                )
                data["half"] = half

            training_details.append(data)

    # ---------------- SAVE ----------------
    if st.button("💾 Save Phase 5"):

        save_json("activity_master5.json", {
            "years": years,
            "activities": activities,
            "merge_allowed": merge_list,
            "training": {
                "enabled": enabled == "yes",
                "details": training_details
            }
        })

        st.success("✅ Saved successfully")

        st.rerun()

    # ---------------- CLEAN SUMMARY ----------------
    if old:

        st.subheader("📊 Summary")

        # Years
        st.markdown("### 📅 Years")
        st.write(", ".join(map(str, old.get("years", []))))

        # Activities
        st.markdown("### 🏃 Activities")
        for name, data in old.get("activities", {}).items():
            st.write(f"{name} → {data['faculty']} ({data['weekly_limit']}/week)")

        # Merge
        st.markdown("### 🔀 Merge Groups")
        for i, group in enumerate(old.get("merge_allowed", []), 1):
            st.write(f"Group {i}: {', '.join(group)}")

        # Training
        st.markdown("### 🎓 Training")

        training = old.get("training", {})

        if training.get("enabled"):
            for t in training.get("details", []):
                text = f"Year {t['year']} → {t['day']} ({t['type']})"
                if t.get("type") == "half":
                    text += f" [{t.get('half')}]"
                st.write(text)
        else:
            st.info("No Training Configured")


# =========================================================
# FUTURE
# =========================================================

# =========================================================
# PHASE 6B - FINAL TIMETABLE VIEW + EDIT
# =========================================================
elif phase == "Phase 6B - Final":

    st.header("📊 Generated Timetable")

    tt = load_json("timetable6B.json")
    phase1 = load_json("phase1.json")
    capacity = load_json("faculty_capacity6A.json")

    # SAFETY CHECK
    if not tt:
        st.error("❌ No timetable found. Run Phase6B Generator first.")
        st.stop()

    if not phase1:
        st.error("❌ Phase 1 data missing")
        st.stop()

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    periods = phase1.get("periods", 7)

    # ================= SELECT =================
    year = st.selectbox("Select Year", list(tt.keys()))
    section = st.selectbox("Select Section", list(tt[year].keys()))

    st.markdown(f"### 📘 {year} - {section}")

    # ================= TABLE HEADER =================
    header = st.columns(periods + 1)
    header[0].write("Day")

    for i in range(periods):
        header[i+1].write(f"P{i+1}")

    # ================= TABLE BODY =================
    for day in days:

        row = st.columns(periods + 1)
        row[0].write(day)

        for p in range(periods):

            val = tt[year][section][day][p]

            # ================= FREE SLOT EDIT =================
            if val == "FREE":

                options = ["FREE"] + list(capacity.get("subject_rules", {}).keys())

                new_val = row[p+1].selectbox(
                    "Edit",
                    options,
                    key=f"{year}_{section}_{day}_{p}"
                )

                tt[year][section][day][p] = new_val

            else:
                row[p+1].write(val)

    # ================= SAVE =================
    if st.button("💾 Save Changes"):
        save_json("timetable6B.json", tt)
        st.success("✅ Timetable Updated")

    # ================= FACULTY DISPLAY =================
    st.markdown("## 👨‍🏫 Faculty Allocation")

    faculty_data = capacity.get("faculty_capacity", {})

    if faculty_data:
        for sub, years in faculty_data.items():

            st.markdown(f"### {sub}")

            for y, facs in years.items():
                for f in facs:
                    st.write(f"Year {y} → {f['faculty']} ({f['sections']} sections)")
    else:
        st.warning("No faculty data available")