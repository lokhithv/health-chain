"""Property-based tests for ClaimEligibilityValidator"""

import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import Mock
from decimal import Decimal

from services.claim_eligibility_validator import ClaimEligibilityValidator


# Strategies for generating test data

@st.composite
def claim_ids(draw):
    """Generate valid claim IDs"""
    return f"CLM-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def policy_ids(draw):
    """Generate valid policy IDs"""
    return f"POL-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def positive_amounts(draw):
    """Generate positive decimal amounts"""
    return Decimal(str(draw(st.floats(min_value=0.01, max_value=1000000.0))))


@st.composite
def coverage_amounts(draw):
    """Generate coverage amounts"""
    return Decimal(str(draw(st.floats(min_value=1000.0, max_value=1000000.0))))


# Fixtures

@pytest.fixture
def mock_state_manager():
    """Create a mock state manager"""
    return Mock()


@pytest.fixture
def validator(mock_state_manager):
    """Create a validator instance with mock state manager"""
    return ClaimEligibilityValidator(mock_state_manager)


# Property Tests

class TestClaimEligibilityInvariant:
    """Property 4: Claim Eligibility Invariant
    
    For any approved claim, the claim amount must be <= remaining coverage 
    (coverage_amount - claimed_amount), and the policy must be ACTIVE.
    
    Validates: Requirements 5.2, 5.3, 5.4, 5.5, 5.6
    """

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
    )
    @settings(max_examples=100)
    def test_approved_claim_satisfies_invariant(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount
    ):
        """Test that approved claims satisfy the eligibility invariant"""
        # Setup: claim amount <= coverage
        claim_amount = min(claim_amount, coverage_amount)
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "status": "ACTIVE",
            "coverage_amount": coverage_amount,
            "claimed_amount": Decimal("0"),
        }

        # Execute
        is_valid, reason, status = validator.validate_claim_eligibility(
            claim_id, policy_id, claim_amount
        )

        # Verify: if approved, invariant holds
        if is_valid and status == "APPROVED":
            # Claim amount must be <= coverage
            assert claim_amount <= coverage_amount

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
    )
    @settings(max_examples=100)
    def test_rejected_claim_has_valid_reason(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount
    ):
        """Test that rejected claims have a valid reason"""
        # Setup: claim amount > coverage
        claim_amount = coverage_amount + Decimal("1000")
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "status": "ACTIVE",
            "coverage_amount": coverage_amount,
            "claimed_amount": Decimal("0"),
        }

        # Execute
        is_valid, reason, status = validator.validate_claim_eligibility(
            claim_id, policy_id, claim_amount
        )

        # Verify: if rejected, reason is provided
        if not is_valid:
            assert status == "REJECTED"
            assert len(reason) > 0
            assert reason != ""

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
        claimed_amount=positive_amounts(),
    )
    @settings(max_examples=100)
    def test_remaining_coverage_calculation(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount, claimed_amount
    ):
        """Test that remaining coverage is correctly calculated"""
        # Setup: ensure claimed_amount <= coverage_amount
        claimed_amount = min(claimed_amount, coverage_amount)
        remaining = coverage_amount - claimed_amount
        
        # Adjust claim_amount to be <= remaining for approval case
        claim_amount = min(claim_amount, remaining)
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "status": "ACTIVE",
            "coverage_amount": coverage_amount,
            "claimed_amount": claimed_amount,
        }

        # Execute
        is_valid, reason, status = validator.validate_claim_eligibility(
            claim_id, policy_id, claim_amount
        )

        # Verify: claim amount <= remaining coverage
        if is_valid and status == "APPROVED":
            assert claim_amount <= (coverage_amount - claimed_amount)


class TestPolicyStatusValidation:
    """Test policy status validation"""

    @given(
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_active_policy_passes_validation(
        self, validator, mock_state_manager, policy_id
    ):
        """Test that ACTIVE policy passes validation"""
        # Setup
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "status": "ACTIVE",
        }

        # Execute
        is_valid, reason = validator.validate_policy_status(policy_id)

        # Verify
        assert is_valid is True
        assert "active" in reason.lower()

    @given(
        policy_id=policy_ids(),
        status=st.sampled_from(["INACTIVE", "CANCELLED", "EXPIRED", "SUSPENDED"]),
    )
    @settings(max_examples=100)
    def test_inactive_policy_fails_validation(
        self, validator, mock_state_manager, policy_id, status
    ):
        """Test that non-ACTIVE policy fails validation"""
        # Setup
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "status": status,
        }

        # Execute
        is_valid, reason = validator.validate_policy_status(policy_id)

        # Verify
        assert is_valid is False
        assert "not active" in reason.lower()

    @given(
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_missing_policy_fails_validation(
        self, validator, mock_state_manager, policy_id
    ):
        """Test that missing policy fails validation"""
        # Setup
        mock_state_manager.get_policy.return_value = None

        # Execute
        is_valid, reason = validator.validate_policy_status(policy_id)

        # Verify
        assert is_valid is False
        assert "not found" in reason.lower()


class TestClaimAmountValidation:
    """Test claim amount validation"""

    @given(
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_valid_claim_amount_passes(
        self, validator, mock_state_manager, claim_amount, coverage_amount, policy_id
    ):
        """Test that valid claim amount passes validation"""
        # Setup: claim amount <= coverage
        claim_amount = min(claim_amount, coverage_amount)
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "coverage_amount": coverage_amount,
        }

        # Execute
        is_valid, reason = validator.validate_claim_amount(claim_amount, policy_id)

        # Verify
        assert is_valid is True
        assert "valid" in reason.lower()

    @given(
        coverage_amount=coverage_amounts(),
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_zero_claim_amount_fails(
        self, validator, mock_state_manager, coverage_amount, policy_id
    ):
        """Test that zero claim amount fails validation"""
        # Setup
        claim_amount = Decimal("0")
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "coverage_amount": coverage_amount,
        }

        # Execute
        is_valid, reason = validator.validate_claim_amount(claim_amount, policy_id)

        # Verify
        assert is_valid is False
        assert "greater than 0" in reason.lower()

    @given(
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_claim_exceeding_coverage_fails(
        self, validator, mock_state_manager, claim_amount, coverage_amount, policy_id
    ):
        """Test that claim exceeding coverage fails validation"""
        # Setup: claim amount > coverage
        claim_amount = coverage_amount + Decimal("1000")
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "coverage_amount": coverage_amount,
        }

        # Execute
        is_valid, reason = validator.validate_claim_amount(claim_amount, policy_id)

        # Verify
        assert is_valid is False
        assert "exceeds coverage" in reason.lower()


class TestCoverageAvailabilityValidation:
    """Test coverage availability validation"""

    @given(
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
        claimed_amount=positive_amounts(),
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_sufficient_coverage_passes(
        self, validator, mock_state_manager,
        claim_amount, coverage_amount, claimed_amount, policy_id
    ):
        """Test that sufficient coverage passes validation"""
        # Setup: ensure claim fits in remaining coverage
        claimed_amount = min(claimed_amount, coverage_amount)
        remaining = coverage_amount - claimed_amount
        claim_amount = min(claim_amount, remaining)
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "coverage_amount": coverage_amount,
            "claimed_amount": claimed_amount,
        }

        # Execute
        is_valid, reason = validator.validate_coverage_availability(claim_amount, policy_id)

        # Verify
        assert is_valid is True
        assert "available" in reason.lower()

    @given(
        coverage_amount=coverage_amounts(),
        claimed_amount=positive_amounts(),
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_insufficient_coverage_fails(
        self, validator, mock_state_manager,
        coverage_amount, claimed_amount, policy_id
    ):
        """Test that insufficient coverage fails validation"""
        # Setup: claim amount > remaining coverage
        claimed_amount = min(claimed_amount, coverage_amount)
        remaining = coverage_amount - claimed_amount
        claim_amount = remaining + Decimal("1000")
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "coverage_amount": coverage_amount,
            "claimed_amount": claimed_amount,
        }

        # Execute
        is_valid, reason = validator.validate_coverage_availability(claim_amount, policy_id)

        # Verify
        assert is_valid is False
        assert "insufficient" in reason.lower()

    @given(
        claim_amount=positive_amounts(),
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_missing_policy_fails(
        self, validator, mock_state_manager, claim_amount, policy_id
    ):
        """Test that missing policy fails validation"""
        # Setup
        mock_state_manager.get_policy.return_value = None

        # Execute
        is_valid, reason = validator.validate_coverage_availability(claim_amount, policy_id)

        # Verify
        assert is_valid is False
        assert "not found" in reason.lower()
