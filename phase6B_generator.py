import json
import random

# ================= LOAD DATA =================
def load(file):
    with open(file) as f:
        return json.load(f)

phase1 = load("phase1.json")
capacity_data = load("faculty_capacity6A.json")

# ================= BASIC =================
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
periods = phase1["periods"]

year_structure = phase1["year_structure"]
subject_rules = capacity_data["subject_rules"]
faculty_capacity = capacity_data["faculty_capacity"]

# ================= FACULTY PICK =================
def get_faculty(subject, year):

    year = str(year)

    if subject not in faculty_capacity:
        return ""

    if year not in faculty_capacity[subject]:
        return ""

    faculty_list = faculty_capacity[subject][year]

    if not faculty_list:
        return ""

    return random.choice(faculty_list)["faculty"]


# ================= GENERATE =================
timetable = {}

for year, sections in year_structure.items():

    y = int(year.replace("Year", ""))

    timetable[year] = {}

    for sec in sections:

        timetable[year][sec] = {}

        for day in days:

            timetable[year][sec][day] = []

            daily_count = {}

            for p in range(periods):

                # ================= SUBJECT ASSIGN =================
                available = []

                for sub, rule in subject_rules.items():

                    daily = daily_count.get(sub, 0)

                    if daily < rule["daily_limit"]:
                        available.append(sub)

                if not available:
                    timetable[year][sec][day].append("FREE")
                    continue

                sub = random.choice(available)
                daily_count[sub] = daily_count.get(sub, 0) + 1

                faculty = get_faculty(sub, y)

                timetable[year][sec][day].append(f"{sub} ({faculty})")


# ================= SAVE =================
with open("timetable6B.json", "w") as f:
    json.dump(timetable, f, indent=4)

print("✅ Timetable Generated Successfully (NO TRAINING)")