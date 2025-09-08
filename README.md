# Gym Analysis Project

A comprehensive gym analysis system that tracks user fitness data, provides personalized diet plans, and analyzes 3-month progress.

## Features

- **Secure Authentication**: Login system with username/password and unique IDs
- **User Management**: Store user data (height, weight, age, gender, goals)
- **Diet Plan Generation**: Automatic diet plans based on BMR and fitness goals
- **Progress Tracking**: Monitor weight and height changes over time
- **3-Month Analysis**: Compare starting vs current stats with success rate
- **Personalized Recommendations**: Tailored advice based on progress

## How to Use

1. Run the application:
   ```
   python main.py
   ```

2. **Register/Login**: Create account or login with existing credentials
3. **Add User Profile**: Enter personal details and fitness goals
4. **Update Progress**: Record new measurements anytime
5. **View Diet Plan**: See personalized meal plans and calorie targets
6. **3-Month Analysis**: Get detailed progress report with recommendations

## Authentication System

- **Secure Registration**: Username + password with unique 8-character ID
- **Password Security**: SHA-256 hashing with unique salt
- **Session Management**: Stay logged in during app session
- **Data Protection**: User profiles linked to authenticated accounts

## Diet Plan Features

- Calculates BMR (Basal Metabolic Rate)
- Determines daily calorie needs based on goals:
  - **Weight Loss**: BMR - 500 calories
  - **Weight Gain**: BMR + 500 calories
  - **Maintenance**: BMR calories
- Provides macro breakdown (protein, carbs, fats)
- Suggests meal plans based on goals

## Analysis Metrics

- BMI calculation and tracking
- Weight change monitoring
- Success rate evaluation
- Personalized recommendations for improvement

## File Structure

- `auth.py`: Authentication system with login/register
- `gym_analyzer.py`: Core analysis engine
- `main.py`: User interface and menu system
- `auth_demo.py`: Authentication system demo
- `users_data.json`: User data storage (auto-created)
- `auth_data.json`: Authentication data (auto-created)
- `requirements.txt`: Project dependencies

## Goals Supported

- **Lose Weight**: Calorie deficit with cardio focus
- **Gain Weight**: Calorie surplus with protein emphasis
- **Maintain**: Balanced nutrition for current weight

The system automatically tracks progress and provides insights after 3 months of usage.