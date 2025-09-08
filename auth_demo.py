from auth import AuthSystem
from gym_analyzer import GymAnalyzer

def demo_auth_system():
    print("=== AUTHENTICATION SYSTEM DEMO ===\n")
    
    auth = AuthSystem()
    analyzer = GymAnalyzer()
    
    # Register demo users
    print("1. Registering demo users...")
    
    user1_id = auth.register_user("john_doe", "password123")
    print(f"Registered: john_doe with unique ID: {user1_id}")
    
    user2_id = auth.register_user("jane_smith", "mypass456")
    print(f"Registered: jane_smith with unique ID: {user2_id}")
    
    print("\n2. Testing login...")
    
    # Test successful login
    if auth.login_user("john_doe", "password123"):
        print("Login successful for john_doe")
    else:
        print("Login failed for john_doe")
    
    # Test failed login
    if auth.login_user("john_doe", "wrongpass"):
        print("Login successful for john_doe with wrong password")
    else:
        print("Login failed for john_doe with wrong password")
    
    print("\n3. Adding gym profiles with authentication...")
    
    # Add gym profiles linked to authenticated users
    analyzer.add_user("John Doe", 25, "male", 175, 80, "lose", "john_doe")
    analyzer.add_user("Jane Smith", 22, "female", 160, 50, "gain", "jane_smith")
    
    print("Added gym profiles for authenticated users")
    
    print("\n4. User data summary...")
    print(f"Total authenticated users: {len(auth.users)}")
    print(f"Total gym profiles: {len(analyzer.get_user_list())}")
    
    print("\nAuthenticated users:")
    for username, data in auth.users.items():
        print(f"  {username} - ID: {data['unique_id']}")
    
    print("\n=== DEMO COMPLETED ===")
    print("Run 'python main.py' to use the full system with login!")

if __name__ == "__main__":
    demo_auth_system()