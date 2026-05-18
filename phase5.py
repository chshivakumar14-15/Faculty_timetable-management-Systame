# ==========================================================
# PHASE 5 : ACTIVITY & TRAINING MASTER SETUP
# ==========================================================

import json

print("\n=== PHASE 5 : ACTIVITY & TRAINING MASTER SETUP ===\n")

# ------------------------------------------------
# YEARS
# ------------------------------------------------

years_input = input("Enter Years available (ex: 1,2): ")
years = [int(y.strip()) for y in years_input.split(",")]

# ------------------------------------------------
# ACTIVITIES
# ------------------------------------------------

activities = {}

print("\n=== ACTIVITY SETUP ===")

activity_count = int(input("How many activity types? (ex: 3 for Library/Sports/Mentoring): "))

for i in range(activity_count):

    name = input(f"\nEnter Activity {i+1} Name: ").strip().upper()

    faculty = input(f"Faculty name for {name}: ").strip().lower()

    weekly_limit = int(input(f"How many times per week for {name}? "))

    activities[name] = {
        "faculty": faculty,
        "weekly_limit": weekly_limit
    }

# ------------------------------------------------
# ACTIVITY MERGE OPTION
# ------------------------------------------------

print("\n=== ACTIVITY MERGE OPTION ===")

print("If some activities can share the same class period.")
print("Example: LIBRARY,MENTORING")
print("Press ENTER if no merge needed.\n")

merge_list = []

while True:

    merge_input = input("Enter activities to merge: ").strip().upper()

    if merge_input == "":
        break

    merge = [x.strip() for x in merge_input.split(",")]

    merge_list.append(merge)

    more = input("Add another merge group? (yes/no): ").lower()

    if more != "yes":
        break

# ------------------------------------------------
# TRAINING
# ------------------------------------------------

print("\n=== TRAINING SETUP ===")

training_enabled = input("Is training available? (yes/no): ").lower()

training_details = []

if training_enabled == "yes":

    training_count = int(input("How many training schedules? "))

    for i in range(training_count):

        print(f"\nTraining {i+1}")

        year = int(input("Training for which Year? "))

        day = input("Training on which day? (ex: Monday): ").capitalize()

        t_type = input("Full day or Half day? (full/half): ").lower()

        training_data = {
            "year": year,
            "day": day,
            "type": t_type
        }

        if t_type == "half":

            half_type = input("Morning or Afternoon? ").lower()

            training_data["half"] = half_type

        training_details.append(training_data)

# ------------------------------------------------
# SAVE JSON
# ------------------------------------------------

data = {

    "years": years,

    "activities": activities,

    "merge_allowed": merge_list,

    "training": {
        "enabled": training_enabled == "yes",
        "details": training_details
    }

}

with open("activity_master5.json", "w") as f:
    json.dump(data, f, indent=4)

print("\n✅ Phase-5 Activity Master saved to activity_master5.json")