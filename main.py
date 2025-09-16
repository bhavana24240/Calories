from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List
import random

# -------------------------------
# Initialize FastAPI
# -------------------------------
app = FastAPI(title="Calorie Bot Actions")

# -------------------------------
# Mock Food Database
# -------------------------------
FOOD_DB = {
    "chapati": {"calories": 120, "carbs": 20, "protein": 3, "fat": 2},
    "dal": {"calories": 150, "carbs": 15, "protein": 9, "fat": 5},
    "rice": {"calories": 200, "carbs": 45, "protein": 4, "fat": 1},
    "egg": {"calories": 78, "carbs": 1, "protein": 6, "fat": 5},
    "banana": {"calories": 105, "carbs": 27, "protein": 1, "fat": 0},
    "pizza": {"calories": 900, "carbs": 80, "protein": 20, "fat": 30},
}

HEALTH_QUOTES = [
    "💡 Health Tip: Walk at least 5,000 steps a day.",
    "🥗 Eat more greens for better digestion.",
    "💧 Drink enough water — at least 8 glasses a day.",
    "🏃 Consistency beats intensity. Keep moving daily."
]

# -------------------------------
# Pydantic Models
# -------------------------------
class FoodItem(BaseModel):
    name: str
    quantity: int = 1

class Activity(BaseModel):
    name: str
    duration_minutes: int

class BMIRequest(BaseModel):
    weight: float
    height: float

# -------------------------------
# Helper Functions
# -------------------------------
def get_food_data(name: str):
    food = FOOD_DB.get(name.lower())
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{name} not found in database."
        )
    return food

def calculate_total_calories(items: List[FoodItem]) -> int:
    return sum(get_food_data(item.name)["calories"] * item.quantity for item in items)

def calculate_macros(items: List[FoodItem]):
    return [
        {
            "food": item.name,
            "calories": get_food_data(item.name)["calories"] * item.quantity,
            "carbs": get_food_data(item.name)["carbs"] * item.quantity,
            "protein": get_food_data(item.name)["protein"] * item.quantity,
            "fat": get_food_data(item.name)["fat"] * item.quantity,
        }
        for item in items
    ]

def detect_cheat_meals(items: List[FoodItem]):
    alerts = []
    for item in items:
        cal = get_food_data(item.name)["calories"] * item.quantity
        if cal > 700:
            alerts.append(f"⚠️ High-calorie meal detected: {item.name} = {cal} cal")
    return alerts or ["✅ No cheat meals detected"]

# -------------------------------
# API Endpoints
# -------------------------------
@app.post("/calorie-calculation/")
def calorie_calculation(item: FoodItem):
    total = get_food_data(item.name)["calories"] * item.quantity
    return {"total_calories": total}


@app.post("/macronutrient-breakdown/")
def macronutrient_breakdown(item: FoodItem):
    food = get_food_data(item.name)
    breakdown = {
        "food": item.name,
        "calories": food["calories"] * item.quantity,
        "carbs": food["carbs"] * item.quantity,
        "protein": food["protein"] * item.quantity,
        "fat": food["fat"] * item.quantity
    }
    return {"breakdown": breakdown}


@app.post("/cheat-meal-alert/")
def cheat_meal_alert(item: FoodItem):
    calories = get_food_data(item.name)["calories"] * item.quantity
    if calories > 700:
        return {"alerts": f"⚠️ High-calorie meal detected: {item.name} = {calories} cal"}
    return {"alerts": "✅ No cheat meals detected"}


@app.post("/calorie-burn-estimator/")
def calorie_burn(activity: Activity):
    burn_rate = {"running": 10, "cycling": 8, "walking": 4}
    rate = burn_rate.get(activity.name.lower(), 5)  # default 5 if activity not listed
    burned = activity.duration_minutes * rate
    return {
        "activity": activity.name,
        "duration": activity.duration_minutes,
        "calories_burned": burned
    }


@app.post("/bmi-calculator/")
def bmi_calculator(req: BMIRequest):
    height_m = req.height / 100
    bmi = req.weight / (height_m ** 2)

    # Determine category without a loop
    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"

    return {"bmi": round(bmi, 1), "category": category}




# -------------------------------
# Run FastAPI directly
# -------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
