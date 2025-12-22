"""
User Service - Orchestrates user-related business operations
"""

from Model.user import User
from repositories.database_repository import DatabaseRepository
import bcrypt


class UserService:
    """Service for user authentication and management"""

    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    def authenticate_user(self, username: str, password: str):
        """
        Authenticate user with username and password

        Args:
            username: Username
            password: Password

        Returns:
            User domain object if authenticated, None otherwise
        """
        try:
            # Get user data from repository
            user_data = self.repository.get_user_by_credentials(username, password)

            if not user_data:
                return None

            # Create User domain object
            user_id, db_username, role = user_data
            user = User(user_id=user_id, username=db_username, role=role)

            return user

        except Exception as e:
            print(f"Error authenticating user: {e}")
            return None

    def get_user_by_id(self, user_id: int):
        """
        Get user by ID

        Args:
            user_id: User ID

        Returns:
            User domain object or None
        """
        try:
            user_data = self.repository.get_user_by_id(user_id)
            if not user_data:
                return None

            user_id, username, role = user_data
            return User(user_id=user_id, username=username, role=role)

        except Exception as e:
            print(f"Error getting user by ID: {e}")
            return None

    def get_all_users(self):
        """
        Get all users

        Returns:
            List of User domain objects
        """
        try:
            raw_users = self.repository.get_all_users()
            users = []

            for raw in raw_users:
                user_id, username, role, created_at = raw
                user = User(
                    user_id=user_id,
                    username=username,
                    role=role,
                    created_at=created_at
                )
                users.append(user)

            return users

        except Exception as e:
            print(f"Error getting all users: {e}")
            return []

    def create_user(self, username: str, password: str, role: str = "Cashier"):
        """
        Create new user

        Args:
            username: Username
            password: Password
            role: User role

        Returns:
            Created User domain object

        Raises:
            ValueError: If validation fails
        """
        # Validate input
        if not username or not password:
            raise ValueError("Username and password are required")

        if role not in User.VALID_ROLES:
            raise ValueError(f"Invalid role. Must be one of: {User.VALID_ROLES}")

        # Hash password
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        # TODO: In a real implementation, you'd save to repository here
        # For now, return a mock user
        return User(
            user_id=999,  # Mock ID
            username=username,
            role=role
        )

    def validate_user_permissions(self, user: User, required_permission: str):
        """
        Validate user permissions

        Args:
            user: User domain object
            required_permission: Permission to check

        Returns:
            Boolean indicating if user has permission
        """
        if not user:
            return False

        permission_map = {
            'dashboard': user.can_access_dashboard(),
            'inventory': user.can_access_inventory(),
            'reports': user.can_access_reports(),
            'pos': user.can_access_pos()
        }

        return permission_map.get(required_permission, False)