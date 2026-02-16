"""Integration tests for claim eligibility validation workflow"""

import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import Mock
from decimal import Decimal

from services.claim_eligibility_validator import ClaimEligibilityValidator


# Strategies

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
    """Generate positive amounts"""
    return Decimal(str(draw(st.floats(min_value=100.0, max_value=1000000.0))))


@st.composite
def coverage_amounts(draw):
    """Generate coverage amounts"""
    return Decimal(str(draw(st.floats(min_value=10000.0, max_value=1000000.0))))


# Fixtures

@pytest.fixture
def mock_state_manager():
    """Create mock state manager"""
    return Mock()


@pytest.fixture
def validator(mock_state_manager):
    """Create validator with mock state manager"""
    return ClaimEligibilityValidator(mock_state_manager)


# Property Tests

class TestClaimEligibilityInvariant:
    """Property 4: Claim Eligibility Invariant
    
    For any approved claim, the claim amount must be <= remaining coverage, 
    and the policy must be ACTIVE.
    
    Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7
    """

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
    )
    @settings(max_examples=100)
    def test_successful_eligibility_validation(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount
    ):
        """Test successful eligibility validation"""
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

        # Verify: approved
        assert is_valid is True
        assert status == "APPROVED"

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
    )
    @settings(max_examples=100)
    def test_claim_exceeding_coverage_rejected(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount
    ):
        """Test that claims exceeding coverage are rejected"""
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

        # Verify: rejected
        assert is_valid is False
        assert status == "REJECTED"
        assert "exceeds coverage" in reason.lower()

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
        claimed_amount=positive_amounts(),
    )
    @settings(max_examples=100)
    def test_insufficient_remaining_coverage_rejected(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount, claimed_amount
    ):
        """Test that claims exceeding remaining coverage are rejected"""
        # Setup: ensure claimed_amount <= coverage
        claimed_amount = min(claimed_amount, coverage_amount)
        remaining = coverage_amount - claimed_amount
        
        # Claim amount > remaining
        claim_amount = remaining + Decimal("1000")
        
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

        # Verify: rejected
        assert is_valid is False
        assert status == "REJECTED"
        assert "insufficient" in reason.lower()

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
    )
    @settings(max_examples=100)
    def test_inactive_policy_rejected(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount
    ):
        """Test that claims on inactive policies are rejected"""
        # Setup: policy is inactive
        claim_amount = min(claim_amount, coverage_amount)
        
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "status": "INACTIVE",
            "coverage_amount": coverage_amount,
            "claimed_amount": Decimal("0"),
        }

        # Execute
        is_valid, reason, status = validator.validate_claim_eligibility(
            claim_id, policy_id, claim_amount
        )

        # Verify: rejected
        assert is_valid is False
        assert status == "REJECTED"
        assert "not active" in reason.lower()

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
    )
    @settings(max_examples=100)
    def test_missing_policy_rejected(
        self, validator, mock_state_manager,
        claim_id, policy_id
    ):
        """Test that claims with missing policies are rejected"""
        # Setup: policy not found
        mock_state_manager.get_policy.return_value = None

        # Execute
        is_valid, reason, status = validator.validate_claim_eligibility(
            claim_id, policy_id, Decimal("50000")
        )

        # Verify: rejected
        assert is_valid is False
        assert status == "REJECTED"
        assert "not found" in reason.lower()

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        coverage_amount=coverage_amounts(),
    )
    @settings(max_examples=100)
    def test_zero_claim_amount_rejected(
        self, validator, mock_state_manager,
        claim_id, policy_id, coverage_amount
    ):
        """Test that zero claim amounts are rejected"""
        # Setup
        mock_state_manager.get_policy.return_value = {
            "id": policy_id,
            "status": "ACTIVE",
            "coverage_amount": coverage_amount,
            "claimed_amount": Decimal("0"),
        }

        # Execute
        is_valid, reason, status = validator.validate_claim_eligibility(
            claim_id, policy_id, Decimal("0")
        )

        # Verify: rejected
        assert is_valid is False
        assert status == "REJECTED"
        assert "greater than 0" in reason.lower()

    @given(
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        claim_amount=positive_amounts(),
        coverage_amount=coverage_amounts(),
        claimed_amount=positive_amounts(),
    )
    @settings(max_examples=100)
    def test_valid_claim_within_remaining_coverage(
        self, validator, mock_state_manager,
        claim_id, policy_id, claim_amount, coverage_amount, claimed_amount
    ):
        """Test that valid claims within remaining coverage are approved"""
        # Setup: ensure valid scenario
        claimed_amount = min(claimed_amount, coverage_amount)
        remaining = coverage_amount - claimed_amount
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

        # Verify: approved
        assert is_valid is True
        assert status == "APPROVED"
        assert claim_amount <= (coverage_amount - claimed_amount)
