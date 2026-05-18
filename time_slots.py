import random
from datetime import datetime, timedelta
import hashlib

print("=== SMART B.TECH TIMETABLE ERP SYSTEM ===")

college = input("Enter Institution Name: ")
address = input("Enter Institution Address: ")

admin_pass = input("Create Admin Password: ")
admin_hash = hashlib.sha256(admin_pass.encode()).hexdigest()

print("\nB.Tech Years: 1,2,3,4")
year_choice = input("Generate for (all / specific): ")

if year_choice == "all":
    years = ["1st Year", "2nd Year", "3rd Year", "4th Year"]
else:
    years = [y.strip()+" Year" for y in input("Enter years (1,3): ").split(",")]

sat = input("Is Saturday working? (yes/no): ").lower()
days = ["Monday","Tuesday","Wednesday","Thursday","Friday"]
if sat=="yes":
    days.append("Saturday")

start_time = datetime.strptime(input("Start Time (HH:MM AM/PM): "), "%I:%M %p")
period_mins = int(input("Period duration: "))
periods = int(input("Periods per day: "))
lunch_time = datetime.strptime(input("Lunch time (HH:MM AM/PM): "), "%I:%M %p")
lunch_dur = int(input("Lunch duration: "))

faculty_ids = {}
fid = 1

def get_fid(name):
    global fid
    if name not in faculty_ids:
        faculty_ids[name] = f"F{fid:03d}"
        fid+=1
    return faculty_ids[name]

erp = {}

for year in years:
    print(f"\n=== {year} CONFIG ===")

    role = input("Role (HOD/Principal/Other): ")
    if role=="Other":
        role = input("Enter role name: ")
    role_name = input(f"Enter {role} name: ")

    sec_count = int(input("Number of sections: "))
    sections = [f"{year}-SEC-{i+1}" for i in range(sec_count)]

    core = input("Core subjects: ").split(",")
    core_full = {s:input(f"Full name for {s}: ") for s in core}

    general = input("General subjects (or blank): ").split(",")
    general = [g for g in general if g]
    general_full = {s:input(f"Full name for {s}: ") for s in general}
    gen_per_week = int(input("General classes per week: ")) if general else 0

    priority = input("Priority subjects (comma): ").split(",")

    labs = input("Lab subjects: ").split(",")
    lab_full = {s:input(f"Full name for {s}: ") for s in labs}
    lab_len = int(input("Lab duration (periods): "))

    training = input("Is training? (yes/no): ").lower()
    train_info=None
    if training=="yes":
        tname = input("Training name: ")
        ttype = input("Type (full/morning/afternoon): ")
        tdays = input("Days: ").split(",")
        train_info={"name":tname,"type":ttype,"days":tdays}

    faculty = {}
    for s in core+general:
        f = input(f"Faculty for {s}: ")
        faculty[s]=f
        get_fid(f)

    lab_faculty={}
    for l in labs:
        same = input(f"Same faculty for {l} lab? (yes/no): ")
        if same=="yes":
            lab_faculty[l]=faculty.get(l,"NA")
        else:
            f = input(f"Faculty for {l} lab: ")
            lab_faculty[l]=f
            get_fid(f)

    erp[year]={
        "role":role,
        "role_name":role_name,
        "sections":sections,
        "core":core,
        "core_full":core_full,
        "general":general,
        "general_full":general_full,
        "gen_week":gen_per_week,
        "priority":priority,
        "labs":labs,
        "lab_full":lab_full,
        "lab_len":lab_len,
        "faculty":faculty,
        "lab_faculty":lab_faculty,
        "training":train_info
    }

print("\n=== FACULTY IDS ===")
for k,v in faculty_ids.items():
    print(v,"->",k)

print("\nLogin:")
print("1. Admin")
print("2. Faculty")
login = input("Choice: ")

def generate():
    tables={}
    for year,data in erp.items():
        for sec in data["sections"]:
            table=[]
            gen_count={g:0 for g in data["general"]}
            lab_days=random.sample(days,len(data["labs"])) if data["labs"] else []

            for day in days:
                table.append({"type":"DAY","day":day})
                current=start_time
                p=1

                if day in lab_days:
                    lab=data["labs"][lab_days.index(day)]
                    end=current+timedelta(minutes=period_mins*data["lab_len"])
                    table.append({"type":"LAB","text":f"Class {p}-{p+data['lab_len']-1} | {data['lab_full'][lab]} | ({data['lab_faculty'][lab]}) | {current.strftime('%I:%M %p')} - {end.strftime('%I:%M %p')}"})
                    current=end
                    p+=data["lab_len"]

                order=data["priority"]+data["core"]
                idx=0

                while p<=periods:
                    if current<lunch_time<current+timedelta(minutes=period_mins):
                        table.append({"type":"LUNCH"})
                        current+=timedelta(minutes=lunch_dur)
                        continue

                    sub=None
                    for g in data["general"]:
                        if gen_count[g]<data["gen_week"]:
                            sub=g
                            gen_count[g]+=1
                            break
                    if not sub:
                        sub=order[idx%len(order)]
                        idx+=1

                    end=current+timedelta(minutes=period_mins)
                    table.append({"type":"CLASS","text":f"Class {p} | {data['core_full'].get(sub,data['general_full'].get(sub))} | ({data['faculty'][sub]}) | {current.strftime('%I:%M %p')} - {end.strftime('%I:%M %p')}"})
                    current=end
                    p+=1

                if data["training"] and day in data["training"]["days"]:
                    table.append({"type":"TRAIN","text":f"*** TRAINING: {data['training']['name']} ({data['training']['type'].upper()}) ***"})

            tables[sec]=table
    return tables

tables=generate()

if login=="1":
    pwd=input("Admin password: ")
    if hashlib.sha256(pwd.encode()).hexdigest()!=admin_hash:
        print("Wrong password")
    else:
        print(f"\n{college}\n{address}")
        for year,data in erp.items():
            print(f"\n{year} | {data['role']} - {data['role_name']}")
        for sec,tab in tables.items():
            print(f"\n===== {sec} =====")
            for e in tab:
                if e["type"]=="DAY": print("\n---",e["day"],"---")
                elif e["type"]=="LUNCH": print("----- LUNCH BREAK -----")
                else: print(e["text"])

else:
    fid=input("Enter Faculty ID: ")
    print(f"\n{college}\n{address}")
    found=False
    for sec,tab in tables.items():
        for e in tab:
            if "text" in e:
                for name,idv in faculty_ids.items():
                    if idv==fid and name in e["text"]:
                        if not found:
                            print("\n--- YOUR CLASSES ---")
                            found=True
                        print(sec,"|",e["text"])
    if not found:
        print("No classes found")
