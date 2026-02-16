"""
Test to diagnose recent claims retrieval issue
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock
from decimal import Decimal
from services.fraud_detector import FraudDetector


@pytest.fixture
def mock_state_manager():
    """Create a mock state manager"""
    manager = Mock()
    return manager


@pytest.fixture
def fraud_detector(mock_state_manager):
    """Create fraud detector instance"""
    return FraudDetector(mock_state_manager)


class TestRecentClaimsRetrieval:
    """Test recent claims retrieval"""

    def test_get_recent_claims_filters_by_date(self, fraud_detector, mock_state_manager):
        """Test that _get_recent_claims properly filters by date"""
        
        # Create claims with different dates
        now = datetime.utcnow()
        claims = [
            {
                "id": "1",
                "created_at": now.isoformat(),  # Today
                "amount": "1000",
                "policy_id": "policy_123"
            },
            {
                "id": "2",
                "created_at": (now - timedelta(days=5)).isoformat(),  # 5 days ago
                "amount": "1000",
                "policy_id": "policy_123"
            },
            {
                "id": "3",
                "created_at": (now - timedelta(days=10)).isoformat(),  # 10 days ago
                "amount": "1000",
                "policy_id": "policy_123"
            },
            {
                "id": "4",
                "created_at": (now - timedelta(days=35)).isoformat(),  # 35 days ago (outside 30-day window)
                "amount": "1000",
                "policy_id": "policy_123"
            },
        ]
        
        mock_state_manager.get_claims_by_policy.return_value = claims
        
        # Get recent claims (30 days)
        recent_claims = fraud_detector._get_recent_claims("policy_123", days=30)
        
        print(f"\nTotal claims: {len(claims)}")
        print(f"Recent claims (30 days): {len(recent_claims)}")
        print(f"Recent claim IDs: {[c['id'] for c in recent_claims]}")
        
        # Should have 3 claims (today, 5 days ago, 10 days ago)
        # Should NOT have the claim from 35 days ago
        assert len(recent_claims) == 3, f"Expected 3 recent claims, got {len(recent_claims)}"
        assert "1" in [c["id"] for c in recent_claims]
        assert "2" in [c["id"] for c in recent_claims]
        assert "3" in [c["id"] for c in recent_claims]
        assert "4" not in [c["id"] for c in recent_claims]

    def test_claim_frequency_with_multiple_claims(self, fraud_detector, mock_state_manager):
        """Test claim frequency scoring with multiple claims"""
        
        now = datetime.utcnow()
        claims = [
            {"id": "1", "created_at": now.isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "2", "created_at": (now - timedelta(days=2)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "3", "created_at": (now - timedelta(days=4)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "4", "created_at": (now - timedelta(days=6)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "5", "created_at": (now - timedelta(days=8)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
        ]
        
        mock_state_manager.get_claims_by_policy.return_value = claims
        
        # Get frequency score
        frequency_score = fraud_detector._check_claim_frequency("policy_123")
        
        print(f"\nClaims in 30 days: {len(claims)}")
        print(f"Frequency score: {frequency_score}")
        
        # 5 claims should give 0.60 score
        assert frequency_score == 0.60, f"Expected 0.60 for 5 claims, got {frequency_score}"

    def test_claim_frequency_with_4_claims(self, fraud_detector, mock_state_manager):
        """Test claim frequency scoring with exactly 4 claims"""
        
        now = datetime.utcnow()
        claims = [
            {"id": "1", "created_at": now.isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "2", "created_at": (now - timedelta(days=3)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "3", "created_at": (now - timedelta(days=6)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "4", "created_at": (now - timedelta(days=9)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
        ]
        
        mock_state_manager.get_claims_by_policy.return_value = claims
        
        frequency_score = fraud_detector._check_claim_frequency("policy_123")
        
        print(f"\nClaims in 30 days: {len(claims)}")
        print(f"Frequency score: {frequency_score}")
        
        # 4 claims should give 0.60 score
        assert frequency_score == 0.60, f"Expected 0.60 for 4 claims, got {frequency_score}"

    def test_claim_frequency_with_3_claims(self, fraud_detector, mock_state_manager):
        """Test claim frequency scoring with exactly 3 claims"""
        
        now = datetime.utcnow()
        claims = [
            {"id": "1", "created_at": now.isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "2", "created_at": (now - timedelta(days=5)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
            {"id": "3", "created_at": (now - timedelta(days=10)).isoformat(), "amount": "1000", "policy_id": "policy_123"},
        ]
        
        mock_state_manager.get_claims_by_policy.return_value = claims
        
        frequency_score = fraud_detector._check_claim_frequency("policy_123")
        
        print(f"\nClaims in 30 days: {len(claims)}")
        print(f"Frequency score: {frequency_score}")
        
        # 3 claims should give 0.40 score
        assert frequency_score == 0.40, f"Expected 0.40 for 3 claims, got {frequency_score}"

    def test_claim_frequency_with_1_claim(self, fraud_detector, mock_state_manager):
        """Test claim frequency scoring with only 1 claim"""
        
        now = datetime.utcnow()
        claims = [
            {"id": "1", "created_at": now.isoformat(), "amount": "1000", "policy_id": "policy_123"},
        ]
        
        mock_state_manager.get_claims_by_policy.return_value = claims
        
        frequency_score = fraud_detector._check_claim_frequency("policy_123")
        
        print(f"\nClaims in 30 days: {len(claims)}")
        print(f"Frequency score: {frequency_score}")
        
        # 1 claim should give 0.0 score
        assert frequency_score == 0.0, f"Expected 0.0 for 1 claim, got {frequency_score}"

    def test_claim_frequency_with_no_claims(self, fraud_detector, mock_state_manager):
        """Test claim frequency scoring with no claims"""
        
        mock_state_manager.get_claims_by_policy.return_value = []
        
        frequency_score = fraud_detector._check_claim_frequency("policy_123")
        
        print(f"\nClaims in 30 days: 0")
        print(f"Frequency score: {frequency_score}")
        
        # 0 claims should give 0.0 score
        assert frequency_score == 0.0, f"Expected 0.0 for 0 claims, got {frequency_score}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
