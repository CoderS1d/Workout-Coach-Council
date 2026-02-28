"""Workout templates and fitness constants."""

# Activity level multipliers for TDEE calculation
ACTIVITY_LEVELS = {
    "Sedentary (little to no exercise)": 1.2,
    "Lightly Active (1-3 days/week)": 1.375,
    "Moderately Active (3-5 days/week)": 1.55,
    "Very Active (6-7 days/week)": 1.725,
    "Extra Active (athlete/physical job)": 1.9
}

# Fitness goals
FITNESS_GOALS = {
    "Cut (Fat Loss)": "cut",
    "Maintain (Body Recomposition)": "maintain",
    "Bulk (Muscle Gain)": "bulk"
}

# Dietary preferences
DIETARY_PREFERENCES = [
    "No Restrictions",
    "Vegetarian",
    "Vegan",
    "Gluten-Free",
    "Dairy-Free",
    "Keto",
    "Paleo",
    "Mediterranean"
]

# Equipment options
EQUIPMENT_OPTIONS = [
    "Dumbbells",
    "Barbell",
    "Resistance Bands",
    "Pull-up Bar",
    "Kettlebells",
    "Cable Machine",
    "Full Gym Access",
    "Bodyweight Only"
]

# Sex options
SEX_OPTIONS = ["Male", "Female"]

# Grocery categorization keywords
GROCERY_KEYWORDS = {
    "Proteins": [
        "chicken", "turkey", "beef", "pork", "lamb", "steak", "ground beef",
        "salmon", "tuna", "cod", "tilapia", "shrimp", "fish",
        "eggs", "egg whites",
        "tofu", "tempeh", "seitan",
        "protein powder", "whey", "casein",
        "beans", "lentils", "chickpeas", "black beans"
    ],
    "Carbs": [
        "rice", "brown rice", "white rice", "jasmine rice", "basmati",
        "pasta", "noodles", "spaghetti",
        "bread", "whole wheat bread", "sourdough", "bagels", "wraps", "tortillas",
        "oats", "oatmeal", "quinoa", "couscous", "barley",
        "potatoes", "sweet potatoes", "yams",
        "cereal", "granola"
    ],
    "Vegetables": [
        "broccoli", "spinach", "kale", "lettuce", "arugula", "mixed greens",
        "carrots", "bell peppers", "peppers", "onions", "garlic", "ginger",
        "tomatoes", "cucumbers", "celery", "zucchini", "squash",
        "cauliflower", "brussels sprouts", "asparagus", "green beans",
        "mushrooms", "eggplant", "cabbage"
    ],
    "Fruits": [
        "bananas", "apples", "oranges", "berries", "strawberries", "blueberries",
        "raspberries", "blackberries", "grapes", "melon", "watermelon",
        "pineapple", "mango", "papaya", "kiwi", "pears", "peaches", "plums",
        "avocado", "avocados", "lemon", "lemons", "lime", "limes"
    ],
    "Dairy": [
        "milk", "whole milk", "skim milk", "almond milk", "oat milk", "soy milk",
        "yogurt", "greek yogurt", "cottage cheese", "cheese", "cheddar",
        "mozzarella", "parmesan", "feta", "cream cheese",
        "butter", "ghee"
    ],
    "Fats": [
        "olive oil", "coconut oil", "vegetable oil", "avocado oil",
        "nuts", "almonds", "walnuts", "cashews", "pecans", "peanuts",
        "nut butter", "peanut butter", "almond butter",
        "seeds", "chia seeds", "flax seeds", "pumpkin seeds", "sunflower seeds"
    ],
    "Pantry": [
        "salt", "pepper", "spices", "herbs", "seasoning",
        "flour", "sugar", "honey", "maple syrup",
        "soy sauce", "hot sauce", "ketchup", "mustard", "mayo", "mayonnaise",
        "vinegar", "balsamic", "salsa", "hummus",
        "canned", "stock", "broth", "bouillon",
        "baking powder", "baking soda", "vanilla", "cinnamon"
    ]
}

