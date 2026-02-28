"""Macro calculator using evidence-based formulas."""
from typing import Dict


def mifflin_st_jeor_tdee(
    sex: str,
    age: int,
    height_cm: float,
    weight_kg: float,
    activity_multiplier: float
) -> float:
    """
    Calculate Total Daily Energy Expenditure using Mifflin-St Jeor equation.
    
    This is considered one of the most accurate BMR formulas for modern populations.
    
    Args:
        sex: 'male' or 'female'
        age: Age in years
        height_cm: Height in centimeters
        weight_kg: Weight in kilograms
        activity_multiplier: Activity level multiplier (1.2-2.0)
            1.2 = Sedentary (little to no exercise)
            1.375 = Lightly active (1-3 days/week)
            1.55 = Moderately active (3-5 days/week)
            1.725 = Very active (6-7 days/week)
            1.9 = Extra active (athlete, physical job)
    
    Returns:
        float: Total Daily Energy Expenditure in calories
    """
    # Mifflin-St Jeor BMR formula
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age
    
    if sex.lower() in ['male', 'm', 'man']:
        bmr += 5
    elif sex.lower() in ['female', 'f', 'woman']:
        bmr -= 161
    else:
        raise ValueError(f"Invalid sex: {sex}. Use 'male' or 'female'")
    
    # Apply activity multiplier to get TDEE
    tdee = bmr * activity_multiplier
    
    return round(tdee, 1)


def macro_targets(
    goal: str,
    weight_kg: float,
    calories: float
) -> Dict[str, float]:
    """
    Calculate macro targets based on goal and body weight.
    
    Uses evidence-based protein targets and balanced fat/carb distribution.
    
    Args:
        goal: Fitness goal - 'cut', 'maintain', or 'bulk'
        weight_kg: Body weight in kilograms
        calories: Target daily calories
    
    Returns:
        Dict with keys: protein_g, carbs_g, fat_g, calories
        All values rounded to 1 decimal place
    """
    # Calories per gram
    PROTEIN_CAL = 4
    CARB_CAL = 4
    FAT_CAL = 9
    
    goal = goal.lower()
    
    # Set protein and fat based on goal
    if goal == 'cut':
        # Higher protein during cut to preserve muscle
        protein_g_per_kg = 2.0
        fat_g_per_kg = 0.8
    elif goal == 'maintain':
        protein_g_per_kg = 1.6
        fat_g_per_kg = 0.8
    elif goal == 'bulk':
        protein_g_per_kg = 1.6
        fat_g_per_kg = 0.9  # Slightly more fat for bulking
    else:
        raise ValueError(f"Invalid goal: {goal}. Use 'cut', 'maintain', or 'bulk'")
    
    # Calculate protein and fat grams
    protein_g = weight_kg * protein_g_per_kg
    fat_g = weight_kg * fat_g_per_kg
    
    # Calculate calories from protein and fat
    protein_cal = protein_g * PROTEIN_CAL
    fat_cal = fat_g * FAT_CAL
    
    # Remaining calories go to carbs
    remaining_cal = calories - protein_cal - fat_cal
    carbs_g = remaining_cal / CARB_CAL
    
    # Ensure carbs are non-negative
    if carbs_g < 0:
        carbs_g = 0
    
    return {
        'protein_g': round(protein_g, 1),
        'carbs_g': round(carbs_g, 1),
        'fat_g': round(fat_g, 1),
        'calories': round(calories, 1)
    }


def adjust_calories_for_goal(tdee: float, goal: str) -> float:
    """
    Adjust TDEE based on fitness goal.
    
    Args:
        tdee: Maintenance calories (TDEE)
        goal: 'cut', 'maintain', or 'bulk'
    
    Returns:
        float: Target calories
    """
    goal = goal.lower()
    
    if goal == 'cut':
        # Moderate deficit: -500 calories (~1 lb/week fat loss)
        return tdee - 500
    elif goal == 'maintain':
        return tdee
    elif goal == 'bulk':
        # Moderate surplus: +300 calories (lean bulk)
        return tdee + 300
    else:
        raise ValueError(f"Invalid goal: {goal}")
