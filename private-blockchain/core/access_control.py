"""Role-based access control module"""

import logging
from typing import Dict, List, Optional, Tuple
from enum import Enum

from models.enums import UserRole, TransactionAction

logger = logging.getLogger("healthchain")


class Permission(str, Enum):
    """Permission enumeration"""

    # Policy permissions
    CREATE_POLICY = "CREATE_POLICY"
    ACTIVATE_POLICY = "ACTIVATE_POLICY"
    DEACTIVATE_POLICY = "DEACTIVATE_POLICY"
    VIEW_POLICY = "VIEW_POLICY"

    # Claim permissions
    SUBMIT_CLAIM = "SUBMIT_CLAIM"
    APPROVE_CLAIM = "APPROVE_CLAIM"
    REJECT_CLAIM = "REJECT_CLAIM"
    PAY_CLAIM = "PAY_CLAIM"
    VIEW_CLAIM = "VIEW_CLAIM"

    # Fitness permissions
    UPDATE_FITNESS_DATA = "UPDATE_FITNESS_DATA"
    VIEW_FITNESS_DATA = "VIEW_FITNESS_DATA"

    # Admin permissions
    MANAGE_USERS = "MANAGE_USERS"
    MANAGE_ROLES = "MANAGE_ROLES"
    VIEW_AUDIT_LOGS = "VIEW_AUDIT_LOGS"


class AccessController:
    """Controls access to blockchain operations based on user roles"""

    # Role to permissions mapping
    ROLE_PERMISSIONS: Dict[UserRole, List[Permission]] = {
        UserRole.ADMIN: [
            # Admin has all permissions
            Permission.CREATE_POLICY,
            Permission.ACTIVATE_POLICY,
            Permission.DEACTIVATE_POLICY,
            Permission.VIEW_POLICY,
            Permission.SUBMIT_CLAIM,
            Permission.APPROVE_CLAIM,
            Permission.REJECT_CLAIM,
            Permission.PAY_CLAIM,
            Permission.VIEW_CLAIM,
            Permission.UPDATE_FITNESS_DATA,
            Permission.VIEW_FITNESS_DATA,
            Permission.MANAGE_USERS,
            Permission.MANAGE_ROLES,
            Permission.VIEW_AUDIT_LOGS,
        ],
        UserRole.INSURER: [
            # Insurer can manage claims and view policies
            Permission.CREATE_POLICY,
            Permission.VIEW_POLICY,
            Permission.APPROVE_CLAIM,
            Permission.REJECT_CLAIM,
            Permission.PAY_CLAIM,
            Permission.VIEW_CLAIM,
            Permission.VIEW_FITNESS_DATA,
        ],
        UserRole.ORACLE: [
            # Oracle can submit and view fitness data
            Permission.UPDATE_FITNESS_DATA,
            Permission.VIEW_FITNESS_DATA,
        ],
        UserRole.HOLDER: [
            # Holder can view own policies and claims, submit claims
            Permission.VIEW_POLICY,
            Permission.SUBMIT_CLAIM,
            Permission.VIEW_CLAIM,
        ],
    }

    # Action to permission mapping
    ACTION_PERMISSION_MAP: Dict[str, Permission] = {
        TransactionAction.CREATE_POLICY.value: Permission.CREATE_POLICY,
        TransactionAction.ACTIVATE_POLICY.value: Permission.ACTIVATE_POLICY,
        TransactionAction.DEACTIVATE_POLICY.value: Permission.DEACTIVATE_POLICY,
        TransactionAction.SUBMIT_CLAIM.value: Permission.SUBMIT_CLAIM,
        TransactionAction.APPROVE_CLAIM.value: Permission.APPROVE_CLAIM,
        TransactionAction.REJECT_CLAIM.value: Permission.REJECT_CLAIM,
        TransactionAction.PAY_CLAIM.value: Permission.PAY_CLAIM,
        TransactionAction.UPDATE_FITNESS_DATA.value: Permission.UPDATE_FITNESS_DATA,
    }

    def __init__(self):
        """Initialize access controller"""
        logger.info("Access controller initialized")

    def check_permission(
        self, user_role: UserRole, permission: Permission
    ) -> bool:
        """
        Check if a user role has a specific permission

        Args:
            user_role: User's role
            permission: Permission to check

        Returns:
            True if user has permission, False otherwise
        """
        if user_role not in self.ROLE_PERMISSIONS:
            logger.warning(f"Unknown role: {user_role}")
            return False

        has_permission = permission in self.ROLE_PERMISSIONS[user_role]
        logger.debug(
            f"Permission check: role={user_role}, permission={permission}, "
            f"result={has_permission}"
        )
        return has_permission

    def check_action_permission(
        self, user_role: UserRole, action: str
    ) -> Tuple[bool, str]:
        """
        Check if a user role can perform a specific action

        Args:
            user_role: User's role
            action: Action to perform

        Returns:
            Tuple of (allowed, message)
        """
        # Get required permission for action
        permission = self.ACTION_PERMISSION_MAP.get(action)

        if permission is None:
            logger.warning(f"Unknown action: {action}")
            return False, f"Unknown action: {action}"

        # Check if user has permission
        if not self.check_permission(user_role, permission):
            logger.warning(
                f"Access denied: role={user_role}, action={action}, "
                f"required_permission={permission}"
            )
            return False, f"Access denied: {user_role} cannot perform {action}"

        logger.info(f"Access granted: role={user_role}, action={action}")
        return True, "Access granted"

    def validate_role(self, role: str) -> Tuple[bool, str]:
        """
        Validate if a role is valid

        Args:
            role: Role to validate

        Returns:
            Tuple of (valid, message)
        """
        try:
            UserRole(role)
            return True, f"Role {role} is valid"
        except ValueError:
            logger.warning(f"Invalid role: {role}")
            return False, f"Invalid role: {role}"

    def get_role_permissions(self, user_role: UserRole) -> List[Permission]:
        """
        Get all permissions for a role

        Args:
            user_role: User's role

        Returns:
            List of permissions for the role
        """
        return self.ROLE_PERMISSIONS.get(user_role, [])

    def get_role_actions(self, user_role: UserRole) -> List[str]:
        """
        Get all actions allowed for a role

        Args:
            user_role: User's role

        Returns:
            List of actions allowed for the role
        """
        permissions = self.get_role_permissions(user_role)
        actions = []

        for action, permission in self.ACTION_PERMISSION_MAP.items():
            if permission in permissions:
                actions.append(action)

        return actions

    def can_view_policy(
        self, user_role: UserRole, user_id: str, policy_holder_id: str
    ) -> bool:
        """
        Check if a user can view a policy

        Args:
            user_role: User's role
            user_id: User's ID
            policy_holder_id: Policy holder's ID

        Returns:
            True if user can view policy, False otherwise
        """
        # Admin can view all policies
        if user_role == UserRole.ADMIN:
            return True

        # Insurer can view all policies
        if user_role == UserRole.INSURER:
            return True

        # Holder can only view own policies
        if user_role == UserRole.HOLDER:
            return user_id == policy_holder_id

        # Oracle cannot view policies
        return False

    def can_view_claim(
        self, user_role: UserRole, user_id: str, claim_holder_id: str
    ) -> bool:
        """
        Check if a user can view a claim

        Args:
            user_role: User's role
            user_id: User's ID
            claim_holder_id: Claim holder's ID

        Returns:
            True if user can view claim, False otherwise
        """
        # Admin can view all claims
        if user_role == UserRole.ADMIN:
            return True

        # Insurer can view all claims
        if user_role == UserRole.INSURER:
            return True

        # Holder can only view own claims
        if user_role == UserRole.HOLDER:
            return user_id == claim_holder_id

        # Oracle cannot view claims
        return False

    def can_view_fitness_data(
        self, user_role: UserRole, user_id: str, data_owner_id: str
    ) -> bool:
        """
        Check if a user can view fitness data

        Args:
            user_role: User's role
            user_id: User's ID
            data_owner_id: Fitness data owner's ID

        Returns:
            True if user can view fitness data, False otherwise
        """
        # Admin can view all fitness data
        if user_role == UserRole.ADMIN:
            return True

        # Insurer can view all fitness data
        if user_role == UserRole.INSURER:
            return True

        # Oracle can view all fitness data
        if user_role == UserRole.ORACLE:
            return True

        # Holder can only view own fitness data
        if user_role == UserRole.HOLDER:
            return user_id == data_owner_id

        return False


# Global access controller instance
_access_controller: Optional[AccessController] = None


def get_access_controller() -> AccessController:
    """
    Get or create global access controller instance

    Returns:
        AccessController instance
    """
    global _access_controller
    if _access_controller is None:
        _access_controller = AccessController()
    return _access_controller
