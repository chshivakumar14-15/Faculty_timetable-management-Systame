# ============================================================
# FINAL SMART ERP TIMETABLE (PHASE 6B - ULTIMATE FINAL)
# ============================================================

import json
from datetime import datetime, timedelta
from collections import defaultdict

print("\n=========== SMART ERP TIMETABLE SYSTEM ===========\n")

# ============================================================
# INPUT FUNCTIONS (CLEAN SENTENCES)
# ============================================================

def get_yes_no(msg):
    while True:
        val = input(msg).strip().lower()
        if val in ["yes", "no"]:
            return val
        print("Please enter 'yes' or 'no' only.")

def get_int(msg):
    while True:
        val = input(msg).strip()
        if val.isdigit():
            return int(val)
        print("Please enter a valid number.")

def get_time(msg):
    while True:
        val = input(msg).strip().upper()
        try:
            datetime.strptime(val, "%I:%M %p")
            return val
        except:
            print("Invalid format. Example: 09:10 AM")

# ============================================================
# LOAD JSON (SAFE)
# ============================================================

def load_json(file):
    try:
        with open(file) as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {file}: {e}")
        exit()

data6A = load_json("faculty_capacity6A.json")
data3  = load_json("faculty_master3.json")
data4  = load_json("lab_infrastructure4.json")
data5  = load_json("activity_master5.json")

# ============================================================
# DATA EXTRACTION
# ============================================================

years = data6A.get("years", [])
sections = data6A.get("sections", {})
subject_rules = data6A.get("subject_rules", {})
faculty_capacity = data6A.get("faculty_capacity", {})

faculty_db = data3.get("faculty_db", {})
lab_faculty = data3.get("lab_faculty", {})

lab_rooms = data4.get("lab_infrastructure", {})
activities = data5.get("activities", {})
training = data5.get("training", {})

# ============================================================
# USER INPUT
# ============================================================

print("=== BASIC SETTINGS ===")
sat = get_yes_no("Is Saturday a working day? (yes/no): ")
ppd = get_int("Enter total number of periods per day (e.g., 8): ")
lunch_after = get_int("After which period is the lunch break? (e.g., 4): ")

print("\n=== TIME SETTINGS ===")
start_time = get_time("Enter college start time (e.g., 09:10 AM): ")
period_duration = get_int("Enter duration of each period (minutes): ")
lunch_duration = get_int("Enter lunch break duration (minutes): ")

print("\n=== LAB CONFIGURATION ===")
lab_config = {}
for lab in lab_faculty:
    print(f"\nConfigure {lab} Lab:")
    s = get_int("  Enter number of sessions per week: ")
    c = get_int("  Enter number of continuous periods: ")
    lab_config[lab] = {"sessions": s, "continuous": c}

# ============================================================
# TIME SLOT GENERATION
# ============================================================

def parse(t): return datetime.strptime(t, "%I:%M %p")
def fmt(t): return t.strftime("%I:%M %p")
def add(t,m): return t + timedelta(minutes=m)

current = parse(start_time)
slots = []

for i in range(ppd):
    if i == lunch_after:
        current = add(current, lunch_duration)
    end = add(current, period_duration)
    slots.append((fmt(current), fmt(end)))
    current = end

# ============================================================
# INIT TIMETABLE
# ============================================================

days = ["Monday","Tuesday","Wednesday","Thursday","Friday"]
if sat == "yes":
    days.append("Saturday")

tt = {}
sub_count = defaultdict(lambda: defaultdict(int))
act_count = defaultdict(lambda: defaultdict(int))

for y in years:
    for sec in sections.get(str(y), []):
        name = f"(YEAR-{y}) {sec}"
        tt[name] = {d: [""] * ppd for d in days}

# ============================================================
# SAFE LAB FACULTY
# ============================================================

def get_lab_faculty(lab):
    info = lab_faculty.get(lab, {})
    main = faculty_db.get(info.get("main_faculty"), "Staff")
    asst = info.get("assistant_faculty")

    if asst and asst in faculty_db:
        return f"{main} + {faculty_db[asst]}"
    return main

# ============================================================
# LAB ALLOCATION
# ============================================================

for sec in tt:
    used_days = set()

    for lab in lab_config:

        sessions = lab_config[lab]["sessions"]
        c = lab_config[lab]["continuous"]

        for d in days:
            if sessions == 0:
                break
            if d in used_days:
                continue

            for i in range(ppd - c):

                if i <= lunch_after < i+c:
                    continue

                if all(tt[sec][d][j] == "" for j in range(i, i+c)):

                    faculty = get_lab_faculty(lab)
                    room = ", ".join([r.get("room_no","Lab") for r in lab_rooms.get(lab, {}).get("rooms", [])])

                    for j in range(i, i+c):
                        tt[sec][d][j] = f"{lab} LAB | {room} | {faculty}"

                    used_days.add(d)
                    sessions -= 1
                    break

# ============================================================
# TRAINING LOGIC (NOTE + TIMING)
# ============================================================

training_notes = defaultdict(dict)

if training.get("enabled"):
    for t in training.get("details", []):
        year = str(t.get("year"))
        day = t.get("day")

        for sec in sections.get(year, []):
            name = f"(YEAR-{year}) {sec}"

            if t.get("type") == "full":
                start = slots[0][0]
                end = slots[-1][1]
                training_notes[name][day] = f"FULL DAY TRAINING ({start} - {end})"

            elif t.get("type") == "half":
                if t.get("half") == "morning":
                    start = slots[0][0]
                    end = slots[lunch_after-1][1]
                    training_notes[name][day] = f"MORNING TRAINING ({start} - {end})"
                else:
                    start = slots[lunch_after+1][0]
                    end = slots[-1][1]
                    training_notes[name][day] = f"AFTERNOON TRAINING ({start} - {end})"

# ============================================================
# SUBJECT SELECTION (BALANCED)
# ============================================================

def pick_subject(sec, year):
    subjects = sorted(subject_rules.keys(),
                      key=lambda s: sub_count[sec][s])

    for s in subjects:
        if s in faculty_capacity and year in faculty_capacity[s]:
            fac = faculty_capacity[s][year][0].get("faculty","Staff")
            return f"{s} | {fac}", s
    return None, None

# ============================================================
# ACTIVITY SELECTION
# ============================================================

def pick_activity(sec):
    acts = sorted(activities.keys(),
                  key=lambda a: act_count[sec][a])

    for a in acts:
        if act_count[sec][a] < activities[a].get("weekly_limit",2):
            return f"{a} | {activities[a].get('faculty','Staff')}", a
    return None, None

# ============================================================
# MAIN ENGINE
# ============================================================

for sec in tt:
    year = sec.split("-")[1].split(")")[0]

    for d in days:
        subjects_today = 0

        for i in range(ppd):

            if i == lunch_after:
                tt[sec][d][i] = "LUNCH"
                continue

            if tt[sec][d][i] != "":
                continue

            if subjects_today < 4:
                val, sub = pick_subject(sec, year)
                if val:
                    tt[sec][d][i] = val
                    sub_count[sec][sub] += 1
                    subjects_today += 1
                    continue

            val, act = pick_activity(sec)
            if val:
                tt[sec][d][i] = val
                act_count[sec][act] += 1
                continue

            val, sub = pick_subject(sec, year)
            if val:
                tt[sec][d][i] = val
                sub_count[sec][sub] += 1
                continue

            tt[sec][d][i] = "FREE"

# ============================================================
# OUTPUT
# ============================================================

print("\n=========== FINAL TIMETABLE ===========\n")

for sec in tt:
    print(f"\n===== {sec} =====")

    for d in tt[sec]:
        print(f"\n--- {d} ---")

        for i, val in enumerate(tt[sec][d]):

            if val == "LUNCH":
                print("----- LUNCH BREAK -----")
            else:
                s,e = slots[i]
                print(f"{s} - {e} | {val}")

        if d in training_notes[sec]:
            print(f"\n👉 NOTE: {training_notes[sec][d]}")
import json

with open("timetable_output.json", "w") as f:
    json.dump(tt, f, indent=4)

print("\n✅ FINAL INTELLIGENT TIMETABLE GENERATED SUCCESSFULLY")