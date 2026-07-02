import unittest
import os
import sqlite3
from database.database import (
    init_db, 
    get_default_user, 
    update_user_profile, 
    register_user, 
    get_user_by_email, 
    update_user_password
)

class TestDatabase(unittest.TestCase):
    def setUp(self):
        # Initialize tables
        init_db()

    def test_default_user_seeding(self):
        """Verifies that database seeding creates the default user profile with bcrypt hash."""
        user = get_default_user()
        self.assertIsNotNone(user)
        self.assertEqual(user["email"], "candidate@placementcopilot.ai")
        self.assertIsNotNone(user["password_hash"])
        self.assertEqual(user["security_question"], "What is your favorite color?")
        self.assertEqual(user["security_answer"], "Blue")

    def test_user_registration_flow(self):
        """Verifies that new user profiles can register and fetch details correctly."""
        # Attempt to register test user
        email = "unittest_candidate@placement.ai"
        # Delete test user if leftover from previous crash
        conn = sqlite3.connect("placement_copilot.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE email = ?", (email,))
        conn.commit()
        conn.close()
        
        reg_result = register_user(
            "Test Candidate", 
            email, 
            "dummy_hash_123", 
            "Favorite animal?", 
            "Cat"
        )
        self.assertTrue(reg_result)
        
        # Verify fetch
        user = get_user_by_email(email)
        self.assertIsNotNone(user)
        self.assertEqual(user["name"], "Test Candidate")
        self.assertEqual(user["security_answer"], "Cat")
        
        # Verify duplicate blocks
        dup_result = register_user(
            "Duplicate Candidate", 
            email, 
            "another_hash", 
            "Animal?", 
            "Dog"
        )
        self.assertFalse(dup_result)
        
        # Verify password updates
        update_user_password(email, "updated_hash")
        updated_user = get_user_by_email(email)
        self.assertEqual(updated_user["password_hash"], "updated_hash")

    def test_update_profile(self):
        """Verifies candidate profile settings update correctly."""
        user = get_default_user()
        user_id = user["id"]
        
        # Update details
        update_user_profile(user_id, "Jane Developer", "jane@dev.com", "DevOps Engineer", "Netflix")
        
        updated = get_default_user()
        self.assertEqual(updated["name"], "Jane Developer")
        self.assertEqual(updated["target_role"], "DevOps Engineer")
        self.assertEqual(updated["target_company"], "Netflix")
        
        # Revert back to original demo values
        update_user_profile(user_id, "Demo Candidate", "candidate@placementcopilot.ai", "Software Engineer", "Google")

if __name__ == "__main__":
    unittest.main()
