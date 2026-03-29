from tabulate import tabulate
from queries import *

def admin_menu_screen():
    while True:
        print("\n--- [Admin Access] ---")
        print("1. Register Admin")
        print("2. Log in")
        print("3. Log out")
        c = input("Select Number: ").upper()
        if c == '1':
            e = input("Email: "); p = input("Password: ")
            if register_admin(e, p): print("\n>>> Successfully registered <<<")
        elif c == '2':
            e = input("Email: "); p = input("Password: ")
            admin = admin_login(e, p)
            if admin:
                print("\n>>> Successfully Login  <<<")
                admin_workspace(admin[0])
            else: print("\nLogin Failed!")
        elif c == '3': break

def admin_workspace(admin_id):
    while True:
        print(f"\n--- [Admin Dashboard] ID: {admin_id} ---")
        print("1. View Reports\n2. Risk Ranking\n3. Generate User IDs\n4. Reset Data\n5. Back")
        c = input("Select Number: ")
        if c == '1':
            print("\n" + tabulate(get_admin_dashboard(), headers=["ID", "Email", "Phone", "Reason", "Status"], tablefmt="grid"))
        elif c == '2':
            data = get_risk_ranking()
            print("\n" + tabulate(data, headers=["Phone Number", "Total Reports", "Risk Rank"], tablefmt="grid"))
        elif c == '3':
            data = generate_user_ids()
            if data:
                print("\n" + tabulate(data, headers=["User ID", "Email", "Sequence"], tablefmt="grid"))
            else:
                print("\nNo Users Found!") 
        elif c == '4':
            if input("Confirm Reset (y/n): ") == 'y': 
                reset_database(); break  
        elif c == '5': break

def user_menu():
    while True:
        print("\n--- [User Options] ---")
        print("1. Register User")
        print("2. Log in")
        print("3. Emergency Contacts")
        print("4. Log out")
        c = input("Select Number: ")
        if c == '1':
            e = input("Email: "); p = input("Password: ")
            if register_user(e, p): print("\n>>> Successfully registered <<<")
        elif c == '2':
            e = input("Email: "); p = input("Password: ")
            user = user_login(e, p)
            if user:
                print(f"\n>>> Successfully login, Welcome {e} <<<")
                user_workspace(e)
            else: print("\nLogin Failed!")
        elif c == '3':
            while True:
                print("\n--- [Emergency Contacts] ---")
                print("[V] View Contacts")
                print("[B] Back")
                ec = input("Select: ").upper()
                if ec == 'V':
                    print("\n--- [Emergency Contacts] ---")
                    print("1. AOC Center - Immediately freeze/suspend bank account. Call 1441")
                    print("2. thaipoliceonline.go.th - File a report online, 24-hour service.")
                    print("3. GCC - Report call center gang tips. Call 1111")
                    print("4. Royal Thai Police - Report tips. Call 1599")
                    print("5. AIS - Report scam SMS/numbers. Call 1185")
                elif ec == 'B': break
        elif c == '4': break

def user_workspace(user_email):
    while True:
        print(f"\n--- [Logged in as: {user_email}] ---")
        print("1. Report Scammer\n2. Check Phone Number\n3. My Report History\n4. Edit number\n5. Back")
        c = input("Select Number: ")
        if c == '1':
            while True:
                num = input("Scammer Phone: ")
                if num.replace('+', '').isdigit():
                    break
                print("!! Phone number must be numbers and + only !!")
            while True:
                reas = input("Reason: ")
                if reas.replace(' ', '').isalpha():
                    break
                print("!! Reason must be text only !!")
            submit_report_by_email(user_email, num, reas)
            result = check_phone_number(num)
            print(f"\n>>> Report Submitted! <<<")
            print(f"\n--- [Check Result] ---")
            print(f"Phone        : {result[0]}")
            print(f"Status       : {result[4]}")
        elif c == '2':
            num = input("Enter Phone Number to Check: ")
            result = check_phone_number(num)
            print("\n--- [Check Result] ---")
            print(f"Phone        : {result[0]}")
            print(f"Domestic     : {'Yes' if result[1] else 'No' if result[1] is not None else 'Unknown'}")
            print(f"Register Date: {result[2] if result[2] else 'Unknown'}")
            print(f"Usage Period : {result[3] if result[3] else 'Unknown'}")
            print(f"Status       : {result[4]}")
        elif c == '3':
            history = get_user_check_history(user_email)
            if history:
                print("\n" + tabulate(history, headers=["Phone", "Reason", "Status", "Date"], tablefmt="grid"))
            else:
                print("\nNo Report History")
        elif c == '4':
            old = input("Enter Phone Number to Edit: ")
            while True:
                new = input("Enter New Phone Number: ")
                if new.replace('+', '').isdigit():
                    break
                print("!! Phone number must be numbers and + only !!")
            if edit_report_phone(user_email, old, new):
                print("\n>>> Edit Successful <<<")
            else:
                print("\nEdit Failed!")
        elif c == '5': break

def main_gateway():
    while True:
        print("\n======= PHONE DATABASE SYSTEM =======")
        print("1. Admin\n2. User\n3. Exit")
        role = input("Select Number: ")
        if role == '1': admin_menu_screen()
        elif role == '2': user_menu()
        elif role == '3': break

if __name__ == "__main__":
    main_gateway()