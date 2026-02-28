"""SQLite storage for plans, ratings, and adherence tracking."""
import sqlite3
import json
import os
import hashlib
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime


# Database path
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'coach.db')


def _get_connection():
    """Get database connection, creating directory if needed."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    """Initialize database tables."""
    conn = _get_connection()
    cursor = conn.cursor()
    
    # Users table - authentication
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    # User profiles table - stores default user settings
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_profiles (
            username TEXT PRIMARY KEY,
            profile_json TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (username) REFERENCES users(username)
        )
    """)
    
    # Runs table - stores complete plan payloads
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            run_id TEXT PRIMARY KEY,
            username TEXT,
            ts TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            FOREIGN KEY (username) REFERENCES users(username)
        )
    """)
    
    # Check if username column exists in runs table (backwards compatibility)
    cursor.execute("PRAGMA table_info(runs)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'username' not in columns:
        cursor.execute("ALTER TABLE runs ADD COLUMN username TEXT")
    
    # Ratings table - stores feedback ratings for agents
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            ts TEXT NOT NULL,
            item_name TEXT NOT NULL,
            rating INTEGER NOT NULL,
            is_best INTEGER DEFAULT 0,
            FOREIGN KEY (run_id) REFERENCES runs(run_id)
        )
    """)
    
    # Adherence table - tracks workout completion
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS adherence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            ts TEXT NOT NULL,
            day_name TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (run_id) REFERENCES runs(run_id)
        )
    """)
    
    conn.commit()
    conn.close()


def save_run(payload_dict: Dict[str, Any], username: Optional[str] = None) -> bool:
    """
    Save a complete plan run to database.
    
    Args:
        payload_dict: Complete result dict from orchestrator
        username: Optional username to associate with this run
    
    Returns:
        True if saved successfully
    """
    try:
        init_db()  # Ensure tables exist
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        run_id = payload_dict.get('run_id')
        ts = payload_dict.get('timestamp', datetime.now().isoformat())
        payload_json = json.dumps(payload_dict)
        
        cursor.execute(
            "INSERT OR REPLACE INTO runs (run_id, username, ts, payload_json) VALUES (?, ?, ?, ?)",
            (run_id, username, ts, payload_json)
        )
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving run: {e}")
        return False


def save_ratings(run_id: str, ratings: Dict[str, int], best_choice: str) -> bool:
    """
    Save user ratings for agent outputs.
    
    Args:
        run_id: Plan run ID
        ratings: Dict mapping agent names to ratings (1-5)
        best_choice: Name of the best/most helpful agent
    
    Returns:
        True if saved successfully
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        ts = datetime.now().isoformat()
        
        # Delete existing ratings for this run
        cursor.execute("DELETE FROM ratings WHERE run_id = ?", (run_id,))
        
        # Insert new ratings
        for item_name, rating in ratings.items():
            is_best = 1 if item_name == best_choice else 0
            cursor.execute(
                "INSERT INTO ratings (run_id, ts, item_name, rating, is_best) VALUES (?, ?, ?, ?, ?)",
                (run_id, ts, item_name, rating, is_best)
            )
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving ratings: {e}")
        return False


def save_adherence(run_id: str, adherence: Dict[str, bool]) -> bool:
    """
    Save workout adherence tracking.
    
    Args:
        run_id: Plan run ID
        adherence: Dict mapping day names to completion status
    
    Returns:
        True if saved successfully
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        ts = datetime.now().isoformat()
        
        # Delete existing adherence for this run
        cursor.execute("DELETE FROM adherence WHERE run_id = ?", (run_id,))
        
        # Insert new adherence data
        for day_name, completed in adherence.items():
            cursor.execute(
                "INSERT INTO adherence (run_id, ts, day_name, completed) VALUES (?, ?, ?, ?)",
                (run_id, ts, day_name, 1 if completed else 0)
            )
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving adherence: {e}")
        return False


def list_recent_runs(limit: int = 10, username: Optional[str] = None) -> List[Tuple[str, str, str]]:
    """
    List recent plan runs.
    
    Args:
        limit: Maximum number of runs to return
        username: Optional username to filter runs (None = all runs)
    
    Returns:
        List of tuples: (run_id, timestamp, short_description)
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        if username:
            cursor.execute(
                "SELECT run_id, ts, payload_json FROM runs WHERE username = ? ORDER BY ts DESC LIMIT ?",
                (username, limit)
            )
        else:
            cursor.execute(
                "SELECT run_id, ts, payload_json FROM runs ORDER BY ts DESC LIMIT ?",
                (limit,)
            )
        
        results = []
        for row in cursor.fetchall():
            run_id, ts, payload_json = row
            
            # Parse payload to extract goal/description
            try:
                payload = json.loads(payload_json)
                profile = payload.get('profile', {})
                goal = profile.get('goal_display', 'Unknown Goal')
                short_desc = f"{goal} - {profile.get('days_per_week', '?')} days/week"
            except:
                short_desc = "Plan"
            
            # Format timestamp
            try:
                ts_formatted = ts[:19].replace('T', ' ')
            except:
                ts_formatted = ts
            
            results.append((run_id, ts_formatted, short_desc))
        
        conn.close()
        return results
    except Exception as e:
        print(f"Error listing runs: {e}")
        return []


def load_run(run_id: str) -> Optional[Dict[str, Any]]:
    """
    Load a complete plan run from database.
    
    Args:
        run_id: Plan run ID
    
    Returns:
        Complete payload dict or None if not found
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT payload_json FROM runs WHERE run_id = ?",
            (run_id,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return json.loads(row[0])
        return None
    except Exception as e:
        print(f"Error loading run: {e}")
        return None


def get_ratings(run_id: str) -> Dict[str, Any]:
    """
    Get ratings for a specific run.
    
    Args:
        run_id: Plan run ID
    
    Returns:
        Dict with 'ratings' and 'best_choice'
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT item_name, rating, is_best FROM ratings WHERE run_id = ?",
            (run_id,)
        )
        
        ratings = {}
        best_choice = None
        
        for row in cursor.fetchall():
            item_name, rating, is_best = row
            ratings[item_name] = rating
            if is_best:
                best_choice = item_name
        
        conn.close()
        return {'ratings': ratings, 'best_choice': best_choice}
    except Exception as e:
        print(f"Error getting ratings: {e}")
        return {'ratings': {}, 'best_choice': None}


def get_adherence(run_id: str) -> Dict[str, bool]:
    """
    Get adherence data for a specific run.
    
    Args:
        run_id: Plan run ID
    
    Returns:
        Dict mapping day names to completion status
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT day_name, completed FROM adherence WHERE run_id = ?",
            (run_id,)
        )
        
        adherence = {}
        for row in cursor.fetchall():
            day_name, completed = row
            adherence[day_name] = bool(completed)
        
        conn.close()
        return adherence
    except Exception as e:
        print(f"Error getting adherence: {e}")
        return {}


# ============= USER MANAGEMENT =============

def _hash_password(password: str) -> str:
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(username: str, password: str) -> bool:
    """
    Create a new user account.
    
    Args:
        username: Unique username
        password: Plain text password (will be hashed)
    
    Returns:
        True if user created successfully, False if username exists
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        # Check if username exists
        cursor.execute("SELECT username FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            conn.close()
            return False
        
        # Create user
        password_hash = _hash_password(password)
        ts = datetime.now().isoformat()
        
        cursor.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, password_hash, ts)
        )
        
        # Create default profile
        default_profile = {
            'sex': 'Male',
            'age': 30,
            'weight_kg': 70.0,
            'height_cm': 170.0,
            'goal_display': 'Maintain (Body Recomposition)',
            'activity_display': 'Moderately Active (3-5 days/week)',
            'days_per_week': 4,
            'session_duration_min': 60,
            'dietary_preferences': ['No Restrictions'],
            'equipment': []
        }
        
        cursor.execute(
            "INSERT INTO user_profiles (username, profile_json, updated_at) VALUES (?, ?, ?)",
            (username, json.dumps(default_profile), ts)
        )
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error creating user: {e}")
        return False


def verify_user(username: str, password: str) -> bool:
    """
    Verify user credentials.
    
    Args:
        username: Username
        password: Plain text password
    
    Returns:
        True if credentials are valid
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        password_hash = _hash_password(password)
        
        cursor.execute(
            "SELECT username FROM users WHERE username = ? AND password_hash = ?",
            (username, password_hash)
        )
        
        result = cursor.fetchone()
        conn.close()
        
        return result is not None
    except Exception as e:
        print(f"Error verifying user: {e}")
        return False


def save_user_profile(username: str, profile: Dict[str, Any]) -> bool:
    """
    Save user's default profile settings.
    
    Args:
        username: Username
        profile: Profile dict with user preferences
    
    Returns:
        True if saved successfully
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        ts = datetime.now().isoformat()
        profile_json = json.dumps(profile)
        
        cursor.execute(
            "INSERT OR REPLACE INTO user_profiles (username, profile_json, updated_at) VALUES (?, ?, ?)",
            (username, profile_json, ts)
        )
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving user profile: {e}")
        return False


def load_user_profile(username: str) -> Optional[Dict[str, Any]]:
    """
    Load user's saved profile settings.
    
    Args:
        username: Username
    
    Returns:
        Profile dict or None if not found
    """
    try:
        init_db()
        
        conn = _get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT profile_json FROM user_profiles WHERE username = ?",
            (username,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return json.loads(row[0])
        return None
    except Exception as e:
        print(f"Error loading user profile: {e}")
        return None
