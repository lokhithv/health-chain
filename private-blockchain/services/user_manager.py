"""User and role management service"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import uuid

from sqlalchemy.orm import Session

from database.models import User as UserModel, Role as RoleModel
from models.enums import UserRole

logger = logging.getLogger("healthchain")


class UserManager:
    """Manages users and their roles"""

    def __init__(self, db_session: Session):
        """
        Initialize user manager

        Args:
            db_session: SQLAlchemy database session
        """
        self.db = db_session
        self._users_cache: Dict[str, Dict] = {}
        self._roles_cache: Dict[str, Dict] = {}
        self._is_initialized = False

    def initialize(self) -> bool:
        """
        Initialize user manager from database

        Returns:
            True if initialization successful, False otherwise
        """
        try:
            logger.info("Initializing user manager from database")

            # Load users
            users = self.db.query(UserModel).all()
            for user in users:
                self._users_cache[user.id] = self._user_to_dict(user)

            # Load roles
            roles = self.db.query(RoleModel).all()
            for role in roles:
                self._roles_cache[role.id] = self._role_to_dict(role)

            self._is_initialized = True
            logger.info(
                f"User manager initialized: {len(self._users_cache)} users, "
                f"{len(self._roles_cache)} roles"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to initialize user manager: {e}")
            return False

    def is_initialized(self) -> bool:
        """
        Check if user manager is initialized

        Returns:
            True if initialized, False otherwise
        """
        return self._is_initialized

    # User Management

    def create_user(
        self, address: str, role: str, public_key: str
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Create a new user

        Args:
            address: User's blockchain address
            role: User's role
            public_key: User's public key

        Returns:
            Tuple of (success, message, user_id)
        """
        try:
            # Validate role
            try:
                UserRole(role)
            except ValueError:
                return False, f"Invalid role: {role}", None

            # Check if user already exists
            existing_user = self.get_user_by_address(address)
            if existing_user:
                return False, f"User with address {address} already exists", None

            # Create user
            user_id = str(uuid.uuid4())
            user_data = {
                "id": user_id,
                "address": address,
                "role": role,
                "public_key": public_key,
                "is_active": True,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
            }
            self._users_cache[user_id] = user_data

            # Persist to database
            user_model = UserModel(
                id=user_id,
                address=address,
                role=role,
                public_key=public_key,
                is_active=1,
            )
            self.db.add(user_model)
            self.db.commit()

            logger.info(f"User {user_id} created with address {address} and role {role}")
            return True, f"User {user_id} created successfully", user_id

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create user: {e}")
            return False, f"Failed to create user: {str(e)}", None

    def get_user(self, user_id: str) -> Optional[Dict]:
        """
        Get a user by ID

        Args:
            user_id: User ID

        Returns:
            User data if found, None otherwise
        """
        return self._users_cache.get(user_id)

    def get_user_by_address(self, address: str) -> Optional[Dict]:
        """
        Get a user by address

        Args:
            address: User's blockchain address

        Returns:
            User data if found, None otherwise
        """
        for user in self._users_cache.values():
            if user["address"] == address:
                return user
        return None

    def get_all_users(self) -> List[Dict]:
        """
        Get all users

        Returns:
            List of all users
        """
        return list(self._users_cache.values())

    def get_users_by_role(self, role: str) -> List[Dict]:
        """
        Get all users with a specific role

        Args:
            role: User role

        Returns:
            List of users with the role
        """
        return [user for user in self._users_cache.values() if user["role"] == role]

    def update_user_role(self, user_id: str, new_role: str) -> Tuple[bool, str]:
        """
        Update a user's role

        Args:
            user_id: User ID
            new_role: New role

        Returns:
            Tuple of (success, message)
        """
        try:
            # Validate role
            try:
                UserRole(new_role)
            except ValueError:
                return False, f"Invalid role: {new_role}"

            # Get user
            user = self.get_user(user_id)
            if not user:
                return False, f"User {user_id} not found"

            # Update user
            old_role = user["role"]
            user["role"] = new_role
            user["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            user_model = self.db.query(UserModel).filter_by(id=user_id).first()
            if user_model:
                user_model.role = new_role
                user_model.updated_at = datetime.utcnow()
                self.db.commit()

            logger.info(f"User {user_id} role updated from {old_role} to {new_role}")
            return True, f"User {user_id} role updated to {new_role}"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update user role: {e}")
            return False, f"Failed to update user role: {str(e)}"

    def deactivate_user(self, user_id: str) -> Tuple[bool, str]:
        """
        Deactivate a user

        Args:
            user_id: User ID

        Returns:
            Tuple of (success, message)
        """
        try:
            # Get user
            user = self.get_user(user_id)
            if not user:
                return False, f"User {user_id} not found"

            # Deactivate user
            user["is_active"] = False
            user["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            user_model = self.db.query(UserModel).filter_by(id=user_id).first()
            if user_model:
                user_model.is_active = 0
                user_model.updated_at = datetime.utcnow()
                self.db.commit()

            logger.info(f"User {user_id} deactivated")
            return True, f"User {user_id} deactivated"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to deactivate user: {e}")
            return False, f"Failed to deactivate user: {str(e)}"

    def activate_user(self, user_id: str) -> Tuple[bool, str]:
        """
        Activate a user

        Args:
            user_id: User ID

        Returns:
            Tuple of (success, message)
        """
        try:
            # Get user
            user = self.get_user(user_id)
            if not user:
                return False, f"User {user_id} not found"

            # Activate user
            user["is_active"] = True
            user["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            user_model = self.db.query(UserModel).filter_by(id=user_id).first()
            if user_model:
                user_model.is_active = 1
                user_model.updated_at = datetime.utcnow()
                self.db.commit()

            logger.info(f"User {user_id} activated")
            return True, f"User {user_id} activated"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to activate user: {e}")
            return False, f"Failed to activate user: {str(e)}"

    # Role Management

    def create_role(
        self, name: str, permissions: List[str], description: Optional[str] = None
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Create a new role

        Args:
            name: Role name
            permissions: List of permissions
            description: Role description

        Returns:
            Tuple of (success, message, role_id)
        """
        try:
            # Check if role already exists
            existing_role = self.get_role_by_name(name)
            if existing_role:
                return False, f"Role {name} already exists", None

            # Create role
            role_id = str(uuid.uuid4())
            role_data = {
                "id": role_id,
                "name": name,
                "description": description,
                "permissions": permissions,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
            }
            self._roles_cache[role_id] = role_data

            # Persist to database
            role_model = RoleModel(
                id=role_id,
                name=name,
                description=description,
                permissions=json.dumps(permissions),
            )
            self.db.add(role_model)
            self.db.commit()

            logger.info(f"Role {role_id} created with name {name}")
            return True, f"Role {role_id} created successfully", role_id

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create role: {e}")
            return False, f"Failed to create role: {str(e)}", None

    def get_role(self, role_id: str) -> Optional[Dict]:
        """
        Get a role by ID

        Args:
            role_id: Role ID

        Returns:
            Role data if found, None otherwise
        """
        return self._roles_cache.get(role_id)

    def get_role_by_name(self, name: str) -> Optional[Dict]:
        """
        Get a role by name

        Args:
            name: Role name

        Returns:
            Role data if found, None otherwise
        """
        for role in self._roles_cache.values():
            if role["name"] == name:
                return role
        return None

    def get_all_roles(self) -> List[Dict]:
        """
        Get all roles

        Returns:
            List of all roles
        """
        return list(self._roles_cache.values())

    def update_role_permissions(
        self, role_id: str, permissions: List[str]
    ) -> Tuple[bool, str]:
        """
        Update a role's permissions

        Args:
            role_id: Role ID
            permissions: New permissions

        Returns:
            Tuple of (success, message)
        """
        try:
            # Get role
            role = self.get_role(role_id)
            if not role:
                return False, f"Role {role_id} not found"

            # Update role
            role["permissions"] = permissions
            role["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            role_model = self.db.query(RoleModel).filter_by(id=role_id).first()
            if role_model:
                role_model.permissions = json.dumps(permissions)
                role_model.updated_at = datetime.utcnow()
                self.db.commit()

            logger.info(f"Role {role_id} permissions updated")
            return True, f"Role {role_id} permissions updated"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update role permissions: {e}")
            return False, f"Failed to update role permissions: {str(e)}"

    # Helper Methods

    @staticmethod
    def _user_to_dict(user: UserModel) -> Dict:
        """Convert user model to dictionary"""
        return {
            "id": user.id,
            "address": user.address,
            "role": user.role,
            "public_key": user.public_key,
            "is_active": bool(user.is_active),
            "created_at": user.created_at.isoformat(),
            "updated_at": user.updated_at.isoformat(),
        }

    @staticmethod
    def _role_to_dict(role: RoleModel) -> Dict:
        """Convert role model to dictionary"""
        return {
            "id": role.id,
            "name": role.name,
            "description": role.description,
            "permissions": json.loads(role.permissions),
            "created_at": role.created_at.isoformat(),
            "updated_at": role.updated_at.isoformat(),
        }
