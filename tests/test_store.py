"""
Unit tests for feedback/store.py database operations.

Run with: pytest tests/test_store.py -v
"""
import os
import sys
import tempfile
import uuid
from datetime import datetime

import pytest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.feedback.store import (
    init_db, create_user, verify_user, save_user_profile, load_user_profile,
    save_run, load_run, list_recent_runs, save_ratings, get_ratings,
    save_adherence, get_adherence
)


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    # Create temporary file
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, 'test_coach.db')
    
    # Store original DB_PATH and replace with temp
    original_db = os.environ.get('TEST_DB_PATH')
    os.environ['TEST_DB_PATH'] = db_path
    
    # Initialize database
    init_db()
    
    yield db_path
    
    # Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)
    if original_db:
        os.environ['TEST_DB_PATH'] = original_db
    else:
        os.environ.pop('TEST_DB_PATH', None)


class TestDatabaseInitialization:
    """Test database initialization."""
    
    def test_init_db_creates_tables(self, temp_db):
        """Test that init_db creates all required tables."""
        import sqlite3
        
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        
        # Check for all required tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        required_tables = ['users', 'user_profiles', 'runs', 'ratings', 'adherence']
        for table in required_tables:
            assert table in tables, f"Table '{table}' not created"
        
        conn.close()
    
    def test_init_db_idempotent(self, temp_db):
        """Test that init_db can be called multiple times safely."""
        # Should not raise any errors
        init_db()
        init_db()
        init_db()


class TestUserManagement:
    """Test user authentication and profile management."""
    
    def test_create_user_success(self, temp_db):
        """Test creating a new user."""
        result = create_user("testuser", "password123")
        assert result is True
    
    def test_create_user_duplicate(self, temp_db):
        """Test that duplicate usernames are rejected."""
        create_user("testuser", "password123")
        result = create_user("testuser", "different_password")
        assert result is False
    
    def test_verify_user_correct_password(self, temp_db):
        """Test user verification with correct password."""
        create_user("testuser", "password123")
        result = verify_user("testuser", "password123")
        assert result is True
    
    def test_verify_user_wrong_password(self, temp_db):
        """Test user verification with wrong password."""
        create_user("testuser", "password123")
        result = verify_user("testuser", "wrongpassword")
        assert result is False
    
    def test_verify_user_nonexistent(self, temp_db):
        """Test verification of non-existent user."""
        result = verify_user("nonexistent", "password")
        assert result is False
    
    def test_save_and_load_user_profile(self, temp_db):
        """Test saving and loading user profile."""
        create_user("testuser", "password123")
        
        profile_data = {
            'sex': 'Male',
            'age': 30,
            'weight_kg': 75.0,
            'height_cm': 175.0,
            'goal_display': 'Build Muscle (Bulk)',
            'activity_display': 'Moderately Active (3-5 days/week)',
            'days_per_week': 4,
            'session_duration_min': 60,
            'dietary_preferences': ['No Restrictions'],
            'equipment': ['Dumbbells', 'Barbell']
        }
        
        # Save profile
        result = save_user_profile("testuser", profile_data)
        assert result is True
        
        # Load profile
        loaded_profile = load_user_profile("testuser")
        assert loaded_profile is not None
        assert loaded_profile['sex'] == 'Male'
        assert loaded_profile['age'] == 30
        assert loaded_profile['weight_kg'] == 75.0
        assert loaded_profile['dietary_preferences'] == ['No Restrictions']
    
    def test_load_profile_nonexistent_user(self, temp_db):
        """Test loading profile for non-existent user."""
        result = load_user_profile("nonexistent")
        assert result is None
    
    def test_update_user_profile(self, temp_db):
        """Test updating an existing profile."""
        create_user("testuser", "password123")
        
        # Save initial profile
        profile_v1 = {'age': 30, 'weight_kg': 75.0}
        save_user_profile("testuser", profile_v1)
        
        # Update profile
        profile_v2 = {'age': 31, 'weight_kg': 77.0}
        save_user_profile("testuser", profile_v2)
        
        # Load and verify
        loaded = load_user_profile("testuser")
        assert loaded['age'] == 31
        assert loaded['weight_kg'] == 77.0


class TestRunManagement:
    """Test workout run storage and retrieval."""
    
    def test_save_run_without_username(self, temp_db):
        """Test saving a run without username (guest mode)."""
        run_data = {
            'run_id': str(uuid.uuid4()),
            'timestamp': datetime.now().isoformat(),
            'profile': {'age': 30, 'weight_kg': 75.0},
            'macros': {'calories': 2000, 'protein_g': 150},
            'judge_final': 'Test workout plan',
            'agent_replies': []
        }
        
        result = save_run(run_data)
        assert result is True
    
    def test_save_run_with_username(self, temp_db):
        """Test saving a run for a logged-in user."""
        create_user("testuser", "password123")
        
        run_data = {
            'run_id': str(uuid.uuid4()),
            'timestamp': datetime.now().isoformat(),
            'profile': {'age': 30, 'weight_kg': 75.0},
            'macros': {'calories': 2000, 'protein_g': 150},
            'judge_final': 'Test workout plan',
            'agent_replies': []
        }
        
        result = save_run(run_data, username="testuser")
        assert result is True
    
    def test_load_run_success(self, temp_db):
        """Test loading a saved run."""
        run_id = str(uuid.uuid4())
        run_data = {
            'run_id': run_id,
            'timestamp': datetime.now().isoformat(),
            'profile': {'age': 30, 'weight_kg': 75.0},
            'macros': {'calories': 2000, 'protein_g': 150},
            'judge_final': 'Test workout plan',
            'agent_replies': [
                {'agent_name': 'Coach', 'content': 'Test content'}
            ]
        }
        
        save_run(run_data)
        
        loaded = load_run(run_id)
        assert loaded is not None
        assert loaded['run_id'] == run_id
        assert loaded['profile']['age'] == 30
        assert loaded['macros']['calories'] == 2000
        assert loaded['judge_final'] == 'Test workout plan'
        assert len(loaded['agent_replies']) == 1
    
    def test_load_run_nonexistent(self, temp_db):
        """Test loading a non-existent run."""
        result = load_run(str(uuid.uuid4()))
        assert result is None
    
    def test_list_recent_runs_no_username(self, temp_db):
        """Test listing runs without username filter."""
        # Save multiple runs
        for i in range(3):
            run_data = {
                'run_id': str(uuid.uuid4()),
                'timestamp': datetime.now().isoformat(),
                'profile': {'age': 30, 'goal_display': f'Goal {i}'},
                'macros': {},
                'judge_final': 'Test',
                'agent_replies': []
            }
            save_run(run_data)
        
        runs = list_recent_runs(limit=10)
        assert len(runs) == 3
    
    def test_list_recent_runs_with_username(self, temp_db):
        """Test listing runs filtered by username."""
        create_user("user1", "pass123")
        create_user("user2", "pass456")
        
        # Save runs for different users
        for i in range(2):
            run_data = {
                'run_id': str(uuid.uuid4()),
                'timestamp': datetime.now().isoformat(),
                'profile': {'goal_display': f'User1 Goal {i}'},
                'macros': {},
                'judge_final': 'Test',
                'agent_replies': []
            }
            save_run(run_data, username="user1")
        
        for i in range(3):
            run_data = {
                'run_id': str(uuid.uuid4()),
                'timestamp': datetime.now().isoformat(),
                'profile': {'goal_display': f'User2 Goal {i}'},
                'macros': {},
                'judge_final': 'Test',
                'agent_replies': []
            }
            save_run(run_data, username="user2")
        
        # Check user1's runs
        user1_runs = list_recent_runs(limit=10, username="user1")
        assert len(user1_runs) == 2
        
        # Check user2's runs
        user2_runs = list_recent_runs(limit=10, username="user2")
        assert len(user2_runs) == 3
    
    def test_list_recent_runs_limit(self, temp_db):
        """Test that list_recent_runs respects limit parameter."""
        # Save 10 runs
        for i in range(10):
            run_data = {
                'run_id': str(uuid.uuid4()),
                'timestamp': datetime.now().isoformat(),
                'profile': {'goal_display': f'Goal {i}'},
                'macros': {},
                'judge_final': 'Test',
                'agent_replies': []
            }
            save_run(run_data)
        
        # Request only 5
        runs = list_recent_runs(limit=5)
        assert len(runs) == 5


class TestFeedbackManagement:
    """Test ratings and adherence tracking."""
    
    def test_save_and_get_ratings(self, temp_db):
        """Test saving and retrieving ratings."""
        run_id = str(uuid.uuid4())
        
        # Save a run first
        run_data = {
            'run_id': run_id,
            'timestamp': datetime.now().isoformat(),
            'profile': {},
            'macros': {},
            'judge_final': 'Test',
            'agent_replies': []
        }
        save_run(run_data)
        
        # Save ratings
        ratings = {
            'Strength Coach': 5,
            'Nutritionist': 4,
            'Recovery Coach': 4,
            'Judge': 5
        }
        best_choice = 'Strength Coach'
        
        result = save_ratings(run_id, ratings, best_choice)
        assert result is True
        
        # Get ratings
        retrieved = get_ratings(run_id)
        assert retrieved is not None
        assert retrieved['ratings']['Strength Coach'] == 5
        assert retrieved['ratings']['Nutritionist'] == 4
        assert retrieved['best_choice'] == 'Strength Coach'
    
    def test_get_ratings_nonexistent(self, temp_db):
        """Test getting ratings for non-existent run."""
        result = get_ratings(str(uuid.uuid4()))
        assert result == {'ratings': {}, 'best_choice': None}
    
    def test_update_ratings(self, temp_db):
        """Test updating existing ratings."""
        run_id = str(uuid.uuid4())
        
        # Save a run
        run_data = {
            'run_id': run_id,
            'timestamp': datetime.now().isoformat(),
            'profile': {},
            'macros': {},
            'judge_final': 'Test',
            'agent_replies': []
        }
        save_run(run_data)
        
        # Save initial ratings
        ratings_v1 = {'Coach': 3}
        save_ratings(run_id, ratings_v1, 'Coach')
        
        # Update ratings
        ratings_v2 = {'Coach': 5}
        save_ratings(run_id, ratings_v2, 'Coach')
        
        # Verify update
        retrieved = get_ratings(run_id)
        assert retrieved['ratings']['Coach'] == 5
    
    def test_save_and_get_adherence(self, temp_db):
        """Test saving and retrieving adherence data."""
        run_id = str(uuid.uuid4())
        
        # Save a run first
        run_data = {
            'run_id': run_id,
            'timestamp': datetime.now().isoformat(),
            'profile': {},
            'macros': {},
            'judge_final': 'Test',
            'agent_replies': []
        }
        save_run(run_data)
        
        # Save adherence
        adherence = {
            'Monday': True,
            'Wednesday': True,
            'Friday': False,
            'Saturday': True
        }
        
        result = save_adherence(run_id, adherence)
        assert result is True
        
        # Get adherence
        retrieved = get_adherence(run_id)
        assert retrieved is not None
        assert retrieved['Monday'] is True
        assert retrieved['Wednesday'] is True
        assert retrieved['Friday'] is False
        assert retrieved['Saturday'] is True
    
    def test_get_adherence_nonexistent(self, temp_db):
        """Test getting adherence for non-existent run."""
        result = get_adherence(str(uuid.uuid4()))
        assert result == {}
    
    def test_update_adherence(self, temp_db):
        """Test updating existing adherence data."""
        run_id = str(uuid.uuid4())
        
        # Save a run
        run_data = {
            'run_id': run_id,
            'timestamp': datetime.now().isoformat(),
            'profile': {},
            'macros': {},
            'judge_final': 'Test',
            'agent_replies': []
        }
        save_run(run_data)
        
        # Save initial adherence
        adherence_v1 = {'Monday': False, 'Wednesday': False}
        save_adherence(run_id, adherence_v1)
        
        # Update adherence (mark as completed)
        adherence_v2 = {'Monday': True, 'Wednesday': True}
        save_adherence(run_id, adherence_v2)
        
        # Verify update
        retrieved = get_adherence(run_id)
        assert retrieved['Monday'] is True
        assert retrieved['Wednesday'] is True


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_profile_data(self, temp_db):
        """Test saving empty profile data."""
        create_user("testuser", "password123")
        result = save_user_profile("testuser", {})
        assert result is True
        
        loaded = load_user_profile("testuser")
        assert loaded == {}
    
    def test_empty_ratings(self, temp_db):
        """Test saving empty ratings."""
        run_id = str(uuid.uuid4())
        
        run_data = {
            'run_id': run_id,
            'timestamp': datetime.now().isoformat(),
            'profile': {},
            'macros': {},
            'judge_final': 'Test',
            'agent_replies': []
        }
        save_run(run_data)
        
        result = save_ratings(run_id, {}, None)
        assert result is True
    
    def test_empty_adherence(self, temp_db):
        """Test saving empty adherence."""
        run_id = str(uuid.uuid4())
        
        run_data = {
            'run_id': run_id,
            'timestamp': datetime.now().isoformat(),
            'profile': {},
            'macros': {},
            'judge_final': 'Test',
            'agent_replies': []
        }
        save_run(run_data)
        
        result = save_adherence(run_id, {})
        assert result is True
    
    def test_special_characters_in_username(self, temp_db):
        """Test usernames with special characters."""
        result = create_user("test_user.123", "password")
        assert result is True
        
        verify_result = verify_user("test_user.123", "password")
        assert verify_result is True
    
    def test_long_password(self, temp_db):
        """Test creating user with very long password."""
        long_password = "a" * 1000
        result = create_user("testuser", long_password)
        assert result is True
        
        verify_result = verify_user("testuser", long_password)
        assert verify_result is True


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
