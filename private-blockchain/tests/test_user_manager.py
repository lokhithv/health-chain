"""Unit tests for user manager"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.db import Base
from services.user_manager import UserManager
from models.enums import UserRole


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database for testing"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def user_manager(db_session):
    """Create a user manager instance"""
    manager = UserManager(db_session)
    manager.initialize()
    return manager


class TestUserManagement:
    """Test user management functionality"""

    def test_create_user(self, user_manager):
        """Test creating a new user"""
        success, message, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )

        assert success is True
        assert "created successfully" in message
        assert user_id is not None

    def test_create_user_duplicate_address(self, user_manager):
        """Test creating a user with duplicate address"""
        # Create first user
        success1, _, user_id1 = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )
        assert success1 is True

        # Try to create second user with same address
        success2, message2, user_id2 = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.INSURER.value,
            public_key="public_key_456",
        )
        assert success2 is False
        assert "already exists" in message2
        assert user_id2 is None

    def test_create_user_invalid_role(self, user_manager):
        """Test creating a user with invalid role"""
        success, message, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role="INVALID_ROLE",
            public_key="public_key_123",
        )

        assert success is False
        assert "Invalid role" in message
        assert user_id is None

    def test_get_user(self, user_manager):
        """Test getting a user by ID"""
        _, _, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )

        user = user_manager.get_user(user_id)
        assert user is not None
        assert user["id"] == user_id
        assert user["address"] == "0x1234567890abcdef"
        assert user["role"] == UserRole.HOLDER.value

    def test_get_user_not_found(self, user_manager):
        """Test getting a non-existent user"""
        user = user_manager.get_user("non_existent_id")
        assert user is None

    def test_get_user_by_address(self, user_manager):
        """Test getting a user by address"""
        _, _, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )

        user = user_manager.get_user_by_address("0x1234567890abcdef")
        assert user is not None
        assert user["id"] == user_id
        assert user["address"] == "0x1234567890abcdef"

    def test_get_user_by_address_not_found(self, user_manager):
        """Test getting a user by non-existent address"""
        user = user_manager.get_user_by_address("0xnonexistent")
        assert user is None

    def test_get_all_users(self, user_manager):
        """Test getting all users"""
        # Create multiple users
        user_manager.create_user(
            address="0x1111111111111111",
            role=UserRole.HOLDER.value,
            public_key="public_key_1",
        )
        user_manager.create_user(
            address="0x2222222222222222",
            role=UserRole.INSURER.value,
            public_key="public_key_2",
        )
        user_manager.create_user(
            address="0x3333333333333333",
            role=UserRole.ORACLE.value,
            public_key="public_key_3",
        )

        users = user_manager.get_all_users()
        assert len(users) == 3

    def test_get_users_by_role(self, user_manager):
        """Test getting users by role"""
        # Create users with different roles
        user_manager.create_user(
            address="0x1111111111111111",
            role=UserRole.HOLDER.value,
            public_key="public_key_1",
        )
        user_manager.create_user(
            address="0x2222222222222222",
            role=UserRole.HOLDER.value,
            public_key="public_key_2",
        )
        user_manager.create_user(
            address="0x3333333333333333",
            role=UserRole.INSURER.value,
            public_key="public_key_3",
        )

        holders = user_manager.get_users_by_role(UserRole.HOLDER.value)
        assert len(holders) == 2

        insurers = user_manager.get_users_by_role(UserRole.INSURER.value)
        assert len(insurers) == 1

    def test_update_user_role(self, user_manager):
        """Test updating a user's role"""
        _, _, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )

        success, message = user_manager.update_user_role(user_id, UserRole.INSURER.value)
        assert success is True
        assert "updated to" in message

        user = user_manager.get_user(user_id)
        assert user["role"] == UserRole.INSURER.value

    def test_update_user_role_invalid_role(self, user_manager):
        """Test updating a user's role with invalid role"""
        _, _, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )

        success, message = user_manager.update_user_role(user_id, "INVALID_ROLE")
        assert success is False
        assert "Invalid role" in message

    def test_update_user_role_not_found(self, user_manager):
        """Test updating role for non-existent user"""
        success, message = user_manager.update_user_role("non_existent_id", UserRole.ADMIN.value)
        assert success is False
        assert "not found" in message

    def test_deactivate_user(self, user_manager):
        """Test deactivating a user"""
        _, _, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )

        success, message = user_manager.deactivate_user(user_id)
        assert success is True
        assert "deactivated" in message

        user = user_manager.get_user(user_id)
        assert user["is_active"] is False

    def test_activate_user(self, user_manager):
        """Test activating a user"""
        _, _, user_id = user_manager.create_user(
            address="0x1234567890abcdef",
            role=UserRole.HOLDER.value,
            public_key="public_key_123",
        )

        # Deactivate first
        user_manager.deactivate_user(user_id)
        user = user_manager.get_user(user_id)
        assert user["is_active"] is False

        # Activate
        success, message = user_manager.activate_user(user_id)
        assert success is True
        assert "activated" in message

        user = user_manager.get_user(user_id)
        assert user["is_active"] is True


class TestRoleManagement:
    """Test role management functionality"""

    def test_create_role(self, user_manager):
        """Test creating a new role"""
        success, message, role_id = user_manager.create_role(
            name="CUSTOM_ROLE",
            permissions=["PERMISSION_1", "PERMISSION_2"],
            description="A custom role",
        )

        assert success is True
        assert "created successfully" in message
        assert role_id is not None

    def test_create_role_duplicate_name(self, user_manager):
        """Test creating a role with duplicate name"""
        # Create first role
        success1, _, role_id1 = user_manager.create_role(
            name="CUSTOM_ROLE",
            permissions=["PERMISSION_1"],
            description="First role",
        )
        assert success1 is True

        # Try to create second role with same name
        success2, message2, role_id2 = user_manager.create_role(
            name="CUSTOM_ROLE",
            permissions=["PERMISSION_2"],
            description="Second role",
        )
        assert success2 is False
        assert "already exists" in message2
        assert role_id2 is None

    def test_get_role(self, user_manager):
        """Test getting a role by ID"""
        _, _, role_id = user_manager.create_role(
            name="CUSTOM_ROLE",
            permissions=["PERMISSION_1", "PERMISSION_2"],
            description="A custom role",
        )

        role = user_manager.get_role(role_id)
        assert role is not None
        assert role["id"] == role_id
        assert role["name"] == "CUSTOM_ROLE"
        assert "PERMISSION_1" in role["permissions"]
        assert "PERMISSION_2" in role["permissions"]

    def test_get_role_not_found(self, user_manager):
        """Test getting a non-existent role"""
        role = user_manager.get_role("non_existent_id")
        assert role is None

    def test_get_role_by_name(self, user_manager):
        """Test getting a role by name"""
        _, _, role_id = user_manager.create_role(
            name="CUSTOM_ROLE",
            permissions=["PERMISSION_1"],
            description="A custom role",
        )

        role = user_manager.get_role_by_name("CUSTOM_ROLE")
        assert role is not None
        assert role["id"] == role_id
        assert role["name"] == "CUSTOM_ROLE"

    def test_get_role_by_name_not_found(self, user_manager):
        """Test getting a role by non-existent name"""
        role = user_manager.get_role_by_name("NON_EXISTENT_ROLE")
        assert role is None

    def test_get_all_roles(self, user_manager):
        """Test getting all roles"""
        # Create multiple roles
        user_manager.create_role(
            name="ROLE_1",
            permissions=["PERMISSION_1"],
            description="First role",
        )
        user_manager.create_role(
            name="ROLE_2",
            permissions=["PERMISSION_2"],
            description="Second role",
        )

        roles = user_manager.get_all_roles()
        assert len(roles) == 2

    def test_update_role_permissions(self, user_manager):
        """Test updating a role's permissions"""
        _, _, role_id = user_manager.create_role(
            name="CUSTOM_ROLE",
            permissions=["PERMISSION_1"],
            description="A custom role",
        )

        success, message = user_manager.update_role_permissions(
            role_id, ["PERMISSION_1", "PERMISSION_2", "PERMISSION_3"]
        )
        assert success is True
        assert "updated" in message

        role = user_manager.get_role(role_id)
        assert len(role["permissions"]) == 3
        assert "PERMISSION_1" in role["permissions"]
        assert "PERMISSION_2" in role["permissions"]
        assert "PERMISSION_3" in role["permissions"]

    def test_update_role_permissions_not_found(self, user_manager):
        """Test updating permissions for non-existent role"""
        success, message = user_manager.update_role_permissions(
            "non_existent_id", ["PERMISSION_1"]
        )
        assert success is False
        assert "not found" in message
