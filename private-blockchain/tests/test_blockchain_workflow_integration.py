"""Integration tests for blockchain recording workflow"""

import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import Mock
from datetime import datetime

from services.blockchain_transaction_handler import BlockchainTransactionHandler
from core.transaction import Transaction
from models.enums import TransactionAction


# Strategies

@st.composite
def claim_ids(draw):
    """Generate valid claim IDs"""
    return f"CLM-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def user_addresses(draw):
    """Generate valid Ethereum-like addresses"""
    return f"0x{draw(st.text(alphabet='0123456789abcdef', min_size=40, max_size=40))}"


@st.composite
def decisions(draw):
    """Generate valid decisions"""
    return draw(st.sampled_from(["APPROVED", "REJECTED"]))


@st.composite
def reasons(draw):
    """Generate valid reasons"""
    return draw(st.text(min_size=10, max_size=100))


@st.composite
def verification_details(draw):
    """Generate verification details"""
    return {
        "document_id": f"DOC-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}",
        "verification_status": draw(st.sampled_from(["VERIFIED", "FAILED"])),
        "authenticity_score": draw(st.floats(min_value=0.0, max_value=1.0)),
    }


# Fixtures

@pytest.fixture
def mock_blockchain():
    """Create mock blockchain"""
    return Mock()


@pytest.fixture
def mock_state_manager():
    """Create mock state manager"""
    return Mock()


@pytest.fixture
def handler(mock_blockchain, mock_state_manager):
    """Create handler with mocks"""
    return BlockchainTransactionHandler(mock_blockchain, mock_state_manager)


# Property Tests

class TestClaimStatusTransitionValidity:
    """Property 5: Claim Status Transition Validity
    
    For any claim, state transitions must follow valid paths: 
    PENDING → (APPROVED or REJECTED), APPROVED → PAID, REJECTED → (terminal), 
    PAID → (terminal).
    
    Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5, 6.6
    """

    @given(
        claim_id=claim_ids(),
        decision=decisions(),
        reason=reasons(),
        verification_details=verification_details(),
        sender=user_addresses(),
    )
    @settings(max_examples=100)
    def test_approved_decision_updates_claim_status(
        self, handler, mock_blockchain, mock_state_manager,
        claim_id, decision, reason, verification_details, sender
    ):
        """Test that APPROVED decision updates claim status"""
        # Setup
        decision = "APPROVED"
        mock_blockchain.get_nonce.return_value = 1
        mock_blockchain.add_transaction.return_value = (True, "Added")
        mock_state_manager.update_claim_status.return_value = (True, "Updated")

        # Execute
        success, message = handler.record_claim_decision(
            claim_id, decision, reason, verification_details, sender
        )

        # Verify: status updated to APPROVED
        assert success is True
        calls = mock_state_manager.update_claim_status.call_args_list
        assert any("APPROVED" in str(call) for call in calls)

    @given(
        claim_id=claim_ids(),
        decision=decisions(),
        reason=reasons(),
        verification_details=verification_details(),
        sender=user_addresses(),
    )
    @settings(max_examples=100)
    def test_rejected_decision_updates_claim_status(
        self, handler, mock_blockchain, mock_state_manager,
        claim_id, decision, reason, verification_details, sender
    ):
        """Test that REJECTED decision updates claim status"""
        # Setup
        decision = "REJECTED"
        mock_blockchain.get_nonce.return_value = 1
        mock_blockchain.add_transaction.return_value = (True, "Added")
        mock_state_manager.update_claim_status.return_value = (True, "Updated")

        # Execute
        success, message = handler.record_claim_decision(
            claim_id, decision, reason, verification_details, sender
        )

        # Verify: status updated to REJECTED
        assert success is True
        calls = mock_state_manager.update_claim_status.call_args_list
        assert any("REJECTED" in str(call) for call in calls)

    @given(
        claim_id=claim_ids(),
        reason=reasons(),
        verification_details=verification_details(),
        sender=user_addresses(),
    )
    @settings(max_examples=100)
    def test_invalid_decision_rejected(
        self, handler, claim_id, reason, verification_details, sender
    ):
        """Test that invalid decisions are rejected"""
        # Setup: invalid decision
        invalid_decision = "INVALID"

        # Execute
        success, message = handler.record_claim_decision(
            claim_id, invalid_decision, reason, verification_details, sender
        )

        # Verify: rejected
        assert success is False
        assert "invalid" in message.lower()


class TestBlockchainTransactionImmutability:
    """Property 6: Blockchain Transaction Immutability
    
    For any claim decision (APPROVED or REJECTED), once recorded on the blockchain, 
    the decision cannot be changed and must be retrievable from the blockchain.
    
    Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5, 6.6
    """

    @given(
        claim_id=claim_ids(),
        decision=decisions(),
        reason=reasons(),
        verification_details=verification_details(),
        sender=user_addresses(),
    )
    @settings(max_examples=100)
    def test_transaction_contains_decision_data(
        self, handler, mock_blockchain, mock_state_manager,
        claim_id, decision, reason, verification_details, sender
    ):
        """Test that transaction contains decision data"""
        # Setup
        mock_blockchain.get_nonce.return_value = 1
        mock_blockchain.add_transaction.return_value = (True, "Added")
        mock_state_manager.update_claim_status.return_value = (True, "Updated")

        # Execute
        success, message = handler.record_claim_decision(
            claim_id, decision, reason, verification_details, sender
        )

        # Verify: transaction contains decision data
        assert success is True
        call_args = mock_blockchain.add_transaction.call_args
        transaction = call_args[0][0]
        assert transaction.data["claim_id"] == claim_id
        assert transaction.data["decision"] == decision
        assert transaction.data["reason"] == reason

    @given(
        claim_id=claim_ids(),
        decision=decisions(),
        reason=reasons(),
        verification_details=verification_details(),
        sender=user_addresses(),
    )
    @settings(max_examples=100)
    def test_transaction_action_matches_decision(
        self, handler, mock_blockchain, mock_state_manager,
        claim_id, decision, reason, verification_details, sender
    ):
        """Test that transaction action matches decision"""
        # Setup
        mock_blockchain.get_nonce.return_value = 1
        mock_blockchain.add_transaction.return_value = (True, "Added")
        mock_state_manager.update_claim_status.return_value = (True, "Updated")

        # Execute
        success, message = handler.record_claim_decision(
            claim_id, decision, reason, verification_details, sender
        )

        # Verify: action matches decision
        assert success is True
        call_args = mock_blockchain.add_transaction.call_args
        transaction = call_args[0][0]
        
        if decision == "APPROVED":
            assert transaction.action == TransactionAction.APPROVE_CLAIM
        else:
            assert transaction.action == TransactionAction.REJECT_CLAIM

    @given(
        claim_id=claim_ids(),
        decision=decisions(),
        reason=reasons(),
        verification_details=verification_details(),
        sender=user_addresses(),
    )
    @settings(max_examples=100)
    def test_transaction_failure_prevents_status_update(
        self, handler, mock_blockchain, mock_state_manager,
        claim_id, decision, reason, verification_details, sender
    ):
        """Test that transaction failure prevents status update"""
        # Setup: transaction fails
        mock_blockchain.get_nonce.return_value = 1
        mock_blockchain.add_transaction.return_value = (False, "Failed")

        # Execute
        success, message = handler.record_claim_decision(
            claim_id, decision, reason, verification_details, sender
        )

        # Verify: status not updated
        assert success is False
        mock_state_manager.update_claim_status.assert_not_called()

    @given(
        claim_id=claim_ids(),
        decision=decisions(),
        reason=reasons(),
        verification_details=verification_details(),
        sender=user_addresses(),
    )
    @settings(max_examples=100)
    def test_transaction_retry_on_failure(
        self, handler, mock_blockchain, mock_state_manager,
        claim_id, decision, reason, verification_details, sender
    ):
        """Test that transaction retries on failure"""
        # Setup: first attempt fails, second succeeds
        mock_blockchain.get_nonce.return_value = 1
        mock_blockchain.add_transaction.side_effect = [
            (False, "Temporary failure"),
            (True, "Added"),
        ]
        mock_state_manager.update_claim_status.return_value = (True, "Updated")

        # Execute with patched sleep
        from unittest.mock import patch
        with patch("time.sleep"):
            success, message = handler.record_claim_decision(
                claim_id, decision, reason, verification_details, sender
            )

        # Verify: retried and succeeded
        assert success is True
        assert mock_blockchain.add_transaction.call_count == 2
