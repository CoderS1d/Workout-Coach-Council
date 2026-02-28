"""
Demo data seeder - Inserts sample workout plans into database without calling LLM.
Run this script to populate the app with realistic demo data for testing.
"""
import os
import sys
from datetime import datetime, timedelta
import uuid

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from feedback.store import (
    init_db, create_user, save_run, save_ratings, save_adherence
)


# Sample workout plans
DEMO_PLANS = [
    {
        "profile": {
            "sex": "Male",
            "age": 30,
            "weight_kg": 75.0,
            "height_cm": 175.0,
            "goal_display": "Build Muscle (Bulk)",
            "goal": "bulk",
            "activity_display": "Moderately Active (3-5 days/week)",
            "activity_multiplier": 1.55,
            "days_per_week": 4,
            "session_duration_min": 60,
            "dietary_preferences": ["No Restrictions"],
            "equipment": ["Dumbbells", "Barbell", "Resistance Bands"],
            "user_context": "Intermediate lifter looking to add muscle mass",
            "special_needs": "None"
        },
        "macros": {
            "calories": 2800,
            "protein_g": 150,
            "carbs_g": 350,
            "fat_g": 93
        },
        "judge_final": """# 💪 4-Day Muscle Building Split

## Overview
This program focuses on progressive overload with compound movements to maximize muscle growth. Each session targets specific muscle groups with optimal volume and intensity.

## Weekly Schedule

### Monday - Upper Body Push
- Barbell Bench Press: 4x8-10
- Dumbbell Shoulder Press: 3x10-12
- Incline Dumbbell Press: 3x10-12
- Lateral Raises: 3x12-15
- Tricep Dips: 3x10-12
- Overhead Tricep Extension: 3x12-15

### Wednesday - Lower Body
- Barbell Squat: 4x8-10
- Romanian Deadlift: 3x10-12
- Bulgarian Split Squats: 3x10-12 each leg
- Leg Curls: 3x12-15
- Calf Raises: 4x15-20
- Plank: 3x60s

### Friday - Upper Body Pull
- Barbell Rows: 4x8-10
- Pull-ups: 3xAMAP
- Dumbbell Rows: 3x10-12
- Face Pulls: 3x15-20
- Barbell Curls: 3x10-12
- Hammer Curls: 3x12-15

### Saturday - Full Body
- Deadlift: 4x6-8
- Overhead Press: 3x8-10
- Front Squat: 3x8-10
- Dumbbell Bench Press: 3x10-12
- Resistance Band Pull-aparts: 3x20
- Ab Wheel Rollouts: 3x10-15

## Nutrition Guidelines
- **Daily Calories**: 2,800 kcal
- **Protein**: 150g (2.0g/kg bodyweight)
- **Carbs**: 350g (focus pre/post workout)
- **Fat**: 93g

**Meal Timing:**
- Pre-workout (1-2h before): Carbs + moderate protein
- Post-workout (within 1h): Protein + carbs for recovery
- Evening: Balanced meal with healthy fats

## Recovery
- Sleep 7-9 hours per night
- Hydrate: 3-4L water daily
- Active recovery: Light walking on rest days
- Stretch major muscle groups post-workout (10min)

## Progression
- Add weight when you hit top of rep range for all sets
- Increase by 2.5-5kg for upper body, 5-10kg for lower body
- Deload every 6-8 weeks (reduce weight by 40%)

## Notes
Track your workouts! Log weights, reps, and how you felt. Consistency is key - aim for 95% adherence rate.
""",
        "agent_replies": [
            {
                "agent_name": "Strength Coach",
                "content": "### Strength Training Recommendations\n\n**Philosophy**: Progressive overload with compound movements\n\n**4-Day Split**:\n- Day 1: Upper Push\n- Day 2: Lower Body\n- Day 3: Upper Pull\n- Day 4: Full Body\n\nFocus on 8-12 rep range for hypertrophy. Compound movements first, isolation last."
            },
            {
                "agent_name": "Nutritionist",
                "content": "### Nutrition Strategy for Muscle Gain\n\n**Caloric Surplus**: 2,800 kcal/day (+300-400 above TDEE)\n\n**Macros**:\n- Protein: 150g (2.0g/kg)\n- Carbs: 350g (primary energy)\n- Fat: 93g (hormone production)\n\n**Meal Frequency**: 4-5 meals per day\n\n**Sample Grocery List**:\n- Proteins: Chicken, beef, eggs, Greek yogurt\n- Carbs: Rice, oats, sweet potato, whole wheat pasta\n- Fats: Avocado, nuts, olive oil\n- Veggies: Broccoli, spinach, bell peppers"
            },
            {
                "agent_name": "Recovery Coach",
                "content": "### Recovery Protocol\n\n**Sleep**: 7-9 hours critical for muscle growth\n\n**Hydration**: 3-4L water daily\n\n**Active Recovery**: Light cardio (walking) on rest days\n\n**Stretching**: 10min post-workout focusing on worked muscles\n\n**Stress Management**: Meditation or breathing exercises\n\n**Supplements** (optional):\n- Whey protein\n- Creatine monohydrate (5g daily)\n- Omega-3 (fish oil)"
            },
            {
                "agent_name": "Planner",
                "content": "### Weekly Workout Schedule\n\n**Structure**: 4 training days, 3 rest days\n\n- **Monday**: Upper Push (60min)\n- **Tuesday**: Rest/Active Recovery\n- **Wednesday**: Lower Body (60min)\n- **Thursday**: Rest\n- **Friday**: Upper Pull (60min)\n- **Saturday**: Full Body (60min)\n- **Sunday**: Complete Rest\n\n**Equipment Needed**: Barbell, dumbbells, resistance bands, pull-up bar\n\n**Time Commitment**: 4 hours per week"
            }
        ],
        "ratings": {
            "Strength Coach": 5,
            "Nutritionist": 4,
            "Recovery Coach": 4,
            "Planner": 5,
            "Judge": 5
        },
        "best_choice": "Strength Coach",
        "adherence": {
            "Monday": True,
            "Wednesday": True,
            "Friday": True,
            "Saturday": False
        }
    },
    {
        "profile": {
            "sex": "Female",
            "age": 28,
            "weight_kg": 62.0,
            "height_cm": 165.0,
            "goal_display": "Lose Fat (Cut)",
            "goal": "cut",
            "activity_display": "Lightly Active (1-3 days/week)",
            "activity_multiplier": 1.375,
            "days_per_week": 3,
            "session_duration_min": 45,
            "dietary_preferences": ["Vegetarian"],
            "equipment": ["Dumbbells", "Yoga Mat"],
            "user_context": "Beginner looking to lose fat while maintaining muscle",
            "special_needs": "Lower back sensitivity"
        },
        "macros": {
            "calories": 1600,
            "protein_g": 124,
            "carbs_g": 150,
            "fat_g": 53
        },
        "judge_final": """# 🔥 3-Day Fat Loss & Toning Program

## Overview
This program combines strength training with strategic cardio for fat loss while preserving lean muscle. Low-impact exercises accommodate lower back sensitivity.

## Weekly Schedule

### Monday - Full Body Strength
**Warm-up** (5min): Light cardio
- Goblet Squats: 3x12-15
- Dumbbell Romanian Deadlift: 3x12-15
- Push-ups (modified if needed): 3x10-15
- Dumbbell Rows: 3x12-15
- Plank: 3x30-45s
**Cooldown** (5min): Stretching

### Wednesday - Upper Body + Core
**Warm-up** (5min): Arm circles, shoulder rolls
- Dumbbell Shoulder Press: 3x12-15
- Dumbbell Chest Press: 3x12-15
- Dumbbell Bicep Curls: 3x12-15
- Tricep Kickbacks: 3x12-15
- Bird Dogs: 3x10 each side
- Dead Bug: 3x10 each side
**Cooldown** (5min): Upper body stretches

### Friday - Lower Body + Cardio Finisher
**Warm-up** (5min): Leg swings, hip circles
- Dumbbell Lunges: 3x10 each leg
- Glute Bridges: 3x15-20
- Wall Sits: 3x45-60s
- Calf Raises: 3x20
- Side Plank: 3x30s each side
**Cardio Finisher** (10min): Brisk walking or light cycling
**Cooldown** (5min): Lower body stretches

## Nutrition Guidelines
- **Daily Calories**: 1,600 kcal (moderate deficit)
- **Protein**: 124g (2.0g/kg bodyweight - preserve muscle)
- **Carbs**: 150g (prioritize around workouts)
- **Fat**: 53g (essential for hormones)

**Vegetarian Protein Sources:**
- Greek yogurt, cottage cheese, eggs
- Tofu, tempeh, edamame
- Lentils, chickpeas, black beans
- Protein powder (pea or whey)

**Meal Structure:**
- Breakfast: High protein (eggs, Greek yogurt)
- Lunch: Balanced (grain, protein, veggies)
- Snack: Protein-focused
- Dinner: Lighter (protein + veggies)

## Recovery & Lifestyle
- **Sleep**: 7-8 hours for fat loss hormones
- **Hydration**: 2.5-3L water daily
- **Steps**: Aim for 8,000-10,000 daily
- **Stress**: Practice yoga or meditation
- **Non-Exercise Activity**: Stay generally active

## Lower Back Care
- Avoid heavy loaded spinal flexion
- Engage core before all exercises
- Don't push through pain
- Focus on form over weight
- Use yoga mat for floor exercises

## Progress Tracking
- Weekly weigh-ins (same day/time)
- Progress photos every 2 weeks
- Measure waist, hips, thighs monthly
- Track energy levels and mood
- Aim for 0.5-1kg loss per week

## Notes
Consistency beats perfection. Aim for 90%+ adherence. Track your food intake for first 2 weeks to understand portions.
""",
        "agent_replies": [
            {
                "agent_name": "Strength Coach",
                "content": "### Beginner-Friendly Fat Loss Training\n\n**Approach**: Full-body workouts 3x per week with higher reps (12-15)\n\n**Exercise Selection**: \n- Low-impact movements for lower back\n- Compound exercises for efficiency\n- Bodyweight + light dumbbells\n\n**Progression**: Focus on form first, then add weight gradually"
            },
            {
                "agent_name": "Nutritionist",
                "content": "### Vegetarian Fat Loss Nutrition\n\n**Caloric Deficit**: 1,600 kcal/day (400-500 below TDEE)\n\n**High Protein**: 124g daily to preserve muscle\n\n**Vegetarian Protein Sources**:\n- Eggs, Greek yogurt, cottage cheese\n- Tofu, tempeh, seitan\n- Legumes (lentils, chickpeas)\n- Protein supplements\n\n**Fiber**: 25-30g daily for satiety\n\n**Meal Timing**: Spread protein across 4 meals"
            },
            {
                "agent_name": "Recovery Coach",
                "content": "### Recovery for Fat Loss\n\n**Sleep Priority**: 7-8 hours for hormone regulation\n\n**Stress Management**: High stress = cortisol = fat retention\n\n**Active Recovery**: Daily walks (8k+ steps)\n\n**Lower Back Care**:\n- Cat-cow stretches daily\n- Child's pose after workouts\n- Avoid loaded spinal flexion\n\n**Lifestyle**: Stay generally active throughout day"
            },
            {
                "agent_name": "Planner",
                "content": "### 3-Day Training Schedule\n\n**Structure**: Mon/Wed/Fri training, other days active recovery\n\n- **Monday**: Full Body (45min)\n- **Tuesday**: Rest + 30min walk\n- **Wednesday**: Upper Body + Core (45min)\n- **Thursday**: Rest + yoga\n- **Friday**: Lower Body + Cardio (45min)\n- **Weekend**: Active (hiking, cycling, etc.)\n\n**Equipment**: Dumbbells (5-10kg), yoga mat\n\n**Total Weekly Time**: ~3 hours structured + daily activity"
            }
        ],
        "ratings": {
            "Strength Coach": 4,
            "Nutritionist": 5,
            "Recovery Coach": 4,
            "Planner": 4,
            "Judge": 4
        },
        "best_choice": "Nutritionist",
        "adherence": {
            "Monday": True,
            "Wednesday": True,
            "Friday": True
        }
    },
    {
        "profile": {
            "sex": "Male",
            "age": 35,
            "weight_kg": 82.0,
            "height_cm": 180.0,
            "goal_display": "Maintain (Body Recomposition)",
            "goal": "maintain",
            "activity_display": "Very Active (6-7 days/week)",
            "activity_multiplier": 1.725,
            "days_per_week": 5,
            "session_duration_min": 60,
            "dietary_preferences": ["High Protein", "Low Carb"],
            "equipment": ["Full Gym Access"],
            "user_context": "Advanced lifter maintaining physique, desk job",
            "special_needs": "None"
        },
        "macros": {
            "calories": 2600,
            "protein_g": 164,
            "carbs_g": 260,
            "fat_g": 87
        },
        "judge_final": """# ⚖️ 5-Day Body Recomposition Split

## Overview
Advanced training split for simultaneous fat loss and muscle maintenance. High frequency with strategic volume distribution.

## Weekly Schedule

### Monday - Push (Chest, Shoulders, Triceps)
- Bench Press: 5x5 (heavy)
- Incline Dumbbell Press: 3x8-10
- Cable Flyes: 3x12-15
- Military Press: 4x6-8
- Lateral Raises: 4x12-15
- Tricep Rope Pushdowns: 3x12-15
- Overhead Tricep Extension: 3x12-15

### Tuesday - Pull (Back, Biceps, Rear Delts)
- Deadlift: 5x5 (heavy)
- Pull-ups: 4xAMAP
- Cable Rows: 3x10-12
- Lat Pulldowns: 3x12-15
- Face Pulls: 4x15-20
- Barbell Curls: 3x10-12
- Hammer Curls: 3x12-15

### Wednesday - Legs (Quads, Hamstrings, Glutes)
- Back Squat: 5x5 (heavy)
- Romanian Deadlift: 3x8-10
- Leg Press: 3x12-15
- Leg Curls: 3x12-15
- Bulgarian Split Squats: 3x10 each
- Calf Raises: 4x15-20
- Abs: Weighted Crunches 3x15

### Thursday - Active Recovery
- 30min moderate cardio (rowing or cycling)
- Yoga or stretching routine (20min)
- Mobility work for tight areas
- Sauna or foam rolling session

### Friday - Upper Body Power
- Overhead Press: 5x5
- Weighted Dips: 4x8-10
- Barbell Rows: 4x8-10
- Chest-Supported Rows: 3x12-15
- Shrugs: 3x15-20
- Cable Curls: 3x12-15
- Planks: 3x60s

### Saturday - Accessories + Conditioning
- Goblet Squats: 3x15
- Dumbbell RDLs: 3x15
- Incline Dumbbell Bench: 3x12
- Cable Flyes: 3x15
- Lateral Raises: 4x15
- 15min HIIT cardio finisher
- Core circuit: 4 rounds

### Sunday - Complete Rest
Active lifestyle (walking, light swimming) but no structured training

## Nutrition Strategy
- **Calories**: 2,600 kcal (at maintenance)
- **Protein**: 164g (2.0g/kg - high for recomp)
- **Carbs**: 260g (moderate, cycled around training)
- **Fat**: 87g

**Carb Cycling**:
- Training days: 280g carbs (higher)
- Rest days: 240g carbs (lower)
- Protein and fat consistent daily

**Meal Timing**:
- Pre-workout: 40g carbs, 20g protein
- Post-workout: 50g carbs, 30g protein
- Evening: Lower carb, higher fat

**Sample Day**:
1. Breakfast: Eggs + oatmeal + berries
2. Lunch: Grilled chicken, rice, vegetables
3. Pre-workout: Protein shake + banana
4. Post-workout: Protein shake + rice cakes
5. Dinner: Salmon, sweet potato, broccoli
6. Snack: Greek yogurt + almonds

## Recovery & Lifestyle
- **Sleep**: 8 hours minimum (critical for recovery at this volume)
- **Hydration**: 4L water daily
- **Supplements**:
  - Creatine (5g daily)
  - Omega-3 (2-3g daily)
  - Vitamin D (2000 IU)
  - Magnesium before bed
- **Desk Job Strategies**:
  - Stand/walk every hour
  - Desk stretches for hip flexors
  - Evening mobility routine (10min)
- **Deload**: Every 6 weeks reduce volume by 40%

## Tracking & Adjustments
- **Weekly**: Body weight (same day/time)
- **Bi-weekly**: Progress photos, measurements
- **Monthly**: Body composition scan if available
- **Adjust calories**: ±100-200 based on progress
- **Performance metrics**: Log all lifts, aim for progressive overload

## Notes
At this training volume, recovery is paramount. Don't skip Thursday's active recovery. If feeling burnt out, take an extra rest day. Quality > quantity.
""",
        "agent_replies": [
            {
                "agent_name": "Strength Coach",
                "content": "### Advanced Recomp Training\n\n**5-Day Split**:\n- Push/Pull/Legs foundation\n- Power day for strength\n- Accessory day for volume\n- Active recovery integrated\n\n**Intensity**: Mix of heavy (5x5) and moderate (3x10-12)\n\n**Volume**: ~20-25 sets per muscle group per week\n\n**Progression**: Add weight or reps weekly"
            },
            {
                "agent_name": "Nutritionist",
                "content": "### Recomp Nutrition (High Protein, Moderate Carb)\n\n**Maintenance Calories**: 2,600 kcal\n\n**Macros**:\n- Protein: 164g (2.0g/kg)\n- Carbs: 260g (cycled around training)\n- Fat: 87g\n\n**Strategy**: Eat at maintenance, let training drive body composition changes\n\n**Carb Cycling**: Higher on training days, lower on rest days\n\n**Protein Distribution**: 30-40g per meal (5 meals)"
            },
            {
                "agent_name": "Recovery Coach",
                "content": "### High-Volume Recovery Protocol\n\n**Sleep**: Non-negotiable 8 hours\n\n**Active Recovery**: Thursday dedicated session\n\n**Mobility**: Daily 10min routine for desk job\n\n**Supplements**:\n- Creatine for performance\n- Omega-3 for inflammation\n- Magnesium for sleep\n\n**Stress Management**: At this volume, stress management critical\n\n**Deload**: Scheduled every 6 weeks"
            },
            {
                "agent_name": "Planner",
                "content": "### 5-Day Advanced Split\n\n**Weekly Structure**:\n- Mon: Push (60min)\n- Tue: Pull (60min)\n- Wed: Legs (60min)\n- Thu: Active Recovery (50min)\n- Fri: Upper Power (60min)\n- Sat: Accessories + Conditioning (60min)\n- Sun: Complete Rest\n\n**Total Weekly Training**: 5.5 hours structured + active lifestyle\n\n**Equipment**: Full gym access required\n\n**Commitment Level**: High - requires consistency"
            }
        ],
        "ratings": {
            "Strength Coach": 5,
            "Nutritionist": 5,
            "Recovery Coach": 5,
            "Planner": 4,
            "Judge": 5
        },
        "best_choice": "Judge",
        "adherence": {
            "Monday": True,
            "Tuesday": True,
            "Wednesday": True,
            "Thursday": True,
            "Friday": True,
            "Saturday": False
        }
    }
]


def seed_demo_data():
    """Seed the database with demo workout plans and users."""
    print("🌱 Starting demo data seeding...")
    
    # Initialize database
    print("📊 Initializing database...")
    init_db()
    
    # Create demo users
    demo_users = [
        ("demo_user", "password123"),
        ("test_user", "testpass456")
    ]
    
    print("\n👤 Creating demo users...")
    for username, password in demo_users:
        if create_user(username, password):
            print(f"  ✅ Created user: {username}")
        else:
            print(f"  ℹ️  User already exists: {username}")
    
    # Insert demo plans for demo_user
    print("\n📋 Inserting demo workout plans...")
    for i, plan_data in enumerate(DEMO_PLANS, 1):
        # Generate unique run ID
        run_id = str(uuid.uuid4())
        
        # Calculate timestamp (spread over last 3 weeks)
        days_ago = (len(DEMO_PLANS) - i) * 7
        timestamp = (datetime.now() - timedelta(days=days_ago)).isoformat()
        
        # Build result structure
        result = {
            "run_id": run_id,
            "timestamp": timestamp,
            "profile": plan_data["profile"],
            "macros": plan_data["macros"],
            "judge_final": plan_data["judge_final"],
            "agent_replies": plan_data["agent_replies"]
        }
        
        # Save run
        if save_run(result, username="demo_user"):
            print(f"  ✅ Saved plan {i}/{len(DEMO_PLANS)}: {plan_data['profile']['goal_display']}")
            
            # Save ratings
            if save_ratings(run_id, plan_data["ratings"], plan_data["best_choice"]):
                print(f"     ⭐ Added ratings")
            
            # Save adherence
            if save_adherence(run_id, plan_data["adherence"]):
                print(f"     ✅ Added adherence tracking")
        else:
            print(f"  ❌ Failed to save plan {i}")
    
    print("\n✨ Demo data seeding complete!")
    print(f"\n🎯 You can now login with:")
    print(f"   Username: demo_user")
    print(f"   Password: password123")
    print(f"\n📊 {len(DEMO_PLANS)} workout plans have been added with ratings and adherence data.")


if __name__ == "__main__":
    seed_demo_data()
