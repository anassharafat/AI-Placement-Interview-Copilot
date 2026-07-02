import unittest
import sys
import os

# Add root folder to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.auth import hash_password, verify_password

class TestAuthLogic(unittest.TestCase):
    def test_hash_creation_and_matching(self):
        """Verifies that normal hashes can be verified with correct passwords."""
        pw = "SuperSecurePassword123"
        hashed = hash_password(pw)
        
        self.assertTrue(hashed.startswith("$2b$") or hashed.startswith("pbkdf2:"))
        
        # Verify correct match
        self.assertTrue(verify_password(pw, hashed))
        
        # Verify incorrect match
        self.assertFalse(verify_password("wrong_password", hashed))
        self.assertFalse(verify_password("", hashed))
        
    def test_empty_password_handling(self):
        """Verifies that empty passwords generate hashes but fail invalid checks."""
        pw = ""
        hashed = hash_password(pw)
        self.assertFalse(verify_password("Password", hashed))

    def test_special_characters(self):
        """Verifies special character passwords hash and verify successfully."""
        pw = "p@$$w0rd!#%^&*()_+{}[]:;\"'<>,.?/~`|\\"
        hashed = hash_password(pw)
        self.assertTrue(verify_password(pw, hashed))

if __name__ == "__main__":
    unittest.main()
