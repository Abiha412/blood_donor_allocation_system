"""
COMPUTATIONAL THINKING PROJECT: Emergency Blood Donor Allocation System
Team: Baqar & Abiha
Version: Standard City-Based System (With .txt Saving & Admin Login)
"""

# =====================================================================
# PHASE 1: GETTING THE INFORMATION (INPUT)
# =====================================================================


def sanitize_blood_text(blood_str):  # " a+ " or "b-"

    if not isinstance(blood_str, str):   #Checks if the input is string, and prevents crashing if not
        return "Error: input must be a string"

    cleaned = blood_str.strip().upper() # remove extra spaces.
    if cleaned == "":              # strip changes empty input " " to "".
        return "Error: string cannot be empty"

    valid_groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    if cleaned not in valid_groups:   # ensure the input is a valide blood group.
        return "Error: Wrong input"

    return cleaned # "A+" or "B+" # cleaned blood string 


def validate_phone_number(phone_no): # Input is donor's phone number.
    
    if not isinstance(phone_no, str): # Check str to prevent the program to crash. 
        return False
    phone_no = phone_no.strip()   # Strip for cleaning extra spaces.
    if len(phone_no) != 11:
        return False
    if not phone_no.isdigit(): # Here we check if it is a digit.
        return False
    if not phone_no.startswith("03"): # Check for a valid pakistani number.
        return False
    return True


def validate_cnic(cnic_str):      #allows dashes like xxxxx-xxxxxxx-x
    
    if not isinstance(cnic_str, str):
        return False
    clean_cnic = cnic_str.strip().replace("-", "")
    if len(clean_cnic) != 13 or not clean_cnic.isdigit(): # If not valid length or is not all digits then give error
        return False
    return True


# =====================================================================
# PHASE 2: CHECKING HEALTH RULES (FILTERING)
# =====================================================================


def check_health_bounds(age, weight):  # input as donor's age and weight.

    if not isinstance(age, (int, float)) or not isinstance(weight, (int, float)): # Allow float so weight could be in float.
        return "Error: Input must be a number."
    if not (18 <= age <= 60):     # checks for age limit 
        return "Rejected: Age must be between 18-60."
    if weight < 50: # checks for weight limit.
        return "Rejected: Weight must be 50kg or more."
    return True  # If donor is both underage and underweight, so underage is operated first (considering ethics).


def check_donation_gap(gender, days_passed): # If donor has recently donated blood, enforce iron-recovery timelines
    
    if not isinstance(gender, str):
        return "Error: Input must be a string."

    g = gender.strip().lower()
    if g not in ["male", "female"]:         # Checks for valid genders.
        return "Error: Invalid gender flag specified"

    if not isinstance(days_passed, (int, float)) or days_passed < 0: # Checks if it is a valid number.
        return "Error: Days passed must be a positive integer"
                                             # Different for males and females
    if g == "male" and days_passed < 90:
        return "Rejected: Male donors require a 90-day gap"
    if g == "female" and days_passed < 120:
        return "Rejected: Female donors require a 120-day gap"

    return True


def check_blood_compatibility(donor_type, patient_type): # Every blood group has a specific set of blood groups from which it can take blood from, or give blood to.

    compatibility_matrix = {
        "O-": {"O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"},
        "O+": {"O+", "A+", "B+", "AB+"},                         # We used dictionaries, as it is a better alternative to nested conditionals.
        "A-": {"A-", "A+", "AB-", "AB+"},
        "A+": {"A+", "AB+"},
        "B-": {"B-", "B+", "AB-", "AB+"},
        "B+": {"B+", "AB+"},
        "AB-": {"AB-", "AB+"},
        "AB+": {"AB+"},
    }

    if not isinstance(donor_type, str) or not isinstance(patient_type, str):
        return "Error: Invalid blood group token"

    donor_blood_Clr = sanitize_blood_text(donor_type)
    patient_blood_Clr = sanitize_blood_text(patient_type) # Call function which cleans the input 
                                                          # and return "Error..." if invalid
    if donor_blood_Clr.startswith("Error") or patient_blood_Clr.startswith("Error"):
        return "Error: Invalid blood group token"
    return patient_blood_Clr in compatibility_matrix[donor_blood_Clr]  # Returns True or False
    

def log_exclusion_diagnostics(log_dict, donor_id, reason_str):   # reason_str is from health_res(weight or age) or gap_res(gap of days)

    log_dict[donor_id] = reason_str # Saves rejected donors in a dictionary with a reason.
    return log_dict


# =====================================================================
# PHASE 3: POINTS & SORTING (RANKING)
# =====================================================================

def calculate_priority_score(donor_profile, patient_demand):  # Gives every eligible donor a score for the "best match"
    
    score = 0

    if donor_profile["group"] == patient_demand["group"]: # if exact blood type
        score += 3
    elif (check_blood_compatibility(donor_profile["group"], patient_demand["group"])is True): # if compatible
        score += 1

    if donor_profile["city"] == patient_demand["city"]: # if same city in ("Karachi", "Hyderabad", "Sukkur", "Multan", "Lahore")
        score += 2
        if patient_demand["urgent"]:
            score += 1

    score += donor_profile["extra_days"] // 30  # +1 for every 30 extra recovery days beyond the required gap
    return score


def custom_nested_sort(candidates_list):  # Sorts the donors on the basis of thier score, with cnic.
    
    n = len(candidates_list)   # Donors list 2D [[cnic_1, score_1],[...]]
    for i in range(n):         # i = 0,1,2,... n-1
        for j in range(0, n - 1):      # j = 0,1,... n-2 # n-2 cuz we use "j + 1" for indexing 
            if candidates_list[j][1] < candidates_list[j + 1][1]:  # Compare Scores , and add smaller as we need descending order.
                temp = candidates_list[j] # We store in temp
                candidates_list[j] = candidates_list[j + 1] # Basically swaps the low scorer with high scorer
                candidates_list[j + 1] = temp 
    return candidates_list   # List in descending order


# =====================================================================
# PHASE 4: GIVING THE BLOOD & MOVING CITIES
# =====================================================================


def allocate_units_queue(sorted_candidates, bags_needed, output): # Picks the top ranked donor.
    
    if bags_needed == 0:            # BC#1: if no more bags are required by the patient.
        return [output, bags_needed]
    if sorted_candidates == []:     # BC#2: if no more donors are available.
        return [output, bags_needed]

    output.append(sorted_candidates[0])  # Append in Output list
    return allocate_units_queue(sorted_candidates[1:], bags_needed - 1, output)

        # If demand for bags_needed is not fulfilled from that city, we expand to other cities.

def recursive_regional_search(patient_group, bags_needed, city_list, city_index, donor_db):  #donor_db: Donor data base {...}
    
    if bags_needed <= 0 or city_index >= len(city_list): #if bags_needed <= 0 (demand is met) 
        return []                                        # or no more cities are left

    current_city = city_list[city_index]    # Checks every donor in current_city(name of city bieng searched)
    print("Scanning " + current_city + "...")

    found_here = []   # list of eligible donors in current city
    for d in donor_db:             # d = single donor dictionary 
        if d["city"] == current_city:    # Check if donor has same city
            if check_health_bounds(d["age"], d["weight"]) is True:
                if check_donation_gap(d["gender"], d["days_passed"]) is True:
                    if (check_blood_compatibility(d["group"], patient_group)is True):
                        found_here.append([d["name"], d["group"], d["phone"], d["cnic"]])

    taken = found_here[:bags_needed]      # Taking as many donors as number of bags needed
    still_needed = bags_needed - len(taken)    # check if we still need more

    if still_needed > 0:
        print("Found " + str(len(taken)) + " donor(s). Moving to next city...")
    else:
        print("Found " + str(len(taken)) + " donor(s). Demand satisfied.")

    return taken + recursive_regional_search(patient_group, still_needed, city_list, city_index + 1, donor_db)


def print_allocation_report(final_team): # prints donors in a tablen    # 2D list
    
    print(f"\n{'NAME':<14}{'BLOOD':<8}{'PHONE':<14}{'CNIC':<16}")
    print("-" * 52)
    for each_list in final_team:    
        name = each_list[0]
        blood = each_list[1]
        number = each_list[2]
        cnic = each_list[3]
        print(f"{name:<14}{blood:<8}{number:<14}{cnic:<16}") #widths
    print("-" * 52)


# =====================================================================
# PHASE 5: SAVING & LOADING DATA + ADMIN LOGIN
# =====================================================================


def save_donors(donor_db): # Save donors to donors.txt
    
    file = open("donors.txt", "w")  # w means write
    for d in donor_db:
        line = d["name"] + "," + d["cnic"] + "," + d["phone"] + ","
        line = line + d["group"] + "," + str(d["age"]) + ","
        line = line + str(d["weight"]) + "," + d["gender"] + ","
        line = line + str(d["days_passed"]) + "," + d["city"]
        file.write(line + "\n")
    file.close()


def load_donors():

    donors = []
    try:
        file = open("donors.txt", "r") #r mean read
    except FileNotFoundError:
        return donors

    for line in file:
        parts = line.strip().split(",") # list of 9 strings
        if len(parts) == 9:
            donor = {
                "name": parts[0],
                "cnic": parts[1],
                "phone": parts[2],
                "group": parts[3],
                "age": int(parts[4]),
                "weight": int(parts[5]),
                "gender": parts[6],
                "days_passed": int(parts[7]),
                "city": parts[8],
            }
            donors.append(donor)
    file.close()
    return donors


def save_rejections(rejection_log): # {cnic:reason},
    #Saves the rejection log in rejections.txt.
    file = open("rejections.txt", "w")
    for cnic in rejection_log: 
        file.write(cnic + "," + rejection_log[cnic] + "\n")
    file.close()


def load_rejections():
    
    log = {}
    try:
        file = open("rejections.txt", "r")
    except FileNotFoundError:
        return log

    for line in file:
        parts = line.strip().split(",", 1)
        if len(parts) == 2:
            log[parts[0]] = parts[1]
    file.close()
    return log


def admin_login(donor_db, rejection_log): # admin can acess all registered donors and rejections

    password = input("Enter Admin Password: ").strip()
    if password != "admin123":
        print("Access Denied: Incorrect Password.")
        return

    while True:
        print("\n--- ADMIN PANEL ---")
        print("1. View All Registered Donors")
        print("2. View Rejection Log")
        print("3. Back to Main Menu")
        choice = input("Choose (1-3): ").strip()

        if choice == "1":
            header = (
                f"\n{'NAME':<12}{'CNIC':<15}{'PHONE':<13}"
                f"{'BLOOD':<7}{'CITY':<11}{'STATUS':<10}")
            print(header)
            print("-" * 68)
            for d in donor_db:
                gap_ok = check_donation_gap(d["gender"], d["days_passed"])
                status = "Eligible" if gap_ok is True else "Recovery"
                row = (
                    f"{d['name']:<12}{d['cnic']:<15}{d['phone']:<13}"
                    f"{d['group']:<7}{d['city']:<11}{status:<10}"
                )
                print(row)
            print("-" * 68)
            print("Total Donors: " + str(len(donor_db)))

        elif choice == "2":
            print("\n--- REJECTION LOG (BY CNIC) ---")
            if len(rejection_log) == 0:
                print("No rejections recorded.")
            else:
                for cnic_key, reason in rejection_log.items():
                    print(cnic_key + " : " + reason)

        elif choice == "3":
            break
        else:
            print("Invalid choice. Enter 1, 2, or 3.")


# =====================================================================
# TERMINAL MENU (CONNECTING EVERYTHING TOGETHER)
# =====================================================================


def main():
    
    city_network = ["Karachi", "Hyderabad", "Sukkur", "Multan", "Lahore"]

    donor_db = load_donors()    # All donors dict from donors.txt
    if len(donor_db) == 0:
        donor_db = [
            {
                "name": "Ali", "cnic": "4210111111111",
                "phone": "03001112222", "group": "O-", "age": 26,
                "weight": 72, "gender": "Male", "days_passed": 120,
                "city": "Karachi"
            },
            {
                "name": "Sara", "cnic": "4220122222222",
                "phone": "03213334444", "group": "A+", "age": 24,
                "weight": 56, "gender": "Female", "days_passed": 150,
                "city": "Karachi"
            },
            {
                "name": "Zainab", "cnic": "4130133333333",
                "phone": "03457778888", "group": "O-", "age": 29,
                "weight": 58, "gender": "Female", "days_passed": 180,
                "city": "Hyderabad"
            },
            {
                "name": "Usman", "cnic": "4550444444444",
                "phone": "03129990000", "group": "B+", "age": 34,
                "weight": 80, "gender": "Male", "days_passed": 95,
                "city": "Sukkur"
            }
        ]
        save_donors(donor_db)

    rejection_log = load_rejections()   # Dict of rejected from rejected.txt

    while True:
        print("\n=== EMERGENCY BLOOD DONOR SYSTEM ===")
        print("1. Register a New Donor")
        print("2. Request Blood for a Patient")
        print("3. Admin Login (All Donors & Rejection Log)")
        print("4. Exit")

        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            while True:
                name = input("Donor Name: ").strip()
                if name != "":
                    break
                print("Error: Name cannot be empty.")

            while True:
                cnic_in = input("Donor CNIC (13 digits): ").strip()
                if not validate_cnic(cnic_in):
                    print("Error: CNIC must be 13 digits. Please re-enter.")
                    continue
                clean_cnic = cnic_in.strip().replace("-", "")
                already_exists = False     # Flag to check if cnic is already in donor_db.
                for d in donor_db:
                    if d["cnic"] == clean_cnic:
                        already_exists = True
                if already_exists:
                    print("Error: This CNIC is already registered.")
                    continue
                break

            while True:
                phone = input("Mobile Number (03xxxxxxxxx): ").strip()
                if validate_phone_number(phone):
                    break
                print("Error: Phone must be 11 digits and start with 03.")

            while True:
                group = sanitize_blood_text(input("Blood Group (e.g. A+): "))
                if not group.startswith("Error"):
                    break
                print(group + ". Please re-enter.")

            while True:
                try:
                    age = int(input("Age (years): ").strip())
                    weight = int(input("Weight (kg): ").strip())
                    break
                except ValueError:
                    print("Error: Age and weight must be whole numbers.")

            health_res = check_health_bounds(age, weight)
            if health_res is not True:
                print(health_res)
                log_exclusion_diagnostics(rejection_log, clean_cnic, health_res)
                save_rejections(rejection_log)
                continue

            while True:
                gender = input("Gender (Male/Female): ").strip()
                if gender.lower() in ["male", "female"]:
                    break
                print("Error: Please enter Male or Female.")

            while True:
                donated_before = input(
                    "Have you ever donated blood before? (yes/no): ").strip().lower()

                if donated_before == "no":
                    days = 180  # Never donated, safely eligible
                    break

                elif donated_before == "yes":
                    over_six_months = input("Was it more than 6 months ago? (yes/no): ").strip().lower()

                    if over_six_months == "yes":
                        days = 180  # 6 months (~180 days) exceeds 90/120 gaps
                        break
                    elif over_six_months == "no":
                        while True:
                            try:
                                days = int(input("How many days ago did you donate?: ").strip())
                                if days >= 0:
                                    break
                                print("Error: Days cannot be negative.")
                            except ValueError:
                                print("Error: Enter a valid number.")
                        break
                    else:
                        print("Error: Please answer 'yes' or 'no'.")
                else:
                    print("Error: Please answer 'yes' or 'no'.")

                
            gap_res = check_donation_gap(gender, days)
            if gap_res is not True:
                print(gap_res)
                log_exclusion_diagnostics(rejection_log, clean_cnic, gap_res)
                save_rejections(rejection_log)
                continue

            while True:
                city = input("City (Karachi/Hyderabad/Sukkur/Multan/Lahore): ").strip().capitalize()
                if city in city_network:
                    break
                print("Error: Choose a city from the list.")

            donor_db.append({
                "name": name, "cnic": clean_cnic, "phone": phone,
                "group": group, "age": age, "weight": weight,
                "gender": gender.capitalize(), "days_passed": days,
                "city": city})
            save_donors(donor_db)
            print("Donor registered successfully!")

        elif choice == "2":
            while True:
                p_group = sanitize_blood_text(input("Patient Blood Group: "))
                if not p_group.startswith("Error"):
                    break
                print(p_group + ". Please re-enter.")

            while True:
                p_city = input(
                    "Patient City (Karachi/Hyderabad/Sukkur/Multan/Lahore): "
                ).strip().capitalize()
                if p_city in city_network:
                    break
                print("Error: Choose a valid city from the list.")

            urgent_in = input(
                "Is this an emergency? (yes/no): "
            ).strip().lower()
            is_urgent = (urgent_in == "yes")

            while True:
                try:
                    bags = int(input("How many blood bags needed?: ").strip())
                    if bags > 0:
                        break
                    print("Error: Bags must be at least 1.")
                except ValueError:
                    print("Error: Enter a whole number for bags.")

            patient_req = {"group": p_group, "city": p_city, "urgent": is_urgent}

            scored_list = []
            profiles_map = {}

            for d in donor_db:
                if d["city"] != p_city:
                    continue
                if check_health_bounds(d["age"], d["weight"]) is not True:
                    continue
                if (check_donation_gap(d["gender"], d["days_passed"])
                    is not True):
                    continue
                if check_blood_compatibility(d["group"], p_group) is not True:
                    continue

                min_gap = 90 if d["gender"] == "Male" else 120
                profile = {
                    "group": d["group"],
                    "city": d["city"],
                    "extra_days": d["days_passed"] - min_gap
                }
                pts = calculate_priority_score(profile, patient_req)
                scored_list.append([d["cnic"], pts])
                profiles_map[d["cnic"]] = [
                    d["name"], d["group"], d["phone"], d["cnic"]
                ]

            custom_nested_sort(scored_list)
            chosen_pairs, bags_left = allocate_units_queue(
                scored_list, bags, []
            )

            final_donors = []
            for pair in chosen_pairs:
                final_donors.append(profiles_map[pair[0]])

            if bags_left > 0:
                print(f"\nExpanding search starting from {p_city}...")
                start_index = city_network.index(p_city) + 1
                extra = recursive_regional_search(p_group, bags_left, city_network, start_index, donor_db)
                for item in extra:
                    if item not in final_donors:
                        final_donors.append(item)

            if len(final_donors) == 0:
                print("No eligible donors found.")
            else:
                print(f"\nAllocated Donors for {p_city}:")
                print_allocation_report(final_donors)

                for selected in final_donors:
                    for d in donor_db:
                        if d["cnic"] == selected[3]:
                            d["days_passed"] = 0
                save_donors(donor_db)

        elif choice == "3":
            admin_login(donor_db, rejection_log)

        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Please choose 1, 2, 3, or 4.")

if __name__ == "__main__":
    main()
