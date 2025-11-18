import time
import pandas as pd
import string as stg
import random as ran
from datetime import datetime
import os
import re

# Constant charges relevant to train booking
RESERVATION_FEE = 150
SUPERFAST_CHARGE = 100
CONVENIENCE_CHARGE = 50
GATHERING_CHARGE = 20
CONSTANT_CHARGES = RESERVATION_FEE + SUPERFAST_CHARGE + CONVENIENCE_CHARGE + GATHERING_CHARGE

# Train list (Carriers and Codes)
train = {
    'Shatabdi Express': "SBD",
    'Rajdhani Express': "RJD",
    'Duronto Express': "DRN",
    'Gatimaan Express': "GTM",
    'Vande Bharat Express': 'VBE',
    'Falaknuma Express': 'FKN',
    'Coromandel Express': 'CRM'
}

train_code = list(train.values())
train_name = list(train.keys())

# Mapping for berth positions
BERTH_POSITIONS = ["Lower Berth", "Middle Berth", "Upper Berth", "Side Lower", "Side Upper"]
COACH_LETTERS = ['A', 'B', 'S', 'H', 'PC'] # AC, Sleeper, General, First AC, Pantry Car (for generation)

# Loading animation
def loading():
    """Displays a simple loading animation."""
    a = '='
    for i in range(5):
        a += '='
        print(f'\r{a}', end='')
        # Reduced sleep time for faster animation
        time.sleep(0.3)
    print('\r Done ')

# Passenger details
def details():
    """Collects and validates passenger general details."""
    print("\n========== General Details ==========\n")
    while True:
        name = input("Passenger's first name: ").strip()
        if name:
            break
        print("First name cannot be empty!")

    while True:
        sr_name = input("Enter last name: ").strip()
        if sr_name:
            break
        print("Last name cannot be empty!")
        
    full_name = name + ' ' + sr_name

    while True:
        phone = input("Enter number: ")
        if len(phone) == 10 and phone.isdigit():
            phone = int(phone)
            break
        print("Invalid number, try again.")

    sex = input("Enter Sex (male/female): ").lower()
    if sex not in ['male', 'female']:
        sex = 'Not mentioned'

    return {"Name": full_name.title(), "Phone": phone, "Sex": sex.title()}

# Journey details
def location_details():
    """Collects journey locations and randomly selects a train."""
    print("\n========== Location Details ==========\n")
    while True:
        place_from = input("Ticket From Station: ").strip()
        place_to = input("Ticket To Station: ").strip()
        if place_from and place_to and place_from.lower() != place_to.lower():
            break
        print("Required data missing or 'From' and 'To' locations are the same!")

    train_select = ran.choice(train_name)
    return {"From": place_from.upper(), "To": place_to.upper(), "Train Name": train_select.title()}

# Seat/Berth generator
def seat():
    """Generates a random Coach and Berth number typical for a train."""
    # 1. Generate Coach (e.g., A1, B3, S5)
    coach_letter = ran.choice(COACH_LETTERS)
    coach_number = ran.randint(1, 10)
    coach = f"{coach_letter}{coach_number}"

    # 2. Generate Berth Number (e.g., 1 to 72)
    berth_no = ran.randint(1, 72)

    # 3. Assign Berth Position based on standard numbering sequence
    position_index = (berth_no - 1) % 8
    if position_index in [0, 3]: # 1, 4 (Standard 8-berth bay)
        berth_type = "Lower Berth"
    elif position_index in [1, 4]: # 2, 5
        berth_type = "Middle Berth"
    elif position_index in [2, 5]: # 3, 6
        berth_type = "Upper Berth"
    elif position_index == 6: # 7
        berth_type = "Side Lower"
    elif position_index == 7: # 8
        berth_type = "Side Upper"
    else:
        berth_type = ran.choice(BERTH_POSITIONS) # Fallback

    return {"Coach": coach, "Berth Number": berth_no, "Berth Type": berth_type}

# Class & pricing
def typeclass():
    """Handles class selection and calculates base fare and tax."""
    env = {
        "1": "Sleeper (SL)",
        "2": "3rd AC (3A)",
        "3": "2nd AC (2A)",
        "4": "1st AC (1A)"
    }

    price_margin = {
        "Sleeper (SL)": 800,
        "3rd AC (3A)": 1800,
        "2nd AC (2A)": 3000,
        "1st AC (1A)": 5500
    }

    tax_per = {
        "Sleeper (SL)": 2,
        "3rd AC (3A)": 5,
        "2nd AC (2A)": 8,
        "1st AC (1A)": 12
    }

    while True:
        print("\n---------- Available Classes ----------")
        print("1) Sleeper (SL)\n2) 3rd AC (3A)\n3) 2nd AC (2A)\n4) 1st AC (1A)")
        user = input("Enter class number: ")
        if user in env:
            tclass = env[user]
            class_amount = price_margin[tclass]
            gst = (class_amount * tax_per[tclass]) / 100
            return {"Class": tclass, "Class Amount": class_amount, "GST": gst}
        print("Invalid input, try again.")

# Generate PNR (Passenger Name Record)
def gen_id():
    """Generates a random PNR (10-digit number) and a Ticket ID."""
    pnr_value = "".join(ran.choices(stg.digits, k=10))
    ticket_id_prefix = ran.choice(train_code)
    ticket_id_value = f"{ticket_id_prefix}-{ran.randint(1000, 9999)}"
    return {"PNR": pnr_value, "Ticket ID": ticket_id_value}

# Luggage/Parcel calculation (simplified to one value for trains)
def luggage_count(class_amount, gst):
    """Calculates parcel charges and the final amount."""
    PARCEL_RATE_PER_KG = 50
    FREE_ALLOWANCE = 40 # kg

    while True:
        try:
            parcel_weight = int(input("Total Parcel/Extra Luggage Weight (in kg, 0 for none): "))
            if parcel_weight >= 0:
                break
            print("Weight cannot be negative.")
        except ValueError:
            print("Invalid input! Please enter a number.")

    luggage_cost = 0
    if parcel_weight > FREE_ALLOWANCE:
        extra_weight = parcel_weight - FREE_ALLOWANCE
        luggage_cost = extra_weight * PARCEL_RATE_PER_KG
    
    # Access the global constant
    final_amount = class_amount + gst + CONSTANT_CHARGES + luggage_cost

    return {
        "Parcel Weight (kg)": parcel_weight,
        "Parcel Cost": luggage_cost,
        "Total Charges": CONSTANT_CHARGES + luggage_cost,
        "Total Amount": final_amount
    }

# Date & Time
def dandt():
    """Gets the current date and time for the ticket."""
    now = datetime.now()
    return {"Date": now.strftime("%d-%m-%y"), "Time": now.strftime("%H:%M")}

# Ticket display
def generate_ticket(data):
    """Displays the formatted train ticket."""
    class_fare_with_gst = data['Class Amount'] + data['GST']
    
    ticket = f"""
==================================================
              🚂 TRAIN TICKET BOOKING 🚂
==================================================

PNR:               {data['PNR']}
Ticket ID:         {data['Ticket ID']}
Date of Booking:   {data['Date']}
Time of Booking:   {data['Time']}

-------------------- PASSENGER DETAILS -------------------
Name:              {data['Name']}
Sex:               {data['Sex']}
Phone:             {data['Phone']}

--------------------- JOURNEY DETAILS --------------------
Train:             {data['Train Name']}
From:              {data['From']}
To:                {data['To']}

Coach:             {data['Coach']}
Berth No:          {data['Berth Number']}
Berth Type:        {data['Berth Type']}

---------------------- FARE SUMMARY ----------------------
Class:             {data['Class']}
Base Fare + GST:   {class_fare_with_gst:.2f} INR

Fixed Fees:        {CONSTANT_CHARGES} INR
(Reservation/Superfast/Convenience/Gathering)

Parcel Weight:     {data['Parcel Weight (kg)']} kg
Parcel Charge:     {data['Parcel Cost']:.2f} INR
----------------------------------------------------------
TOTAL AMOUNT:      {data['Total Amount']:.2f} INR

==================================================
"""
    print(ticket)

# Book Train
def book_train():
    """Main function to collect data, generate ticket, and save to CSV."""
    user_details = details()
    loc = location_details()
    seat_info = seat()
    ticket = typeclass()
    pnr = gen_id()
    # Updated call to luggage_count
    luggage = luggage_count(ticket["Class Amount"], ticket["GST"]) 
    dt = dandt()

    # Pythonic dictionary merge using the ** operator
    booking = {
        **user_details, 
        **loc, 
        **seat_info, 
        **ticket, 
        **pnr, 
        **luggage, 
        **dt
    }
    
    file_exists = os.path.exists("Train_Booking_Record.csv")
    
    # Create DataFrame and save to CSV
    df = pd.DataFrame([booking])
    df.to_csv("Train_Booking_Record.csv", index=False,
              mode='a', header=not file_exists)

    print("\nRecord Updated Successfully! 🚂 Ticket Booked.\n")
    generate_ticket(booking)

    return booking

# View bookings
def view_bookings(datax):
    """Allows viewing the last booked ticket or all saved data."""
    if datax is None:
        print("\n🚫 No previous booking in the current session.")
        return

    print("\n1. Previous Data (Last Booking)")
    print("2. Saved Data (CSV File)\n")
    choice = input("Choose option: ")

    if choice == '1':
        generate_ticket(datax)

    elif choice == '2':
        print("Loading saved data...")
        loading()
        try:
            print(pd.read_csv("Train_Booking_Record.csv"))
        except FileNotFoundError:
            print("🚫 The saved data file 'Train_Booking_Record.csv' was not found.")

    else:
        print("Invalid input")

# Record Book
def record_book():
    """Displays all entries in the CSV file."""
    print("Loading all recorded data...")
    loading()
    try:
        print(pd.read_csv("Train_Booking_Record.csv"))
    except FileNotFoundError:
        print("🚫 The booking record file was not found. Please book a train first (Option 1).")

# Main menu
def main_menu():
    """The main application loop for the booking system."""
    datax = None
    print("\n🚂 Welcome to the Python Train Ticket Booking System 🚂")
    while True:
        print("\n================= Train Booking System =================")
        print("1. Book a Train Ticket")
        print("2. View My Bookings")
        print("3. Show Record Book (All Entries)")
        print("4. Exit\n")

        choice = input("Select option: ")

        if choice == '1':
            datax = book_train()
        elif choice == '2':
            view_bookings(datax)
        elif choice == '3':
            record_book()
        elif choice == '4':
            print("Thank you for using the system! Have a safe journey! 👋")
            loading()
            break
        else:
            print("Invalid choice! Please enter 1, 2, 3, or 4.")

# Run program
if __name__ == "__main__":
    main_menu()