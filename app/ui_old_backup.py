"""
Workout Coach Council - AI-powered personalized workout planning.
"""
import streamlit as st
import os
from datetime import datetime
from dotenv import load_dotenv

from council.llm import LLMClient
from council.schema import Message
from council.orchestrator import run_week_plan
from fitness.macros import mifflin_st_jeor_tdee, macro_targets, adjust_calories_for_goal
from fitness.grocery import generate_grocery_list, format_grocery_markdown
from fitness.templates import (
    ACTIVITY_LEVELS, FITNESS_GOALS, DIETARY_PREFERENCES, 
    EQUIPMENT_OPTIONS, SEX_OPTIONS
)
from feedback.store import (
    save_run, save_ratings, save_adherence,
    list_recent_runs, load_run, get_ratings, get_adherence,
    create_user, verify_user, save_user_profile, load_user_profile
)

# Load environment variables
load_dotenv()


# Helper function to generate unique widget keys
def k(name):
    """Generate unique widget key with prefix."""
    return f"wcc_{name}"


# Modern CSS styling
MODERN_CSS = """
<style>
/* Hide default Streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Animated gradient background */
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
}

/* Premium card styling */
.premium-card {
    background: linear-gradient(145deg, #1a1f35 0%, #0f1419 100%);
    border-radius: 12px;
    padding: 1.5rem;
    border: 1px solid rgba(124, 58, 237, 0.3);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    margin-bottom: 1rem;
}

/* Pill tags */
.pill-tag {
    display: inline-block;
    background: linear-gradient(135deg, #7C3AED 0%, #5B21B6 100%);
    color: white;
    padding: 0.4rem 1rem;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
    margin: 0.25rem;
    box-shadow: 0 2px 8px rgba(124, 58, 237, 0.4);
}

/* Gradient judge card */
.judge-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 15px;
    padding: 2rem;
    margin: 1.5rem 0;
    box-shadow: 0 8px 32px rgba(124, 58, 237, 0.5);
    animation: fadeIn 0.6s ease-out;
}

/* Chat-like agent panels */
.agent-panel {
    background: linear-gradient(145deg, #1e2534 0%, #151922 100%);
    border-left: 4px solid #7C3AED;
    border-radius: 10px;
    padding: 1.25rem;
    margin: 1rem 0;
    box-shadow: 0 3px 15px rgba(0, 0, 0, 0.2);
}

.agent-name {
    color: #7C3AED;
    font-weight: 700;
    font-size: 1.1rem;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
}

/* Coach notes panel */
.coach-notes {
    background: linear-gradient(145deg, #1a1f35 0%, #0f1419 100%);
    border-radius: 12px;
    padding: 1.5rem;
    border: 2px solid rgba(124, 58, 237, 0.4);
    position: sticky;
    top: 1rem;
    box-shadow: 0 8px 30px rgba(124, 58, 237, 0.3);
}

/* Enhanced buttons */
.stButton > button {
    border-radius: 10px;
    padding: 0.75rem 1.5rem;
    font-weight: 600;
    border: none;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(124, 58, 237, 0.3);
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 25px rgba(124, 58, 237, 0.5);
}

/* Input fields */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    border-radius: 10px;
    border: 2px solid rgba(124, 58, 237, 0.3);
    background: #0f1419;
    transition: all 0.3s ease;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #7C3AED;
    box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.15);
}

/* Hero section */
.hero-section {
    background: linear-gradient(-45deg, #1a1a2e, #16213e, #0f3460, #533483);
    background-size: 400% 400%;
    animation: gradientShift 15s ease infinite;
    padding: 3.5rem 2rem;
    border-radius: 20px;
    margin-bottom: 2rem;
    text-align: center;
    box-shadow: 0 20px 60px rgba(124, 58, 237, 0.3);
}

.hero-title {
    font-size: 3.5rem;
    font-weight: 800;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -1px;
}

.hero-subtitle {
    color: #e0e7ff;
    font-size: 1.3rem;
    margin: 1rem 0 0 0;
    font-weight: 400;
}

.feature-icons {
    display: flex;
    justify-content: center;
    gap: 2rem;
    margin-top: 2rem;
}

.feature-icon {
    font-size: 2.5rem;
    animation: float 3s ease-in-out infinite;
}

.feature-icon:nth-child(2) { animation-delay: 0.5s; }
.feature-icon:nth-child(3) { animation-delay: 1s; }
.feature-icon:nth-child(4) { animation-delay: 1.5s; }

/* Header with pills */
.header-with-pills {
    background: linear-gradient(135deg, #1a1f35 0%, #0f1419 100%);
    border-radius: 15px;
    padding: 2rem;
    margin-bottom: 2rem;
    border: 1px solid rgba(124, 58, 237, 0.3);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.4);
}

.header-title {
    color: white;
    font-size: 2.2rem;
    font-weight: 800;
    margin: 0 0 0.5rem 0;
}

.header-subtitle {
    color: #9CA3AF;
    font-size: 1rem;
    margin: 0 0 1rem 0;
}
</style>
"""


def show_login_page():
    """Display login/signup page with modern animated design."""
    
    # Inject modern CSS
    st.markdown(MODERN_CSS, unsafe_allow_html=True)
    
    # Hero section
    st.markdown(
        """
        <div class="hero-section">
            <h1 class="hero-title">Workout Coach Council</h1>
            <p class="hero-subtitle">AI-Powered Multi-Agent Fitness Planning</p>
            <div class="feature-icons">
                <span class="feature-icon">🏋️</span>
                <span class="feature-icon">🧠</span>
                <span class="feature-icon">🍽️</span>
                <span class="feature-icon">💪</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    col1, col2, col3 = st.columns([1, 2.5, 1])
    
    with col2:
        st.markdown('<p class="welcome-text">Get Started</p>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["🔐 Login", "📝 Sign Up", "👻 Guest Mode"])
        
        with tab1:
            st.markdown("")  # Spacing
            st.markdown("#### 🎯 Welcome Back")
            st.caption("Access your personalized profile and workout history")
            st.markdown("")
            
            login_username = st.text_input("Username", key=k("login_username"), placeholder="Enter your username")
            login_password = st.text_input("Password", type="password", key=k("login_password"), placeholder="Enter your password")
            
            st.markdown("")
            if st.button("🚀 Login", type="primary", use_container_width=True, key=k("login_btn")):
                if not login_username or not login_password:
                    st.error("⚠️ Please enter both username and password")
                elif verify_user(login_username, login_password):
                    st.session_state['authenticated'] = True
                    st.session_state['username'] = login_username
                    st.session_state['guest_mode'] = False
                    st.success(f"✅ Welcome back, {login_username}!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password")
        
        with tab2:
            st.markdown("")  # Spacing
            st.markdown("#### ✨ Create Your Account")
            st.caption("Join to save your progress and get personalized recommendations")
            st.markdown("")
            
            signup_username = st.text_input("Choose Username", key=k("signup_username"), placeholder="At least 3 characters")
            signup_password = st.text_input("Choose Password", type="password", key=k("signup_password"), placeholder="At least 6 characters")
            signup_confirm = st.text_input("Confirm Password", type="password", key=k("signup_confirm"), placeholder="Re-enter password")
            
            st.markdown("")
            if st.button("📝 Create Account", type="primary", use_container_width=True, key=k("signup_btn")):
                if not signup_username or not signup_password:
                    st.error("⚠️ Please fill in all fields")
                elif len(signup_username) < 3:
                    st.error("⚠️ Username must be at least 3 characters")
                elif len(signup_password) < 6:
                    st.error("⚠️ Password must be at least 6 characters")
                elif signup_password != signup_confirm:
                    st.error("⚠️ Passwords do not match")
                elif create_user(signup_username, signup_password):
                    st.success("✅ Account created successfully! Please login.")
                    st.balloons()
                else:
                    st.error("❌ Username already exists. Please choose another.")
        
        with tab3:
            st.markdown("")  # Spacing
            st.markdown("#### 🚀 Try Without Commitment")
            st.caption("Explore all features instantly—no registration required")
            st.markdown("")
            
            st.info("""
            **Guest Mode Features:**
            - ✅ Full access to AI workout planning
            - ✅ Macro calculator and grocery lists
            - ✅ All fitness agents available
            - ⚠️ Progress and plans won't be saved
            """)
            
            st.markdown("")
            if st.button("👻 Continue as Guest", use_container_width=True, key=k("guest_btn"), type="primary"):
                st.session_state['authenticated'] = True
                st.session_state['username'] = None
                st.session_state['guest_mode'] = True
                st.rerun()
        
        # Footer
        st.markdown("")
        st.markdown("")
        st.markdown(
            """
            <div style="text-align: center; padding: 2rem 0; color: #6B7280;">
                <p style="margin: 0;">Powered by AI Agents · Built with ❤️ for Fitness Enthusiasts</p>
            </div>
            """,
            unsafe_allow_html=True
        )


def main_app():
    """Main application after authentication."""
    username = st.session_state.get('username')
    guest_mode = st.session_state.get('guest_mode', False)
    
    # Custom CSS for main app
    st.markdown(
        """
        <style>
        /* Header animations */
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        .app-header {
            background: linear-gradient(-45deg, #1a1a2e, #16213e, #0f3460, #533483);
            background-size: 400% 400%;
            animation: gradientShift 15s ease infinite;
            padding: 2rem;
            border-radius: 15px;
            margin-bottom: 2rem;
            box-shadow: 0 10px 40px rgba(124, 58, 237, 0.3);
        }
        
        .app-title {
            color: white;
            margin: 0;
            font-size: 2.5rem;
            font-weight: 800;
            letter-spacing: -0.5px;
        }
        
        .app-subtitle {
            color: #E5E7EB;
            margin: 0.5rem 0 0 0;
            font-size: 1.1rem;
            font-weight: 400;
        }
        
        /* Improved buttons */
        .stButton > button {
            border-radius: 10px;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(124, 58, 237, 0.4);
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    # Header
    st.markdown(
        """
        <div class="app-header">
            <h1 class="app-title">💪 Workout Coach Council</h1>
            <p class="app-subtitle">AI-powered personalized workout planning with multi-agent intelligence</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Load user profile defaults if logged in
    user_profile = {}
    if not guest_mode and username:
        user_profile = load_user_profile(username) or {}
    
    # Sidebar - User Profile
    with st.sidebar:
        # Show user status with custom styling
        if guest_mode:
            st.markdown(
                """
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 1rem; border-radius: 10px; text-align: center; margin-bottom: 1rem;">
                    <p style="color: white; margin: 0; font-weight: 600;">👻 Guest Mode</p>
                    <p style="color: #E5E7EB; margin: 0.25rem 0 0 0; font-size: 0.85rem;">Data not saved</p>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 1rem; border-radius: 10px; text-align: center; margin-bottom: 1rem;">
                    <p style="color: white; margin: 0; font-weight: 600;">👤 {username}</p>
                    <p style="color: #E5E7EB; margin: 0.25rem 0 0 0; font-size: 0.85rem;">Logged In</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
                # Clear session state
                st.session_state['authenticated'] = False
                st.session_state['username'] = None
                st.session_state['guest_mode'] = False
                st.session_state['last_run'] = None
                st.rerun()
        
        st.markdown("---")
        st.markdown("### 👤 Your Profile")
        
        sb_sex = st.selectbox(
            "Sex",
            SEX_OPTIONS,
            index=SEX_OPTIONS.index(user_profile.get('sex', 'Male')),
            key="sb_sex"
        )
        
        col_age, col_weight = st.columns(2)
        with col_age:
            sb_age = st.number_input(
                "Age",
                min_value=15,
                max_value=100,
                value=int(user_profile.get('age', 30)),
                key="sb_age"
            )
        with col_weight:
            sb_weight = st.number_input(
                "Weight (kg)",
                min_value=40.0,
                max_value=200.0,
                value=float(user_profile.get('weight_kg', 70.0)),
                step=0.5,
                key="sb_weight"
            )
        
        sb_height = st.number_input(
            "Height (cm)",
            min_value=120.0,
            max_value=230.0,
            value=float(user_profile.get('height_cm', 170.0)),
            step=0.5,
            key="sb_height"
        )
        
        sb_goal_display = st.selectbox(
            "Fitness Goal",
            list(FITNESS_GOALS.keys()),
            index=list(FITNESS_GOALS.keys()).index(user_profile.get('goal_display', 'Maintain (Body Recomposition)')) if user_profile.get('goal_display') in FITNESS_GOALS.keys() else 1,
            key="sb_goal_display"
        )
        sb_goal = FITNESS_GOALS[sb_goal_display]
        
        sb_activity_display = st.selectbox(
            "Activity Level",
            list(ACTIVITY_LEVELS.keys()),
            index=list(ACTIVITY_LEVELS.keys()).index(user_profile.get('activity_display', 'Moderately Active (3-5 days/week)')) if user_profile.get('activity_display') in ACTIVITY_LEVELS.keys() else 2,
            key="sb_activity_display"
        )
        sb_activity = ACTIVITY_LEVELS[sb_activity_display]
        
        st.markdown("---")
        st.markdown("### 🎯 Preferences")
        
        sb_days = st.slider(
            "Workout Days per Week",
            min_value=2,
            max_value=7,
            value=int(user_profile.get('days_per_week', 4)),
            key="sb_days"
        )
        
        sb_duration = st.slider(
            "Session Duration (min)",
            min_value=20,
            max_value=120,
            value=int(user_profile.get('session_duration_min', 60)),
            step=10,
            key="sb_duration"
        )
        
        sb_diet = st.multiselect(
            "Dietary Preferences",
            DIETARY_PREFERENCES,
            default=user_profile.get('dietary_preferences', ['No Restrictions']),
            key="sb_diet"
        )
        
        sb_equipment = st.multiselect(
            "Available Equipment",
            EQUIPMENT_OPTIONS,
            default=user_profile.get('equipment', []),
            key="sb_equipment"
        )
        
        # Save Profile button for logged-in users
        if not guest_mode and username:
            if st.button("💾 Save Profile as Default", use_container_width=True, key="save_profile_btn"):
                profile_to_save = {
                    'sex': sb_sex,
                    'age': sb_age,
                    'weight_kg': sb_weight,
                    'height_cm': sb_height,
                    'goal_display': sb_goal_display,
                    'activity_display': sb_activity_display,
                    'days_per_week': sb_days,
                    'session_duration_min': sb_duration,
                    'dietary_preferences': sb_diet,
                    'equipment': sb_equipment
                }
                if save_user_profile(username, profile_to_save):
                    st.toast("✅ Profile saved!", icon="✅")
                else:
                    st.error("Failed to save profile")
        
        st.markdown("---")
        st.markdown("### 🤖 LLM Settings")
        
        llm_provider = st.selectbox(
            "Provider",
            ["ollama"],
            index=0,
            disabled=True,
            key="llm_provider",
            help="Currently only Ollama is supported. DeepSeek coming soon!"
        )
        
        llm_model = st.text_input(
            "Model",
            value=os.getenv("DEFAULT_MODEL_OLLAMA", "llama3.1:8b"),
            key="llm_model",
            help="Ollama model name (e.g., llama3.1:8b, mistral)"
        )
        
        llm_temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=float(os.getenv("DEFAULT_TEMPERATURE", "0.3")),
            step=0.1,
            key="llm_temperature",
            help="Lower = more focused, Higher = more creative"
        )
        
        if st.button("🧪 Test LLM", use_container_width=True):
            with st.spinner("Testing connection..."):
                try:
                    client = LLMClient(provider=llm_provider)
                    result = client.self_test(model=llm_model)
                    st.success(f"✅ Connection successful!\n\nResponse: **{result}**")
                except Exception as e:
                    st.error(f"Connection failed:\n\n{str(e)}")
        
        st.markdown("---")
        st.markdown("### 📚 Plan History")
        
        # List recent runs (only for logged-in users)
        if not guest_mode and username:
            recent_runs = list_recent_runs(limit=10, username=username)
            
            if recent_runs:
                for run_id, ts, description in recent_runs:
                    # Create a unique button for each run
                    button_key = f"hist_load_{run_id[:8]}"
                    if st.button(f"📋 {description}", key=button_key, use_container_width=True):
                        loaded_run = load_run(run_id)
                        if loaded_run:
                            st.session_state['last_run'] = loaded_run
                            st.session_state['viewing_history'] = True
                            st.rerun()
                    st.caption(f"{ts} - ID: {run_id[:8]}")
            else:
                st.caption("No previous plans. Generate your first plan!")
        else:
            st.caption("👻 History not available in guest mode")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 🏋️ Generate Your Plan")
        
        # Plan generation card
        with st.container():
            st.markdown(
                """
                <div style="background-color: #111A2E; padding: 1.5rem; 
                            border-radius: 8px; border: 1px solid #7C3AED;">
                """,
                unsafe_allow_html=True
            )
            
            main_user_context = st.text_area(
                "Tell us about yourself",
                placeholder="e.g., I'm a 30-year-old looking to build strength and improve cardio...",
                height=100,
                key="main_user_context"
            )
            
            main_special_needs = st.text_input(
                "Any injuries or special considerations?",
                placeholder="e.g., lower back pain, knee issues...",
                key="main_special_needs"
            )
            
            if st.button("🚀 Generate Weekly Plan", type="primary", use_container_width=True, key="gen_plan_btn"):
                # Clear history viewing flag
                st.session_state['viewing_history'] = False
                
                with st.spinner("🤖 Consulting the AI Council... This may take 2-3 minutes..."):
                    try:
                        # Calculate macros first
                        tdee = mifflin_st_jeor_tdee(
                            sex=sb_sex,
                            age=sb_age,
                            height_cm=sb_height,
                            weight_kg=sb_weight,
                            activity_multiplier=sb_activity
                        )
                        target_calories = adjust_calories_for_goal(tdee, sb_goal)
                        macros = macro_targets(
                            goal=sb_goal,
                            weight_kg=sb_weight,
                            calories=target_calories
                        )
                        
                        # Build profile dict
                        profile = {
                            'sex': sb_sex,
                            'age': sb_age,
                            'weight_kg': sb_weight,
                            'height_cm': sb_height,
                            'goal_display': sb_goal_display,
                            'goal': sb_goal,
                            'activity_display': sb_activity_display,
                            'activity_multiplier': sb_activity,
                            'days_per_week': sb_days,
                            'session_duration_min': sb_duration,
                            'dietary_preferences': sb_diet,
                            'equipment': sb_equipment,
                            'user_context': main_user_context or 'No additional context provided.',
                            'special_needs': main_special_needs or 'None specified.'
                        }
                        
                        # Create LLM client
                        llm_client = LLMClient(provider=llm_provider)
                        
                        # Run orchestrator
                        result = run_week_plan(
                            profile=profile,
                            macros=macros,
                            llm=llm_client,
                            model=llm_model,
                            temperature=llm_temperature
                        )
                        
                        # Auto-save to database (only if not guest mode)
                        if not guest_mode:
                            save_run(result, username=username)
                        
                        # Store in session state
                        st.session_state['last_run'] = result
                        if guest_mode:
                            st.success("✅ Plan generated successfully! (Not saved - Guest Mode)")
                        else:
                            st.success("✅ Plan generated and saved successfully!")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ Error generating plan:\n\n{str(e)}")
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Results display
        if 'last_run' in st.session_state and st.session_state['last_run']:
            result = st.session_state['last_run']
            
            st.markdown("### 📋 Your Personalized Plan")
            
            # Display Judge's final synthesis in a highlighted card
            st.markdown(
                """
                <div style="background: linear-gradient(135deg, #7C3AED 0%, #5B21B6 100%); 
                            padding: 2rem; border-radius: 10px; margin-bottom: 2rem;">
                    <h2 style="color: white; margin: 0 0 1rem 0;">🎯 Final Weekly Plan</h2>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            st.markdown(result['judge_final'])
            
            # Generate and display grocery list
            st.markdown("---")
            st.markdown("### 🛒 Smart Grocery List")
            
            grocery_list = generate_grocery_list(result['judge_final'])
            
            # Display grocery list in columns
            cols_per_row = 3
            categories = list(grocery_list.keys())
            
            for i in range(0, len(categories), cols_per_row):
                cols = st.columns(cols_per_row)
                for j, col in enumerate(cols):
                    if i + j < len(categories):
                        category = categories[i + j]
                        items = grocery_list[category]
                        with col:
                            st.markdown(
                                f"""
                                <div style="background-color: #111A2E; padding: 1rem; 
                                            border-radius: 8px; border-left: 3px solid #7C3AED; 
                                            min-height: 200px;">
                                    <h4 style="color: #7C3AED; margin-top: 0;">{category}</h4>
                                    {"".join([f"<div style='color: #E5E7EB; margin: 0.3rem 0;'>• {item}</div>" for item in items])}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
            
            # Download button for printable routine
            st.markdown("---")
            
            # Build downloadable markdown
            download_content = f"""# 💪 Your Personalized Fitness Plan

**Generated**: {result['timestamp'][:19]}  
**Plan ID**: {result['run_id']}

---

## 📊 Profile Summary

- **Sex**: {result['profile'].get('sex', 'N/A')}
- **Age**: {result['profile'].get('age', 'N/A')} years
- **Weight**: {result['profile'].get('weight_kg', 'N/A')} kg
- **Height**: {result['profile'].get('height_cm', 'N/A')} cm
- **Goal**: {result['profile'].get('goal_display', 'N/A')}
- **Activity Level**: {result['profile'].get('activity_display', 'N/A')}
- **Workout Days**: {result['profile'].get('days_per_week', 'N/A')} days/week
- **Session Duration**: {result['profile'].get('session_duration_min', 'N/A')} minutes
- **Equipment**: {', '.join(result['profile'].get('equipment', [])) if result['profile'].get('equipment') else 'None specified'}
- **Dietary Preferences**: {', '.join(result['profile'].get('dietary_preferences', [])) if result['profile'].get('dietary_preferences') else 'No restrictions'}

---

## 🎯 Daily Macro Targets

- **Calories**: {int(result['macros'].get('calories', 0))} kcal/day
- **Protein**: {int(result['macros'].get('protein_g', 0))}g ({result['macros'].get('protein_g', 0) / result['profile'].get('weight_kg', 1):.1f}g/kg bodyweight)
- **Carbohydrates**: {int(result['macros'].get('carbs_g', 0))}g
- **Fat**: {int(result['macros'].get('fat_g', 0))}g

---

{result['judge_final']}

---

{format_grocery_markdown(grocery_list)}

---

## 📝 Notes

Use this plan as a guide. Listen to your body and adjust as needed. Track your progress weekly and celebrate small wins!

---

*Generated by Workout Coach Council - AI-powered fitness planning*
"""
            
            st.download_button(
                label="📄 Download Printable Routine",
                data=download_content,
                file_name=f"workout_plan_{result['run_id'][:8]}.md",
                mime="text/markdown",
                use_container_width=True,
                key="download_routine_btn"
            )
            
            st.markdown("---")
            st.markdown("### 🤖 Agent Contributions")
            st.caption("Expand to see detailed recommendations from each specialist")
            
            # Display individual agent replies in expanders
            for agent_reply in result['agent_replies']:
                with st.expander(f"📑 {agent_reply['agent_name']} Recommendations"):
                    st.markdown(agent_reply['content'])
            
            # Feedback and Adherence Section
            if not st.session_state.get('viewing_history', False):
                st.markdown("---")
                st.markdown("### 💬 Feedback & Progress")
                
                if guest_mode:
                    st.info("👻 Feedback and adherence tracking not available in guest mode. Create an account to track your progress!")
                else:
                    fb_col1, fb_col2 = st.columns(2)
                    
                    with fb_col1:
                        st.markdown("#### ⭐ Rate Each Agent")
                        st.caption("Rate the helpfulness of each agent's recommendations (1-5)")
                        
                        # Load existing ratings if any
                        existing_feedback = get_ratings(result['run_id'])
                        existing_ratings = existing_feedback.get('ratings', {})
                        existing_best = existing_feedback.get('best_choice', None)
                        
                        # Agent names for rating
                        agent_names = [reply['agent_name'] for reply in result['agent_replies']] + ['Judge']
                        
                        ratings = {}
                        for agent_name in agent_names:
                            default_val = existing_ratings.get(agent_name, 3)
                            ratings[agent_name] = st.slider(
                                agent_name,
                                min_value=1,
                                max_value=5,
                                value=default_val,
                                key=f"fb_rating_{agent_name}_{result['run_id'][:8]}"
                            )
                        
                        # Best choice
                        best_choice = st.radio(
                            "Which agent was most helpful?",
                            options=agent_names,
                            index=agent_names.index(existing_best) if existing_best in agent_names else 0,
                            key=f"fb_best_{result['run_id'][:8]}"
                        )
                    
                    with fb_col2:
                        st.markdown("#### ✅ Track Adherence")
                        st.caption("Check off completed workout days")
                        
                        # Extract workout days from the plan
                        # Parse day names from the plan (heuristic)
                        import re
                        day_pattern = r'(?:Day |### )(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Day \d+)'
                        judge_text = result.get('judge_final', '')
                        found_days = re.findall(day_pattern, judge_text, re.IGNORECASE)
                        
                        # Dedupe while preserving order
                        workout_days = []
                        seen = set()
                        for day in found_days:
                            day_clean = day.strip()
                            if day_clean not in seen:
                                workout_days.append(day_clean)
                                seen.add(day_clean)
                        
                        # If no days found, use generic Day 1, 2, 3 based on days_per_week
                        if not workout_days:
                            days_count = result['profile'].get('days_per_week', 4)
                            workout_days = [f"Day {i+1}" for i in range(days_count)]
                        
                        # Load existing adherence
                        existing_adherence = get_adherence(result['run_id'])
                        
                        adherence = {}
                        for day in workout_days:
                            default_val = existing_adherence.get(day, False)
                            adherence[day] = st.checkbox(
                                day,
                                value=default_val,
                                key=f"fb_adh_{day}_{result['run_id'][:8]}"
                            )
                    
                    # Save button
                    if st.button("💾 Save Feedback & Adherence", type="primary", use_container_width=True, key="fb_save_btn"):
                        success = True
                        
                        # Save ratings
                        if not save_ratings(result['run_id'], ratings, best_choice):
                            success = False
                        
                        # Save adherence
                        if not save_adherence(result['run_id'], adherence):
                            success = False
                        
                        if success:
                            st.toast("✅ Feedback saved!", icon="✅")
                        else:
                            st.error("Failed to save feedback. Please try again.")
            
            st.markdown("---")
            st.caption(f"Plan generated: {result['timestamp'][:19]} | Run ID: {result['run_id'][:8]}")
            
        else:
            st.markdown("### 📋 Your Personalized Plan")
            st.info("👆 Click 'Generate Weekly Plan' above to create your personalized fitness plan using AI agents.")
            
            tab1, tab2, tab3, tab4 = st.tabs([
                "🏋️ Workout Routine",
                "🍽️ Nutrition Plan",
                "😴 Recovery Strategy",
                "📊 Progress Tracking"
            ])
            
            with tab1:
                st.info("Your customized workout routine will appear here after generation.")
                
            with tab2:
                st.info("Macro calculations and grocery list will appear here.")
                
            with tab3:
                st.info("Recovery recommendations will appear here.")
                
            with tab4:
                st.info("Track your adherence and progress over time.")
    
    with col2:
        st.markdown("### 🎯 Macro Targets")
        
        if st.button("🧮 Compute Macros", type="primary", use_container_width=True, key="compute_macros_btn"):
            try:
                # Calculate TDEE
                tdee = mifflin_st_jeor_tdee(
                    sex=sb_sex,
                    age=sb_age,
                    height_cm=sb_height,
                    weight_kg=sb_weight,
                    activity_multiplier=sb_activity
                )
                
                # Adjust calories for goal
                target_calories = adjust_calories_for_goal(tdee, sb_goal)
                
                # Calculate macro targets
                macros = macro_targets(
                    goal=sb_goal,
                    weight_kg=sb_weight,
                    calories=target_calories
                )
                
                # Display results in a nice card
                st.markdown(
                    f"""
                    <div style="background: linear-gradient(135deg, #7C3AED 0%, #5B21B6 100%); 
                                padding: 1.5rem; border-radius: 10px; margin-top: 1rem;">
                        <div style="text-align: center; color: white;">
                            <div style="font-size: 2.5rem; font-weight: bold; margin-bottom: 0.5rem;">
                                {int(macros['calories'])}
                            </div>
                            <div style="font-size: 0.9rem; opacity: 0.9; margin-bottom: 1rem;">
                                Daily Calories
                            </div>
                        </div>
                        <div style="background: rgba(255,255,255,0.1); padding: 1rem; 
                                    border-radius: 8px; color: white;">
                            <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                                <span>🥩 Protein</span>
                                <span style="font-weight: bold;">{int(macros['protein_g'])}g</span>
                            </div>
                            <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                                <span>🍞 Carbs</span>
                                <span style="font-weight: bold;">{int(macros['carbs_g'])}g</span>
                            </div>
                            <div style="display: flex; justify-content: space-between;">
                                <span>🥑 Fat</span>
                                <span style="font-weight: bold;">{int(macros['fat_g'])}g</span>
                            </div>
                        </div>
                        <div style="margin-top: 1rem; padding-top: 1rem; 
                                    border-top: 1px solid rgba(255,255,255,0.2); 
                                    text-align: center; font-size: 0.85rem; color: rgba(255,255,255,0.8);">
                            TDEE: {int(tdee)} cal | Goal: {sb_goal_display}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
            except Exception as e:
                st.error(f"Error calculating macros: {str(e)}")
        
        st.markdown("---")
        st.markdown("### ⚡ Quick Stats")
        
        # Stats cards
        metrics = [
            ("Plans Generated", "0", "📈"),
            ("Adherence Rate", "0%", "✅"),
            ("Current Streak", "0 days", "🔥"),
        ]
        
        for label, value, icon in metrics:
            st.markdown(
                f"""
                <div style="background-color: #111A2E; padding: 1rem; 
                            border-radius: 8px; margin-bottom: 1rem; 
                            border-left: 4px solid #7C3AED;">
                    <div style="font-size: 0.9rem; color: #9CA3AF;">{icon} {label}</div>
                    <div style="font-size: 1.5rem; font-weight: bold; color: #E5E7EB; margin-top: 0.5rem;">
                        {value}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        
        st.markdown("### 📚 Resources")
        st.markdown(
            """
            - [Exercise Database](#)
            - [Nutrition Guide](#)
            - [Recovery Tips](#)
            - [FAQ](#)
            """
        )
        
        st.markdown("---")
        st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #9CA3AF; padding: 1rem;">
            <p>Built with 💜 using multi-agent AI | Powered by Ollama</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def main():
    """Main entry point - check authentication."""
    st.set_page_config(
        page_title="Workout Coach Council",
        page_icon="💪",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False
    
    # Route to login or main app
    if not st.session_state.get('authenticated', False):
        show_login_page()
    else:
        main_app()


if __name__ == "__main__":
    main()
