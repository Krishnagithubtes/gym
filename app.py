from flask import Flask, render_template_string, request, redirect, url_for, session, flash
import json
import datetime
import hashlib
import uuid
from typing import Dict, List, Optional

app = Flask(__name__)
app.secret_key = 'gym_analysis_secret_key'

# Authentication System
class AuthSystem:
    def __init__(self):
        self.auth_file = "auth_data.json"
        self.users = self.load_auth_data()
    
    def load_auth_data(self) -> Dict:
        try:
            with open(self.auth_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_auth_data(self):
        with open(self.auth_file, 'w') as f:
            json.dump(self.users, f, indent=2)
    
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def generate_unique_id(self) -> str:
        return str(uuid.uuid4())[:8]
    
    def register_user(self, username: str, password: str) -> Optional[str]:
        if username in self.users:
            return None
        
        unique_id = self.generate_unique_id()
        hashed_password = self.hash_password(password + unique_id)
        
        self.users[username] = {
            "unique_id": unique_id,
            "password_hash": hashed_password,
            "created_date": str(uuid.uuid1().time)
        }
        
        self.save_auth_data()
        return unique_id
    
    def login_user(self, username: str, password: str) -> bool:
        if username not in self.users:
            return False
        
        user_data = self.users[username]
        unique_id = user_data["unique_id"]
        stored_hash = user_data["password_hash"]
        
        input_hash = self.hash_password(password + unique_id)
        return input_hash == stored_hash
    
    def get_user_id(self, username: str) -> Optional[str]:
        if username in self.users:
            return self.users[username]["unique_id"]
        return None
    
    def user_exists(self, username: str) -> bool:
        return username in self.users

# Gym Analyzer
class GymAnalyzer:
    def __init__(self):
        self.users_file = "users_data.json"
        self.users = self.load_users()
    
    def load_users(self) -> Dict:
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_users(self):
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f, indent=2)
    
    def calculate_bmi(self, weight: float, height: float) -> float:
        return weight / ((height / 100) ** 2)
    
    def calculate_bmr(self, weight: float, height: float, age: int, gender: str) -> float:
        if gender.lower() == 'male':
            return 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            return 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
    
    def get_diet_plan(self, bmr: float, goal: str, bmi: float) -> Dict:
        if goal.lower() == 'lose':
            calories = bmr - 500
            plan_type = "Weight Loss"
        elif goal.lower() == 'gain':
            calories = bmr + 500
            plan_type = "Weight Gain"
        else:
            calories = bmr
            plan_type = "Maintenance"
        
        diet_plan = {
            "plan_type": plan_type,
            "daily_calories": round(calories),
            "protein": f"{round(calories * 0.3 / 4)}g",
            "carbs": f"{round(calories * 0.4 / 4)}g",
            "fats": f"{round(calories * 0.3 / 9)}g",
            "meals": self.generate_meal_suggestions(goal, calories)
        }
        
        return diet_plan
    
    def generate_meal_suggestions(self, goal: str, calories: float) -> List[str]:
        if goal.lower() == 'lose':
            return [
                "Breakfast: Oatmeal with berries and almonds",
                "Lunch: Grilled chicken salad with olive oil",
                "Snack: Greek yogurt with nuts",
                "Dinner: Baked fish with steamed vegetables"
            ]
        elif goal.lower() == 'gain':
            return [
                "Breakfast: Protein smoothie with banana and peanut butter",
                "Lunch: Chicken rice bowl with avocado",
                "Snack: Protein bar and milk",
                "Dinner: Lean beef with quinoa and vegetables"
            ]
        else:
            return [
                "Breakfast: Eggs with whole grain toast",
                "Lunch: Turkey sandwich with vegetables",
                "Snack: Apple with almond butter",
                "Dinner: Salmon with brown rice"
            ]
    
    def add_user(self, name: str, age: int, gender: str, height: float, weight: float, goal: str, username: str = None, body_fat: float = 25.0, muscle_mass: float = 45.0, chest: float = 95.0, waist: float = 85.0, hips: float = 90.0, water_percentage: float = 50.0):
        user_id = username if username else name.lower().replace(" ", "_")
        start_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        bmi = self.calculate_bmi(weight, height)
        bmr = self.calculate_bmr(weight, height, age, gender)
        diet_plan = self.get_diet_plan(bmr, goal, bmi)
        
        self.users[user_id] = {
            "name": name,
            "age": age,
            "gender": gender,
            "goal": goal,
            "start_date": start_date,
            "initial_data": {
                "height": height,
                "weight": weight,
                "bmi": round(bmi, 2),
                "bmr": round(bmr, 2),
                "body_fat": body_fat,
                "muscle_mass": muscle_mass,
                "chest": chest,
                "waist": waist,
                "hips": hips,
                "water_percentage": water_percentage,
                "profile_image": "default_start.jpg"
            },
            "current_data": {
                "height": height,
                "weight": weight,
                "bmi": round(bmi, 2),
                "body_fat": body_fat,
                "muscle_mass": muscle_mass,
                "chest": chest,
                "waist": waist,
                "hips": hips,
                "water_percentage": water_percentage,
                "profile_image": "default_current.jpg"
            },
            "diet_plan": diet_plan,
            "progress_records": []
        }
        
        self.save_users()
        return user_id
    
    def update_progress(self, user_id: str, new_height: float, new_weight: float, body_fat: float = None, muscle_mass: float = None, chest: float = None, waist: float = None, hips: float = None, water_percentage: float = None):
        if user_id not in self.users:
            return False
        
        user = self.users[user_id]
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_bmi = self.calculate_bmi(new_weight, new_height)
        
        # Use existing values if not provided
        current = user["current_data"]
        body_fat = body_fat if body_fat is not None else current.get("body_fat", 25.0)
        muscle_mass = muscle_mass if muscle_mass is not None else current.get("muscle_mass", 45.0)
        chest = chest if chest is not None else current.get("chest", 95.0)
        waist = waist if waist is not None else current.get("waist", 85.0)
        hips = hips if hips is not None else current.get("hips", 90.0)
        water_percentage = water_percentage if water_percentage is not None else current.get("water_percentage", 50.0)
        
        progress_record = {
            "date": current_date,
            "height": new_height,
            "weight": new_weight,
            "bmi": round(new_bmi, 2),
            "body_fat": body_fat,
            "muscle_mass": muscle_mass,
            "chest": chest,
            "waist": waist,
            "hips": hips,
            "water_percentage": water_percentage
        }
        
        user["progress_records"].append(progress_record)
        
        user["current_data"] = {
            "height": new_height,
            "weight": new_weight,
            "bmi": round(new_bmi, 2),
            "body_fat": body_fat,
            "muscle_mass": muscle_mass,
            "chest": chest,
            "waist": waist,
            "hips": hips,
            "water_percentage": water_percentage,
            "profile_image": current.get("profile_image", "default_current.jpg")
        }
        
        self.save_users()
        return True
    
    def analyze_3_month_progress(self, user_id: str) -> Optional[Dict]:
        if user_id not in self.users:
            return None
        
        user = self.users[user_id]
        start_date = datetime.datetime.strptime(user["start_date"], "%Y-%m-%d")
        current_date = datetime.datetime.now()
        
        months_passed = (current_date - start_date).days / 30.44
        
        initial = user["initial_data"]
        current = user["current_data"]
        goal = user["goal"]
        
        weight_change = current["weight"] - initial["weight"]
        height_change = current["height"] - initial["height"]
        bmi_change = current["bmi"] - initial["bmi"]
        
        analysis = {
            "user_name": user["name"],
            "months_passed": round(months_passed, 1),
            "goal": goal,
            "initial_stats": initial,
            "current_stats": current,
            "changes": {
                "weight": round(weight_change, 2),
                "height": round(height_change, 2),
                "bmi": round(bmi_change, 2)
            },
            "success_rate": self.calculate_success_rate(goal, weight_change, bmi_change),
            "recommendations": self.generate_recommendations(goal, weight_change, bmi_change, months_passed)
        }
        
        return analysis
    
    def calculate_success_rate(self, goal: str, weight_change: float, bmi_change: float) -> str:
        if goal.lower() == 'lose':
            if weight_change <= -5 and bmi_change < 0:
                return "Excellent (90-100%)"
            elif weight_change <= -2:
                return "Good (70-89%)"
            elif weight_change <= 0:
                return "Fair (50-69%)"
            else:
                return "Needs Improvement (0-49%)"
        elif goal.lower() == 'gain':
            if weight_change >= 5 and bmi_change > 0:
                return "Excellent (90-100%)"
            elif weight_change >= 2:
                return "Good (70-89%)"
            elif weight_change >= 0:
                return "Fair (50-69%)"
            else:
                return "Needs Improvement (0-49%)"
        else:
            if abs(weight_change) <= 2:
                return "Excellent (90-100%)"
            else:
                return "Fair (50-69%)"
    
    def generate_recommendations(self, goal: str, weight_change: float, bmi_change: float, months_passed: float) -> List[str]:
        recommendations = []
        
        if months_passed < 3:
            recommendations.append(f"Continue current plan - only {months_passed:.1f} months completed")
        
        if goal.lower() == 'lose':
            if weight_change >= 0:
                recommendations.extend([
                    "Increase cardio exercises to 5 days/week",
                    "Reduce daily calorie intake by 200 calories",
                    "Add strength training 3 times/week"
                ])
            elif weight_change < -10:
                recommendations.append("Great progress! Consider maintenance phase")
        elif goal.lower() == 'gain':
            if weight_change <= 0:
                recommendations.extend([
                    "Increase protein intake to 2g per kg body weight",
                    "Add more strength training sessions",
                    "Increase daily calorie surplus by 300 calories"
                ])
            elif weight_change > 10:
                recommendations.append("Excellent progress! Monitor for healthy weight gain")
        
        recommendations.append("Schedule regular check-ups with fitness trainer")
        return recommendations
    
    def get_user_list(self) -> List[str]:
        return list(self.users.keys())
    
    def get_user_info(self, user_id: str) -> Optional[Dict]:
        return self.users.get(user_id)
    
    def get_body_development_results(self, user_id: str) -> Optional[Dict]:
        if user_id not in self.users:
            return None
        
        user = self.users[user_id]
        initial = user["initial_data"]
        current = user["current_data"]
        
        def calculate_change(start_val, end_val):
            diff = end_val - start_val
            percent_change = (diff / start_val * 100) if start_val != 0 else 0
            return {
                "difference": round(diff, 2),
                "percent_change": round(percent_change, 2)
            }
        
        measurements = {
            "weight": calculate_change(initial["weight"], current["weight"]),
            "body_fat": calculate_change(initial.get("body_fat", 25), current.get("body_fat", 25)),
            "muscle_mass": calculate_change(initial.get("muscle_mass", 45), current.get("muscle_mass", 45)),
            "chest": calculate_change(initial.get("chest", 95), current.get("chest", 95)),
            "waist": calculate_change(initial.get("waist", 85), current.get("waist", 85)),
            "hips": calculate_change(initial.get("hips", 90), current.get("hips", 90)),
            "bmi": calculate_change(initial["bmi"], current["bmi"]),
            "water_percentage": calculate_change(initial.get("water_percentage", 50), current.get("water_percentage", 50))
        }
        
        return {
            "user_name": user["name"],
            "start_date": user["start_date"],
            "current_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "initial_data": initial,
            "current_data": current,
            "measurements": measurements,
            "progress_records": user["progress_records"],
            "goal": user["goal"]
        }

# Initialize systems
auth_system = AuthSystem()
analyzer = GymAnalyzer()

# HTML Templates
BASE_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Gym Analysis System</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: Arial, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .card { background: white; border-radius: 10px; padding: 30px; margin: 20px 0; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
        .header { text-align: center; color: white; padding: 20px 0; }
        .nav { background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; margin-bottom: 20px; }
        .nav a { color: white; text-decoration: none; margin: 0 15px; padding: 8px 16px; border-radius: 5px; }
        .nav a:hover { background: rgba(255,255,255,0.2); }
        .btn { background: #667eea; color: white; padding: 12px 24px; border: none; border-radius: 5px; cursor: pointer; text-decoration: none; display: inline-block; margin: 5px; }
        .btn:hover { background: #5a6fd8; }
        .form-group { margin-bottom: 20px; }
        .form-group label { display: block; margin-bottom: 5px; font-weight: bold; }
        .form-group input, .form-group select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        .alert { padding: 15px; margin: 10px 0; border-radius: 5px; }
        .alert-success { background: #d4edda; color: #155724; }
        .alert-error { background: #f8d7da; color: #721c24; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .stat-card { background: #f8f9fa; padding: 20px; border-radius: 8px; text-align: center; }
        .stat-value { font-size: 2em; font-weight: bold; color: #667eea; }
        .comparison-images { display: grid; grid-template-columns: 1fr 1fr; gap: 30px; margin: 30px 0; }
        .image-container { text-align: center; }
        .profile-image { width: 200px; height: 250px; background: #f0f0f0; border: 2px solid #ddd; border-radius: 10px; display: flex; align-items: center; justify-content: center; margin: 0 auto 10px; }
        .measurements-table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        .measurements-table th, .measurements-table td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        .measurements-table th { background: #f8f9fa; font-weight: bold; }
        .positive { color: #27ae60; }
        .negative { color: #e74c3c; }
        .chart-container { background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏋️ Gym Analysis System</h1>
            {% if session.username %}
            <div class="nav">
                <a href="/">Dashboard</a>
                <a href="/add_profile">Add Profile</a>
                <a href="/update_progress">Update Progress</a>
                <a href="/diet_plan">Diet Plan</a>
                <a href="/analysis">Analysis</a>
                <a href="/body_results">Body Results</a>
                <a href="/logout">Logout</a>
            </div>
            {% endif %}
        </div>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        {{ content }}
    </div>
</body>
</html>
'''

# Routes
@app.route('/')
def index():
    if 'username' not in session:
        return render_template_string(BASE_TEMPLATE.replace('{{ content }}', '''
        <div class="card" style="max-width: 400px; margin: 50px auto;">
            <h2 style="text-align: center; margin-bottom: 30px;">Login</h2>
            <form method="POST" action="/login">
                <div class="form-group">
                    <label>Username:</label>
                    <input type="text" name="username" required>
                </div>
                <div class="form-group">
                    <label>Password:</label>
                    <input type="password" name="password" required>
                </div>
                <button type="submit" class="btn" style="width: 100%;">Login</button>
            </form>
            <div style="text-align: center; margin-top: 20px;">
                <p>Don't have an account? <a href="/register">Register here</a></p>
            </div>
        </div>
        '''))
    
    username = session['username']
    user_info = analyzer.get_user_info(username)
    
    if user_info:
        content = f'''
        <div class="card">
            <h2>Welcome, {username}! 👋</h2>
            <p style="color: #666;">Your unique ID: {session.get('unique_id', 'N/A')}</p>
            
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-value">{user_info['current_data']['weight']}</div>
                    <div>Weight (kg)</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{user_info['current_data']['height']}</div>
                    <div>Height (cm)</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{user_info['current_data']['bmi']}</div>
                    <div>BMI</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{user_info['goal'].title()}</div>
                    <div>Goal</div>
                </div>
            </div>
            
            <div style="margin-top: 30px;">
                <h3>Quick Actions</h3>
                <a href="/update_progress" class="btn">📊 Update Progress</a>
                <a href="/diet_plan" class="btn">🍽️ Diet Plan</a>
                <a href="/analysis" class="btn">📈 Analysis</a>
                <a href="/body_results" class="btn">🏆 Body Results</a>
            </div>
        </div>
        '''
    else:
        content = '''
        <div class="card" style="text-align: center;">
            <h3>No Profile Found</h3>
            <p style="color: #666; margin: 20px 0;">Create your fitness profile to get started!</p>
            <a href="/add_profile" class="btn">➕ Create Profile</a>
        </div>
        '''
    
    return render_template_string(BASE_TEMPLATE.replace('{{ content }}', content))

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    if auth_system.login_user(username, password):
        session['username'] = username
        session['unique_id'] = auth_system.get_user_id(username)
        flash('Login successful!', 'success')
        return redirect(url_for('index'))
    else:
        flash('Invalid username or password!', 'error')
        return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if auth_system.user_exists(username):
            flash('Username already exists!', 'error')
        elif password != confirm_password:
            flash('Passwords do not match!', 'error')
        else:
            unique_id = auth_system.register_user(username, password)
            if unique_id:
                flash(f'Account created! Your unique ID: {unique_id}', 'success')
                return redirect(url_for('index'))
            else:
                flash('Registration failed!', 'error')
    
    content = '''
    <div class="card" style="max-width: 400px; margin: 50px auto;">
        <h2 style="text-align: center; margin-bottom: 30px;">Register</h2>
        <form method="POST">
            <div class="form-group">
                <label>Username:</label>
                <input type="text" name="username" required>
            </div>
            <div class="form-group">
                <label>Password:</label>
                <input type="password" name="password" required>
            </div>
            <div class="form-group">
                <label>Confirm Password:</label>
                <input type="password" name="confirm_password" required>
            </div>
            <button type="submit" class="btn" style="width: 100%;">Register</button>
        </form>
        <div style="text-align: center; margin-top: 20px;">
            <p>Already have an account? <a href="/">Login here</a></p>
        </div>
    </div>
    '''
    return render_template_string(BASE_TEMPLATE.replace('{{ content }}', content))

@app.route('/add_profile', methods=['GET', 'POST'])
def add_profile():
    if 'username' not in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form['name']
        age = int(request.form['age'])
        gender = request.form['gender']
        height = float(request.form['height'])
        weight = float(request.form['weight'])
        goal = request.form['goal']
        
        username = session['username']
        analyzer.add_user(name, age, gender, height, weight, goal, username)
        flash('Profile created successfully!', 'success')
        return redirect(url_for('index'))
    
    content = '''
    <div class="card" style="max-width: 600px; margin: 0 auto;">
        <h2 style="text-align: center; margin-bottom: 30px;">Create Your Fitness Profile</h2>
        <form method="POST">
            <div class="form-group">
                <label>Full Name:</label>
                <input type="text" name="name" required>
            </div>
            <div class="form-group">
                <label>Age:</label>
                <input type="number" name="age" min="10" max="100" required>
            </div>
            <div class="form-group">
                <label>Gender:</label>
                <select name="gender" required>
                    <option value="">Select Gender</option>
                    <option value="male">Male</option>
                    <option value="female">Female</option>
                </select>
            </div>
            <div class="form-group">
                <label>Height (cm):</label>
                <input type="number" name="height" min="100" max="250" step="0.1" required>
            </div>
            <div class="form-group">
                <label>Weight (kg):</label>
                <input type="number" name="weight" min="30" max="300" step="0.1" required>
            </div>
            <div class="form-group">
                <label>Goal:</label>
                <select name="goal" required>
                    <option value="">Select Goal</option>
                    <option value="lose">Lose Weight</option>
                    <option value="gain">Gain Weight</option>
                    <option value="maintain">Maintain Weight</option>
                </select>
            </div>
            <button type="submit" class="btn" style="width: 100%;">Create Profile</button>
        </form>
    </div>
    '''
    return render_template_string(BASE_TEMPLATE.replace('{{ content }}', content))

@app.route('/update_progress', methods=['GET', 'POST'])
def update_progress():
    if 'username' not in session:
        return redirect(url_for('index'))
    
    username = session['username']
    user_info = analyzer.get_user_info(username)
    
    if not user_info:
        flash('Please create a profile first!', 'error')
        return redirect(url_for('add_profile'))
    
    if request.method == 'POST':
        new_height = float(request.form['height'])
        new_weight = float(request.form['weight'])
        
        if analyzer.update_progress(username, new_height, new_weight):
            flash('Progress updated successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Failed to update progress!', 'error')
    
    content = f'''
    <div class="card" style="max-width: 600px; margin: 0 auto;">
        <h2 style="text-align: center; margin-bottom: 30px;">Update Your Progress</h2>
        
        <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 30px;">
            <h3>Current Stats</h3>
            <p><strong>Height:</strong> {user_info['current_data']['height']} cm</p>
            <p><strong>Weight:</strong> {user_info['current_data']['weight']} kg</p>
            <p><strong>BMI:</strong> {user_info['current_data']['bmi']}</p>
        </div>
        
        <form method="POST">
            <div class="form-group">
                <label>New Height (cm):</label>
                <input type="number" name="height" min="100" max="250" step="0.1" 
                       value="{user_info['current_data']['height']}" required>
            </div>
            <div class="form-group">
                <label>New Weight (kg):</label>
                <input type="number" name="weight" min="30" max="300" step="0.1" 
                       value="{user_info['current_data']['weight']}" required>
            </div>
            <button type="submit" class="btn" style="width: 100%;">Update Progress</button>
        </form>
    </div>
    '''
    return render_template_string(BASE_TEMPLATE.replace('{{ content }}', content))

@app.route('/diet_plan')
def diet_plan():
    if 'username' not in session:
        return redirect(url_for('index'))
    
    username = session['username']
    user_info = analyzer.get_user_info(username)
    
    if not user_info:
        flash('Please create a profile first!', 'error')
        return redirect(url_for('add_profile'))
    
    meals_html = ''.join([f'<li style="background: #f8f9fa; padding: 10px; margin: 5px 0; border-radius: 5px;">{meal}</li>' 
                         for meal in user_info['diet_plan']['meals']])
    
    content = f'''
    <div class="card">
        <h2 style="text-align: center; margin-bottom: 30px;">Your Diet Plan 🍽️</h2>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">{user_info['diet_plan']['daily_calories']}</div>
                <div>Daily Calories</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{user_info['diet_plan']['protein']}</div>
                <div>Protein</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{user_info['diet_plan']['carbs']}</div>
                <div>Carbs</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{user_info['diet_plan']['fats']}</div>
                <div>Fats</div>
            </div>
        </div>
        
        <div style="margin-top: 30px;">
            <h3>Plan: {user_info['diet_plan']['plan_type']}</h3>
            <p style="color: #666;">Goal: {user_info['goal'].title()}</p>
        </div>
        
        <div style="margin-top: 30px;">
            <h3>Recommended Meals</h3>
            <ul style="list-style: none; padding: 0;">{meals_html}</ul>
        </div>
    </div>
    '''
    return render_template_string(BASE_TEMPLATE.replace('{{ content }}', content))

@app.route('/analysis')
def analysis():
    if 'username' not in session:
        return redirect(url_for('index'))
    
    username = session['username']
    analysis_data = analyzer.analyze_3_month_progress(username)
    
    if not analysis_data:
        flash('No analysis data available!', 'error')
        return redirect(url_for('index'))
    
    recs_html = ''.join([f'<li style="background: #f8f9fa; padding: 10px; margin: 5px 0; border-radius: 5px;">{rec}</li>' 
                        for rec in analysis_data['recommendations']])
    
    content = f'''
    <div class="card">
        <h2 style="text-align: center; margin-bottom: 30px;">3-Month Analysis 📈</h2>
        
        <div style="text-align: center; margin-bottom: 30px;">
            <h3>{analysis_data['user_name']}</h3>
            <p style="color: #666;">Goal: {analysis_data['goal'].title()} | Time: {analysis_data['months_passed']} months</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">{analysis_data['changes']['weight']:+.1f}</div>
                <div>Weight Change (kg)</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{analysis_data['changes']['height']:+.1f}</div>
                <div>Height Change (cm)</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{analysis_data['changes']['bmi']:+.2f}</div>
                <div>BMI Change</div>
            </div>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; display: inline-block;">
                <h3>Success Rate</h3>
                <div style="font-size: 1.5em; font-weight: bold;">{analysis_data['success_rate']}</div>
            </div>
        </div>
        
        <div style="margin-top: 30px;">
            <h3>Recommendations</h3>
            <ul style="list-style: none; padding: 0;">{recs_html}</ul>
        </div>
    </div>
    '''
    return render_template_string(BASE_TEMPLATE.replace('{{ content }}', content))

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    print("Gym Analysis System Starting...")
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("Create an account or login to get started!")
    app.run(debug=True, host='0.0.0.0', port=5000)