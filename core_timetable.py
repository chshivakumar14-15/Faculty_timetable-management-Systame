# ==========================================
# PHASE 1 : TIME CONFIG ENGINE (FINAL FIX)
# ==========================================

import json
from datetime import datetime


def validate_time_format(time_str):
    try:
        datetime.strptime(time_str, "%I:%M %p")
        return True
    except:
        return False


def run_time_config(data):
    """
    data = {
        "saturday_working": "yes/no",
        "start_time": "09:10 AM",
        "period_duration": 50,
        "periods_per_day": 8,
        "lunch_time": "01:00 PM",
        "lunch_duration": 40
    }
    """

    print("=== Running Phase 1: Time Config Engine ===")

    # 🔹 Extract data
    sat = data.get("saturday_working", "yes")
    start_time = data.get("start_time")
    period_minutes = data.get("period_duration")
    periods_per_day = data.get("periods_per_day")
    lunch_time = data.get("lunch_time")
    lunch_duration = data.get("lunch_duration")

    # 🔹 Validation
    if not validate_time_format(start_time):
        raise ValueError("Invalid start time format. Use HH:MM AM/PM")

    if not validate_time_format(lunch_time):
        raise ValueError("Invalid lunch time format. Use HH:MM AM/PM")

    if period_minutes <= 0 or periods_per_day <= 0:
        raise ValueError("Period values must be positive")

    # 🔹 Prepare JSON
    time_config = {
        "saturday_working": sat,
        "start_time": start_time,
        "period_duration": period_minutes,
        "periods_per_day": periods_per_day,
        "lunch_time": lunch_time,
        "lunch_duration": lunch_duration
    }

    # 🔹 Save JSON
    with open("time_config1.json", "w") as file:
        json.dump(time_config, file, indent=4)

    print("✅ Time configuration saved")

    return time_config


# 🔹 OPTIONAL TEST (you can remove later)
if __name__ == "__main__":
    sample = {
        "saturday_working": "yes",
        "start_time": "09:10 AM",
        "period_duration": 50,
        "periods_per_day": 8,
        "lunch_time": "01:00 PM",
        "lunch_duration": 40
    }

    result = run_time_config(sample)
    print(result)