# =========================================
# PHASE 6A : SUBJECT + FACULTY CAPACITY ENGINE (FINAL)
# Saves to JSON
# =========================================

import json

print("\n=== PHASE 6A : SUBJECT + FACULTY CAPACITY ENGINE ===\n")

faculty_capacity = {}
subject_rules = {}
sections = {}
years = []

# -------------------------
# YEARS INPUT
# -------------------------

years_input = input("Enter Years (example: 1,2,3,4): ")
years = [int(y.strip()) for y in years_input.split(",")]

# -------------------------
# SECTIONS INPUT
# -------------------------

for year in years:
    sec_input = input(f"Enter section names for Year {year} (comma separated): ")
    sections[year] = [s.strip() for s in sec_input.split(",")]

# -------------------------
# SUBJECT INPUT
# -------------------------

subjects_input = input("\nEnter THEORY subjects (comma separated): ")
subjects = [s.strip().upper() for s in subjects_input.split(",")]

# -------------------------
# SUBJECT RULES INPUT
# -------------------------

print("\n=== SUBJECT RULE SETUP ===")

for subject in subjects:

    print(f"\nSubject: {subject}")

    weekly_limit = int(input("Total classes per week: "))

    daily_limit = int(input("Max classes per day: "))

    max_double_days = int(input("Max double-class days per week: "))

    subject_rules[subject] = {
        "weekly_limit": weekly_limit,
        "daily_limit": daily_limit,
        "max_double_days": max_double_days
    }

# -------------------------
# FACULTY CAPACITY INPUT
# -------------------------

print("\n=== FACULTY CAPACITY SETUP ===")

for subject in subjects:

    faculty_capacity[subject] = {}

    num_faculty = int(input(f"\nHow many faculties teach {subject}? "))

    for i in range(num_faculty):

        faculty_name = input(f"Faculty {i+1} name: ")

        for year in years:

            teaches = input(f"Does {faculty_name} teach {subject} in Year {year}? (yes/no): ").lower()

            if teaches == "yes":

                count = int(input(f"How many sections handled in Year {year}? "))

                if year not in faculty_capacity[subject]:
                    faculty_capacity[subject][year] = []

                faculty_capacity[subject][year].append({
                    "faculty": faculty_name,
                    "sections": count
                })

# -------------------------
# SAVE JSON
# -------------------------

data = {
    "years": years,
    "sections": sections,
    "subject_rules": subject_rules,
    "faculty_capacity": faculty_capacity
}

with open("faculty_capacity6A.json", "w") as file:
    json.dump(data, file, indent=4)

print("\n✅ Phase-6A complete. Data saved to faculty_capacity6A.json")
