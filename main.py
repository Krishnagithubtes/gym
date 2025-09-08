from gym_analyzer import GymAnalyzer
from auth import AuthSystem
import json

def display_auth_menu():
    print("\n=== GYM ANALYSIS SYSTEM - LOGIN ===")
    print("1. Login")
    print("2. Register New Account")
    print("3. Exit")
    print("=" * 35)

def display_menu():
    print("\n=== GYM ANALYSIS SYSTEM ===")
    print("1. Add New User Profile")
    print("2. Update Progress")
    print("3. View Diet Plan")
    print("4. 3-Month Analysis")
    print("5. View All Users")
    print("6. Logout")
    print("=" * 30)

def login_user(auth_system):
    print("\n--- Login ---")
    username = input("Username: ")
    password = input("Password: ")
    
    if auth_system.login_user(username, password):
        unique_id = auth_system.get_user_id(username)
        print(f"\nLogin successful! Welcome {username}")
        print(f"Your unique ID: {unique_id}")
        return username
    else:
        print("Invalid username or password!")
        return None

def register_user(auth_system):
    print("\n--- Register New Account ---")
    username = input("Choose username: ")
    
    if auth_system.user_exists(username):
        print("Username already exists!")
        return None
    
    password = input("Choose password: ")
    confirm_password = input("Confirm password: ")
    
    if password != confirm_password:
        print("Passwords don't match!")
        return None
    
    unique_id = auth_system.register_user(username, password)
    if unique_id:
        print(f"\nAccount created successfully!")
        print(f"Username: {username}")
        print(f"Your unique ID: {unique_id}")
        print("Please remember your unique ID for security purposes.")
        return username
    else:
        print("Registration failed!")
        return None

def add_new_user(analyzer, username):
    print("\n--- Add New User ---")
    name = input("Enter name: ")
    age = int(input("Enter age: "))
    gender = input("Enter gender (male/female): ")
    height = float(input("Enter height (cm): "))
    weight = float(input("Enter weight (kg): "))
    goal = input("Enter goal (gain/lose/maintain): ")
    
    user_id = analyzer.add_user(name, age, gender, height, weight, goal, username)
    print(f"\nUser '{name}' added successfully!")
    print(f"User ID: {user_id}")
    
    # Display initial diet plan
    user_info = analyzer.get_user_info(user_id)
    print(f"\n--- Diet Plan for {name} ---")
    diet = user_info['diet_plan']
    print(f"Plan Type: {diet['plan_type']}")
    print(f"Daily Calories: {diet['daily_calories']}")
    print(f"Protein: {diet['protein']}")
    print(f"Carbs: {diet['carbs']}")
    print(f"Fats: {diet['fats']}")
    print("\nMeal Suggestions:")
    for meal in diet['meals']:
        print(f"  • {meal}")

def update_user_progress(analyzer):
    print("\n--- Update Progress ---")
    users = analyzer.get_user_list()
    if not users:
        print("No users found. Please add a user first.")
        return
    
    print("Available users:")
    for i, user_id in enumerate(users, 1):
        user_info = analyzer.get_user_info(user_id)
        print(f"{i}. {user_info['name']} ({user_id})")
    
    choice = int(input("Select user number: ")) - 1
    if 0 <= choice < len(users):
        user_id = users[choice]
        new_height = float(input("Enter current height (cm): "))
        new_weight = float(input("Enter current weight (kg): "))
        
        if analyzer.update_progress(user_id, new_height, new_weight):
            print("Progress updated successfully!")
        else:
            print("Failed to update progress.")
    else:
        print("Invalid selection.")

def view_diet_plan(analyzer):
    print("\n--- View Diet Plan ---")
    users = analyzer.get_user_list()
    if not users:
        print("No users found.")
        return
    
    print("Available users:")
    for i, user_id in enumerate(users, 1):
        user_info = analyzer.get_user_info(user_id)
        print(f"{i}. {user_info['name']} ({user_id})")
    
    choice = int(input("Select user number: ")) - 1
    if 0 <= choice < len(users):
        user_id = users[choice]
        user_info = analyzer.get_user_info(user_id)
        
        print(f"\n--- Diet Plan for {user_info['name']} ---")
        diet = user_info['diet_plan']
        print(f"Goal: {user_info['goal'].title()}")
        print(f"Plan Type: {diet['plan_type']}")
        print(f"Daily Calories: {diet['daily_calories']}")
        print(f"Macros - Protein: {diet['protein']}, Carbs: {diet['carbs']}, Fats: {diet['fats']}")
        print("\nMeal Plan:")
        for meal in diet['meals']:
            print(f"  • {meal}")

def show_3_month_analysis(analyzer):
    print("\n--- 3-Month Analysis ---")
    users = analyzer.get_user_list()
    if not users:
        print("No users found.")
        return
    
    print("Available users:")
    for i, user_id in enumerate(users, 1):
        user_info = analyzer.get_user_info(user_id)
        print(f"{i}. {user_info['name']} ({user_id})")
    
    choice = int(input("Select user number: ")) - 1
    if 0 <= choice < len(users):
        user_id = users[choice]
        analysis = analyzer.analyze_3_month_progress(user_id)
        
        if analysis:
            print(f"\n=== 3-MONTH ANALYSIS FOR {analysis['user_name'].upper()} ===")
            print(f"Goal: {analysis['goal'].title()}")
            print(f"Time Period: {analysis['months_passed']} months")
            
            print(f"\nINITIAL STATS:")
            initial = analysis['initial_stats']
            print(f"  Height: {initial['height']} cm")
            print(f"  Weight: {initial['weight']} kg")
            print(f"  BMI: {initial['bmi']}")
            
            print(f"\nCURRENT STATS:")
            current = analysis['current_stats']
            print(f"  Height: {current['height']} cm")
            print(f"  Weight: {current['weight']} kg")
            print(f"  BMI: {current['bmi']}")
            
            print(f"\nCHANGES:")
            changes = analysis['changes']
            print(f"  Weight: {changes['weight']:+.2f} kg")
            print(f"  Height: {changes['height']:+.2f} cm")
            print(f"  BMI: {changes['bmi']:+.2f}")
            
            print(f"\nSUCCESS RATE: {analysis['success_rate']}")
            
            print(f"\nRECOMMENDATIONS:")
            for rec in analysis['recommendations']:
                print(f"  • {rec}")
        else:
            print("User not found.")

def view_all_users(analyzer):
    print("\n--- All Users ---")
    users = analyzer.get_user_list()
    if not users:
        print("No users found.")
        return
    
    for user_id in users:
        user_info = analyzer.get_user_info(user_id)
        print(f"\nUser: {user_info['name']} ({user_id})")
        print(f"  Age: {user_info['age']}, Gender: {user_info['gender']}")
        print(f"  Goal: {user_info['goal'].title()}")
        print(f"  Current: {user_info['current_data']['weight']} kg, {user_info['current_data']['height']} cm")
        print(f"  BMI: {user_info['current_data']['bmi']}")
        print(f"  Progress Records: {len(user_info['progress_records'])}")

def main():
    auth_system = AuthSystem()
    analyzer = GymAnalyzer()
    current_user = None
    
    # Authentication loop
    while not current_user:
        display_auth_menu()
        try:
            choice = int(input("Enter your choice (1-3): "))
            
            if choice == 1:
                current_user = login_user(auth_system)
            elif choice == 2:
                current_user = register_user(auth_system)
            elif choice == 3:
                print("Goodbye!")
                return
            else:
                print("Invalid choice. Please try again.")
                
        except ValueError:
            print("Please enter a valid number.")
        except Exception as e:
            print(f"An error occurred: {e}")
    
    # Main application loop
    while True:
        display_menu()
        try:
            choice = int(input("Enter your choice (1-6): "))
            
            if choice == 1:
                add_new_user(analyzer, current_user)
            elif choice == 2:
                update_user_progress(analyzer)
            elif choice == 3:
                view_diet_plan(analyzer)
            elif choice == 4:
                show_3_month_analysis(analyzer)
            elif choice == 5:
                view_all_users(analyzer)
            elif choice == 6:
                print(f"Goodbye {current_user}!")
                break
            else:
                print("Invalid choice. Please try again.")
                
        except ValueError:
            print("Please enter a valid number.")
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()