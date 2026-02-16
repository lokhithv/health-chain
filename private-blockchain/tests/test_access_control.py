"""Unit tests and property-based tests for access control module"""

import pytest
from hypothesis import given, strategies as st

from core.access_control import AccessController, Permission, get_access_controller
from models.enums import UserRole, TransactionAction


@pytest.fixture
def access_controller():
    """Create an access controller instance"""
    return AccessController()


class TestAccessControllerBasics:
    """Test basic access controller functionality"""

    def test_access_controller_initialization(self, access_controller):
        """Test that access controller initializes correctly"""
        assert access_controller is not None
        assert len(access_controller.ROLE_PERMISSIONS) == 4
        assert UserRole.ADMIN in access_controller.ROLE_PERMISSIONS
        assert UserRole.INSURER in access_controller.ROLE_PERMISSIONS
        assert UserRole.ORACLE in access_controller.ROLE_PERMISSIONS
        assert UserRole.HOLDER in access_controller.ROLE_PERMISSIONS

    def test_get_access_controller_singleton(self):
        """Test that get_access_controller returns a singleton"""
        controller1 = get_access_controller()
        controller2 = get_access_controller()
        assert controller1 is controller2


class TestRolePermissions:
    """Test role-based permission checking"""

    def test_admin_has_all_permissions(self, access_controller):
        """Test that ADMIN role has all permissions"""
        admin_permissions = access_controller.get_role_permissions(UserRole.ADMIN)
        assert len(admin_permissions) == 14
        assert Permission.CREATE_POLICY in admin_permissions
        assert Permission.APPROVE_CLAIM in admin_permissions
        assert Permission.UPDATE_FITNESS_DATA in admin_permissions
        assert Permission.MANAGE_USERS in admin_permissions

    def test_insurer_permissions(self, access_controller):
        """Test that INSURER role has correct permissions"""
        insurer_permissions = access_controller.get_role_permissions(UserRole.INSURER)
        assert Permission.CREATE_POLICY in insurer_permissions
        assert Permission.APPROVE_CLAIM in insurer_permissions
        assert Permission.REJECT_CLAIM in insurer_permissions
        assert Permission.PAY_CLAIM in insurer_permissions
        assert Permission.VIEW_POLICY in insurer_permissions
        assert Permission.VIEW_CLAIM in insurer_permissions
        assert Permission.VIEW_FITNESS_DATA in insurer_permissions
        # Insurer should not have admin permissions
        assert Permission.MANAGE_USERS not in insurer_permissions
        assert Permission.MANAGE_ROLES not in insurer_permissions

    def test_oracle_permissions(self, access_controller):
        """Test that ORACLE role has correct permissions"""
        oracle_permissions = access_controller.get_role_permissions(UserRole.ORACLE)
        assert Permission.UPDATE_FITNESS_DATA in oracle_permissions
        assert Permission.VIEW_FITNESS_DATA in oracle_permissions
        # Oracle should not have claim or policy permissions
        assert Permission.APPROVE_CLAIM not in oracle_permissions
        assert Permission.CREATE_POLICY not in oracle_permissions

    def test_holder_permissions(self, access_controller):
        """Test that HOLDER role has correct permissions"""
        holder_permissions = access_controller.get_role_permissions(UserRole.HOLDER)
        assert Permission.VIEW_POLICY in holder_permissions
        assert Permission.SUBMIT_CLAIM in holder_permissions
        assert Permission.VIEW_CLAIM in holder_permissions
        # Holder should not have admin or approval permissions
        assert Permission.APPROVE_CLAIM not in holder_permissions
        assert Permission.MANAGE_USERS not in holder_permissions


class TestPermissionChecking:
    """Test permission checking logic"""

    def test_check_permission_admin(self, access_controller):
        """Test that admin can perform any permission"""
        assert access_controller.check_permission(UserRole.ADMIN, Permission.CREATE_POLICY)
        assert access_controller.check_permission(UserRole.ADMIN, Permission.APPROVE_CLAIM)
        assert access_controller.check_permission(UserRole.ADMIN, Permission.UPDATE_FITNESS_DATA)
        assert access_controller.check_permission(UserRole.ADMIN, Permission.MANAGE_USERS)

    def test_check_permission_insurer(self, access_controller):
        """Test insurer permission checking"""
        assert access_controller.check_permission(UserRole.INSURER, Permission.APPROVE_CLAIM)
        assert access_controller.check_permission(UserRole.INSURER, Permission.CREATE_POLICY)
        assert not access_controller.check_permission(UserRole.INSURER, Permission.MANAGE_USERS)
        assert not access_controller.check_permission(UserRole.INSURER, Permission.UPDATE_FITNESS_DATA)

    def test_check_permission_oracle(self, access_controller):
        """Test oracle permission checking"""
        assert access_controller.check_permission(UserRole.ORACLE, Permission.UPDATE_FITNESS_DATA)
        assert access_controller.check_permission(UserRole.ORACLE, Permission.VIEW_FITNESS_DATA)
        assert not access_controller.check_permission(UserRole.ORACLE, Permission.APPROVE_CLAIM)
        assert not access_controller.check_permission(UserRole.ORACLE, Permission.CREATE_POLICY)

    def test_check_permission_holder(self, access_controller):
        """Test holder permission checking"""
        assert access_controller.check_permission(UserRole.HOLDER, Permission.VIEW_POLICY)
        assert access_controller.check_permission(UserRole.HOLDER, Permission.SUBMIT_CLAIM)
        assert not access_controller.check_permission(UserRole.HOLDER, Permission.APPROVE_CLAIM)
        assert not access_controller.check_permission(UserRole.HOLDER, Permission.UPDATE_FITNESS_DATA)


class TestActionPermissions:
    """Test action-based permission checking"""

    def test_check_action_permission_admin(self, access_controller):
        """Test that admin can perform all actions"""
        allowed, message = access_controller.check_action_permission(
            UserRole.ADMIN, TransactionAction.CREATE_POLICY.value
        )
        assert allowed is True

        allowed, message = access_controller.check_action_permission(
            UserRole.ADMIN, TransactionAction.APPROVE_CLAIM.value
        )
        assert allowed is True

        allowed, message = access_controller.check_action_permission(
            UserRole.ADMIN, TransactionAction.UPDATE_FITNESS_DATA.value
        )
        assert allowed is True

    def test_check_action_permission_insurer(self, access_controller):
        """Test insurer action permissions"""
        # Insurer can approve claims
        allowed, message = access_controller.check_action_permission(
            UserRole.INSURER, TransactionAction.APPROVE_CLAIM.value
        )
        assert allowed is True

        # Insurer can create policies
        allowed, message = access_controller.check_action_permission(
            UserRole.INSURER, TransactionAction.CREATE_POLICY.value
        )
        assert allowed is True

        # Insurer cannot update fitness data
        allowed, message = access_controller.check_action_permission(
            UserRole.INSURER, TransactionAction.UPDATE_FITNESS_DATA.value
        )
        assert allowed is False
        assert "Access denied" in message

    def test_check_action_permission_oracle(self, access_controller):
        """Test oracle action permissions"""
        # Oracle can update fitness data
        allowed, message = access_controller.check_action_permission(
            UserRole.ORACLE, TransactionAction.UPDATE_FITNESS_DATA.value
        )
        assert allowed is True

        # Oracle cannot approve claims
        allowed, message = access_controller.check_action_permission(
            UserRole.ORACLE, TransactionAction.APPROVE_CLAIM.value
        )
        assert allowed is False

    def test_check_action_permission_holder(self, access_controller):
        """Test holder action permissions"""
        # Holder can submit claims
        allowed, message = access_controller.check_action_permission(
            UserRole.HOLDER, TransactionAction.SUBMIT_CLAIM.value
        )
        assert allowed is True

        # Holder cannot approve claims
        allowed, message = access_controller.check_action_permission(
            UserRole.HOLDER, TransactionAction.APPROVE_CLAIM.value
        )
        assert allowed is False

    def test_check_action_permission_invalid_action(self, access_controller):
        """Test checking permission for invalid action"""
        allowed, message = access_controller.check_action_permission(
            UserRole.ADMIN, "invalidAction"
        )
        assert allowed is False
        assert "Unknown action" in message


class TestRoleValidation:
    """Test role validation"""

    def test_validate_valid_roles(self, access_controller):
        """Test validation of valid roles"""
        for role in [UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]:
            valid, message = access_controller.validate_role(role.value)
            assert valid is True
            assert "valid" in message

    def test_validate_invalid_role(self, access_controller):
        """Test validation of invalid role"""
        valid, message = access_controller.validate_role("INVALID_ROLE")
        assert valid is False
        assert "Invalid role" in message


class TestRoleActions:
    """Test getting allowed actions for roles"""

    def test_get_role_actions_admin(self, access_controller):
        """Test getting actions for admin role"""
        actions = access_controller.get_role_actions(UserRole.ADMIN)
        assert len(actions) == 8
        assert TransactionAction.CREATE_POLICY.value in actions
        assert TransactionAction.APPROVE_CLAIM.value in actions
        assert TransactionAction.UPDATE_FITNESS_DATA.value in actions

    def test_get_role_actions_insurer(self, access_controller):
        """Test getting actions for insurer role"""
        actions = access_controller.get_role_actions(UserRole.INSURER)
        assert TransactionAction.CREATE_POLICY.value in actions
        assert TransactionAction.APPROVE_CLAIM.value in actions
        assert TransactionAction.REJECT_CLAIM.value in actions
        assert TransactionAction.PAY_CLAIM.value in actions
        assert TransactionAction.UPDATE_FITNESS_DATA.value not in actions

    def test_get_role_actions_oracle(self, access_controller):
        """Test getting actions for oracle role"""
        actions = access_controller.get_role_actions(UserRole.ORACLE)
        assert TransactionAction.UPDATE_FITNESS_DATA.value in actions
        assert TransactionAction.APPROVE_CLAIM.value not in actions

    def test_get_role_actions_holder(self, access_controller):
        """Test getting actions for holder role"""
        actions = access_controller.get_role_actions(UserRole.HOLDER)
        assert TransactionAction.SUBMIT_CLAIM.value in actions
        assert TransactionAction.APPROVE_CLAIM.value not in actions


class TestDataAccessControl:
    """Test data-level access control"""

    def test_can_view_policy_admin(self, access_controller):
        """Test that admin can view any policy"""
        assert access_controller.can_view_policy(UserRole.ADMIN, "user1", "user2")
        assert access_controller.can_view_policy(UserRole.ADMIN, "user1", "user1")

    def test_can_view_policy_insurer(self, access_controller):
        """Test that insurer can view any policy"""
        assert access_controller.can_view_policy(UserRole.INSURER, "user1", "user2")
        assert access_controller.can_view_policy(UserRole.INSURER, "user1", "user1")

    def test_can_view_policy_holder(self, access_controller):
        """Test that holder can only view own policies"""
        assert access_controller.can_view_policy(UserRole.HOLDER, "user1", "user1")
        assert not access_controller.can_view_policy(UserRole.HOLDER, "user1", "user2")

    def test_can_view_policy_oracle(self, access_controller):
        """Test that oracle cannot view policies"""
        assert not access_controller.can_view_policy(UserRole.ORACLE, "user1", "user1")
        assert not access_controller.can_view_policy(UserRole.ORACLE, "user1", "user2")

    def test_can_view_claim_admin(self, access_controller):
        """Test that admin can view any claim"""
        assert access_controller.can_view_claim(UserRole.ADMIN, "user1", "user2")
        assert access_controller.can_view_claim(UserRole.ADMIN, "user1", "user1")

    def test_can_view_claim_insurer(self, access_controller):
        """Test that insurer can view any claim"""
        assert access_controller.can_view_claim(UserRole.INSURER, "user1", "user2")
        assert access_controller.can_view_claim(UserRole.INSURER, "user1", "user1")

    def test_can_view_claim_holder(self, access_controller):
        """Test that holder can only view own claims"""
        assert access_controller.can_view_claim(UserRole.HOLDER, "user1", "user1")
        assert not access_controller.can_view_claim(UserRole.HOLDER, "user1", "user2")

    def test_can_view_claim_oracle(self, access_controller):
        """Test that oracle cannot view claims"""
        assert not access_controller.can_view_claim(UserRole.ORACLE, "user1", "user1")
        assert not access_controller.can_view_claim(UserRole.ORACLE, "user1", "user2")

    def test_can_view_fitness_data_admin(self, access_controller):
        """Test that admin can view any fitness data"""
        assert access_controller.can_view_fitness_data(UserRole.ADMIN, "user1", "user2")
        assert access_controller.can_view_fitness_data(UserRole.ADMIN, "user1", "user1")

    def test_can_view_fitness_data_insurer(self, access_controller):
        """Test that insurer can view any fitness data"""
        assert access_controller.can_view_fitness_data(UserRole.INSURER, "user1", "user2")
        assert access_controller.can_view_fitness_data(UserRole.INSURER, "user1", "user1")

    def test_can_view_fitness_data_oracle(self, access_controller):
        """Test that oracle can view any fitness data"""
        assert access_controller.can_view_fitness_data(UserRole.ORACLE, "user1", "user2")
        assert access_controller.can_view_fitness_data(UserRole.ORACLE, "user1", "user1")

    def test_can_view_fitness_data_holder(self, access_controller):
        """Test that holder can only view own fitness data"""
        assert access_controller.can_view_fitness_data(UserRole.HOLDER, "user1", "user1")
        assert not access_controller.can_view_fitness_data(UserRole.HOLDER, "user1", "user2")


class TestPropertyBasedAccess:
    """Property-based tests for access control - Validates: Requirements 10.1, 10.2, 10.3, 10.4, 10.5"""

    @given(
        role=st.sampled_from([UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]),
        action=st.sampled_from([a.value for a in TransactionAction]),
    )
    def test_action_permission_consistency(self, role, action):
        """
        Property: For any role and action combination, the permission check should be consistent
        and deterministic - calling it multiple times should return the same result.
        
        **Validates: Requirements 10.1, 10.2, 10.3, 10.4, 10.5**
        """
        access_controller = AccessController()
        # Check permission multiple times
        result1, _ = access_controller.check_action_permission(role, action)
        result2, _ = access_controller.check_action_permission(role, action)
        result3, _ = access_controller.check_action_permission(role, action)

        # All results should be identical
        assert result1 == result2 == result3

    @given(
        role=st.sampled_from([UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]),
    )
    def test_admin_has_all_actions(self, role):
        """
        Property: ADMIN role should be able to perform all actions.
        
        **Validates: Requirement 10.2**
        """
        access_controller = AccessController()
        if role == UserRole.ADMIN:
            for action in [a.value for a in TransactionAction]:
                allowed, _ = access_controller.check_action_permission(role, action)
                assert allowed is True

    @given(
        user_id=st.text(min_size=1, max_size=50),
        holder_id=st.text(min_size=1, max_size=50),
    )
    def test_holder_view_policy_consistency(self, user_id, holder_id):
        """
        Property: For HOLDER role, can_view_policy should return True only when user_id equals holder_id.
        
        **Validates: Requirement 10.1**
        """
        access_controller = AccessController()
        result = access_controller.can_view_policy(UserRole.HOLDER, user_id, holder_id)
        assert result == (user_id == holder_id)

    @given(
        user_id=st.text(min_size=1, max_size=50),
        data_owner_id=st.text(min_size=1, max_size=50),
    )
    def test_holder_view_fitness_data_consistency(self, user_id, data_owner_id):
        """
        Property: For HOLDER role, can_view_fitness_data should return True only when user_id equals data_owner_id.
        
        **Validates: Requirement 10.1**
        """
        access_controller = AccessController()
        result = access_controller.can_view_fitness_data(UserRole.HOLDER, user_id, data_owner_id)
        assert result == (user_id == data_owner_id)

    @given(
        role=st.sampled_from([UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]),
        user_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=50),
    )
    def test_policy_view_permissions_hierarchy(self, role, user_id, policy_holder_id):
        """
        Property: Policy viewing permissions should follow a hierarchy:
        - ADMIN can always view
        - INSURER can always view
        - HOLDER can only view own
        - ORACLE cannot view
        
        **Validates: Requirement 10.1**
        """
        access_controller = AccessController()
        result = access_controller.can_view_policy(role, user_id, policy_holder_id)

        if role == UserRole.ADMIN or role == UserRole.INSURER:
            assert result is True
        elif role == UserRole.HOLDER:
            assert result == (user_id == policy_holder_id)
        elif role == UserRole.ORACLE:
            assert result is False

    @given(
        role=st.sampled_from([UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]),
        user_id=st.text(min_size=1, max_size=50),
        claim_holder_id=st.text(min_size=1, max_size=50),
    )
    def test_claim_view_permissions_hierarchy(self, role, user_id, claim_holder_id):
        """
        Property: Claim viewing permissions should follow a hierarchy:
        - ADMIN can always view
        - INSURER can always view
        - HOLDER can only view own
        - ORACLE cannot view
        
        **Validates: Requirement 10.1**
        """
        access_controller = AccessController()
        result = access_controller.can_view_claim(role, user_id, claim_holder_id)

        if role == UserRole.ADMIN or role == UserRole.INSURER:
            assert result is True
        elif role == UserRole.HOLDER:
            assert result == (user_id == claim_holder_id)
        elif role == UserRole.ORACLE:
            assert result is False

    @given(
        role=st.sampled_from([UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]),
        user_id=st.text(min_size=1, max_size=50),
        data_owner_id=st.text(min_size=1, max_size=50),
    )
    def test_fitness_data_view_permissions_hierarchy(self, role, user_id, data_owner_id):
        """
        Property: Fitness data viewing permissions should follow a hierarchy:
        - ADMIN can always view
        - INSURER can always view
        - ORACLE can always view
        - HOLDER can only view own
        
        **Validates: Requirement 10.1**
        """
        access_controller = AccessController()
        result = access_controller.can_view_fitness_data(role, user_id, data_owner_id)

        if role == UserRole.ADMIN or role == UserRole.INSURER or role == UserRole.ORACLE:
            assert result is True
        elif role == UserRole.HOLDER:
            assert result == (user_id == data_owner_id)

    @given(
        role=st.sampled_from([UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]),
    )
    def test_role_permissions_non_empty(self, role):
        """
        Property: Every role should have at least one permission.
        
        **Validates: Requirement 10.1**
        """
        access_controller = AccessController()
        permissions = access_controller.get_role_permissions(role)
        assert len(permissions) > 0

    @given(
        role=st.sampled_from([UserRole.ADMIN, UserRole.INSURER, UserRole.ORACLE, UserRole.HOLDER]),
    )
    def test_role_actions_non_empty(self, role):
        """
        Property: Every role should have at least one allowed action.
        
        **Validates: Requirement 10.1**
        """
        access_controller = AccessController()
        actions = access_controller.get_role_actions(role)
        assert len(actions) > 0
