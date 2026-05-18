# ============================================================
# PHASE 4 : LAB INFRASTRUCTURE ENGINE (AUTO LAB PULL)
# Connected with:
#   Phase-3 → faculty_master3.json
# ============================================================

import json

print("\n=== PHASE 4 : LAB INFRASTRUCTURE SETUP ===\n")

lab_infrastructure = {}
section_strength = {}

# ------------------------------------------------
# LOAD LABS FROM PHASE-3
# ------------------------------------------------
try:
    with open("faculty_master3.json", "r") as f:
        data3 = json.load(f)
except:
    print("❌ faculty_master3.json not found. Run Phase-3 first.")
    exit()

lab_faculty = data3.get("lab_faculty", {})

if not lab_faculty:
    print("❌ No labs found in Phase-3.")
    exit()

print("Available Lab Subjects (Auto Loaded from Phase-3):")
for lab in lab_faculty:
    print("•", lab)

# ------------------------------------------------
# YEARS INPUT
# ------------------------------------------------
years_input = input("\nEnter Years (ex: 1,2): ")
years = [int(y.strip()) for y in years_input.split(",")]

# ------------------------------------------------
# SECTION STRENGTH INPUT
# ------------------------------------------------
for year in years:

    sections_input = input(f"\nEnter section names for Year {year} (comma separated): ")
    sections = [s.strip() for s in sections_input.split(",")]

    for sec in sections:

        while True:
            try:
                strength = int(input(f"Enter total students in (YEAR-{year}) {sec}: "))
                break
            except:
                print("❌ Enter valid number")

        section_strength[f"(YEAR-{year}) {sec}"] = strength

# ------------------------------------------------
# LAB INFRASTRUCTURE SETUP
# ------------------------------------------------
for lab in lab_faculty:

    print(f"\n--- Infrastructure Setup for {lab} ---")

    # Year Mapping
    year_map_input = input(
        f"Which years does {lab} lab belong to? (ex: 1 or 1,2): "
    )
    lab_years = [int(y.strip()) for y in year_map_input.split(",")]

    # Room Count
    while True:
        try:
            room_count = int(input(f"How many rooms for {lab}? "))
            break
        except:
            print("❌ Enter valid number")

    rooms = []

    for i in range(room_count):

        room_no = input(f"Enter Room Number {i+1}: ").strip()

        while True:
            try:
                capacity = int(input(f"Enter Capacity of Room {room_no}: "))
                break
            except:
                print("❌ Enter valid number")

        rooms.append({
            "room_no": room_no,
            "capacity": capacity
        })

    full_section = input(
        "Can full section sit in one room? (yes/no): "
    ).lower()

    lab_infrastructure[lab] = {
        "years": lab_years,
        "rooms": rooms,
        "full_section": full_section
    }

# ------------------------------------------------
# SAVE JSON
# ------------------------------------------------
data = {
    "section_strength": section_strength,
    "lab_infrastructure": lab_infrastructure
}

with open("lab_infrastructure4.json", "w") as f:
    json.dump(data, f, indent=4)

print("\n✅ Lab Infrastructure saved successfully to lab_infrastructure4.json")