"""
User Domain Model - Contains business logic for user authentication and roles
"""

import bcrypt


class User:
    """Domain model for system users"""

    VALID_ROLES = ['Owner', 'Cashier']

    def __init__(self, user_id, username, role, created_at=None):
        """
        Initialize a user

        Args:
            user_id: Unique user identifier
            username: Login username
            role: User role (Owner or Cashier)
            created_at: Account creation timestamp
        """
        if role not in self.VALID_ROLES:
            raise ValueError(f"Invalid role. Must be one of: {self.VALID_ROLES}")

        self.id = user_id
        self.username = username
        self.role = role
        self.created_at = created_at
        self._password_hash = None

    # BUSINESS LOGIC METHODS
    def set_password(self, password: str):
        """
        Set user password with hashing

        Args:
            password: Plain text password
        """
        if not password:
            raise ValueError("Password cannot be empty")

        # Hash the password
        salt = bcrypt.gensalt()
        self._password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)

    def verify_password(self, password: str) -> bool:
        """
        Verify password against stored hash

        Args:
            password: Password to verify

        Returns:
            Boolean indicating if password is correct
        """
        if not self._password_hash:
            return False

        try:
            return bcrypt.checkpw(password.encode('utf-8'), self._password_hash)
        except:
            return False

    def can_access_dashboard(self) -> bool:
        """Check if user can access dashboard (Owner only)"""
        return self.role == 'Owner'

    def can_access_inventory(self) -> bool:
        """Check if user can access inventory (Owner only)"""
        return self.role == 'Owner'

    def can_access_reports(self) -> bool:
        """Check if user can access reports (Owner only)"""
        return self.role == 'Owner'

    def can_access_pos(self) -> bool:
        """Check if user can access POS (both roles)"""
        return True  # Both Owner and Cashier can access POS

    def to_dict(self):
        """Convert to dictionary (excluding password hash)"""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'created_at': self.created_at
        }