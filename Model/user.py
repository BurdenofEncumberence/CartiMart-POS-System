"""
User Domain Model - Contains business logic for user authentication and roles
"""

import bcrypt


class User:
    """Domain model for system users"""

    VALID_ROLES = ['Owner', 'Cashier']  # Valid system roles

    def __init__(self, user_id, username, role, created_at=None):
        """Initialize a user with validated role"""
        if role not in self.VALID_ROLES:
            raise ValueError(f"Invalid role. Must be one of: {self.VALID_ROLES}")

        self.id = user_id
        self.username = username
        self.role = role
        self.created_at = created_at
        self._password_hash = None

    def set_password(self, password: str):
        """Set password with bcrypt hashing"""
        if not password:
            raise ValueError("Password cannot be empty")

        salt = bcrypt.gensalt()
        self._password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)

    def verify_password(self, password: str) -> bool:
        """Verify password against stored hash"""
        if not self._password_hash:
            return False

        try:
            return bcrypt.checkpw(password.encode('utf-8'), self._password_hash)
        except:
            return False

    def can_access_dashboard(self) -> bool:
        """Check dashboard access (Owner only)"""
        return self.role == 'Owner'

    def can_access_inventory(self) -> bool:
        """Check inventory access (Owner only)"""
        return self.role == 'Owner'

    def can_access_reports(self) -> bool:
        """Check reports access (Owner only)"""
        return self.role == 'Owner'

    def can_access_pos(self) -> bool:
        """Check POS access (both roles)"""
        return True  # Both Owner and Cashier can access POS

    def to_dict(self):
        """Convert to dictionary without sensitive data"""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'created_at': self.created_at
        }