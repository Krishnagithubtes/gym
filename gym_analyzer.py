import json
import datetime
from typing import Dict, List, Optional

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
    
    def add_user(self, name: str, age: int, gender: str, height: float, weight: float, goal: str, username: str = None):
        user_id = username if username else name.lower().replace(" ", "_")
        start_date = datetime.datetime.now().strftime("%Y-%m-%d")
        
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
                "bmr": round(bmr, 2)
            },
            "current_data": {
                "height": height,
                "weight": weight,
                "bmi": round(bmi, 2)
            },
            "diet_plan": diet_plan,
            "progress_records": []
        }
        
        self.save_users()
        return user_id
    
    def update_progress(self, user_id: str, new_height: float, new_weight: float):
        if user_id not in self.users:
            return False
        
        user = self.users[user_id]
        current_date = datetime.datetime.now().strftime("%Y-%m-%d")
        new_bmi = self.calculate_bmi(new_weight, new_height)
        
        # Add to progress records
        user["progress_records"].append({
            "date": current_date,
            "height": new_height,
            "weight": new_weight,
            "bmi": round(new_bmi, 2)
        })
        
        # Update current data
        user["current_data"] = {
            "height": new_height,
            "weight": new_weight,
            "bmi": round(new_bmi, 2)
        }
        
        self.save_users()
        return True
    
    def analyze_3_month_progress(self, user_id: str) -> Optional[Dict]:
        if user_id not in self.users:
            return None
        
        user = self.users[user_id]
        start_date = datetime.datetime.strptime(user["start_date"], "%Y-%m-%d")
        current_date = datetime.datetime.now()
        
        # Check if 3 months have passed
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