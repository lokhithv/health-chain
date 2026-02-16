"""Unit tests for business logic services"""

import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.db import Base
from core.state_manager import StateManager
from services.policy_manager import PolicyManager
from services.claim_manager import ClaimManager
from services.fitness_tracker import FitnessTracker
from services.discount_calculator import DiscountCalculator
from services.fraud_detector import FraudDetector
from services.audit_logger import AuditLogger
from core.transaction import Transaction
from models.enums import TransactionAction, PolicyStatus, ClaimStatus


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
def state_manager(db_session):
    """Create a state manager instance"""
    manager = StateManager(db_session)
    manager.initialize()
    return manager


@pytest.fixture
def policy_manager(state_manager):
    """Create a policy manager instance"""
    return PolicyManager(state_manager)


@pytest.fixture
def claim_manager(state_manager):
    """Create a claim manager instance"""
    return ClaimManager(state_manager)


@pytest.fixture
def fitness_tracker(state_manager):
    """Create a fitness tracker instance"""
    return FitnessTracker(state_manager)


@pytest.fixture
def discount_calculator(state_manager, fitness_tracker):
    """Create a discount calculator instance"""
    return DiscountCalculator(state_manager, fitness_tracker)


@pytest.fixture
def fraud_detector(state_manager):
    """Create a fraud detector instance"""
    return FraudDetector(state_manager)


@pytest.fixture
def audit_logger(state_manager):
    """Create an audit logger instance"""
    return AuditLogger(state_manager)


class TestPolicyManager:
    """Test policy manager functionality"""

    def test_handle_create_policy(self, policy_manager):
        """Test handling createPolicy transaction"""
        transaction = Transaction(
            sender="USER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )

        success, message, policy_id = policy_manager.handle_create_policy(transaction)

        assert success is True
        assert policy_id is not None
        assert "created successfully" in message

    def test_handle_activate_policy(self, policy_manager, state_manager):
        """Test handling activatePolicy transaction"""
        # Create a policy first
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        # Deactivate it
        state_manager.update_policy_status("POL001", PolicyStatus.INACTIVE.value)

        # Now activate it
        transaction = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.ACTIVATE_POLICY,
            data={"policy_id": "POL001"},
        )

        success, message = policy_manager.handle_activate_policy(transaction)

        assert success is True
        assert "activated successfully" in message

    def test_handle_deactivate_policy(self, policy_manager, state_manager):
        """Test handling deactivatePolicy transaction"""
        # Create a policy first
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        # Deactivate it
        transaction = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.DEACTIVATE_POLICY,
            data={"policy_id": "POL001"},
        )

        success, message = policy_manager.handle_deactivate_policy(transaction)

        assert success is True
        assert "deactivated successfully" in message


class TestClaimManager:
    """Test claim manager functionality"""

    def test_handle_submit_claim(self, claim_manager, state_manager):
        """Test handling submitClaim transaction"""
        # Create a policy first
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        # Submit a claim
        transaction = Transaction(
            sender="USER001",
            nonce=1,
            action=TransactionAction.SUBMIT_CLAIM,
            data={
                "policy_id": "POL001",
                "amount": 5000,
                "description": "Medical expenses",
            },
        )

        success, message, claim_id = claim_manager.handle_submit_claim(transaction)

        assert success is True
        assert claim_id is not None
        assert "submitted successfully" in message

    def test_handle_approve_claim(self, claim_manager, state_manager):
        """Test handling approveClaim transaction"""
        # Create policy and claim
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        # Approve the claim
        transaction = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.APPROVE_CLAIM,
            data={"claim_id": "CLM001"},
        )

        success, message = claim_manager.handle_approve_claim(transaction)

        assert success is True
        assert "approved successfully" in message

    def test_handle_reject_claim(self, claim_manager, state_manager):
        """Test handling rejectClaim transaction"""
        # Create policy and claim
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        # Reject the claim
        transaction = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.REJECT_CLAIM,
            data={"claim_id": "CLM001"},
        )

        success, message = claim_manager.handle_reject_claim(transaction)

        assert success is True
        assert "rejected successfully" in message

    def test_handle_pay_claim(self, claim_manager, state_manager):
        """Test handling payClaim transaction"""
        # Create policy and claim
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        # Approve the claim first
        state_manager.update_claim_status("CLM001", ClaimStatus.APPROVED.value)

        # Pay the claim
        transaction = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.PAY_CLAIM,
            data={"claim_id": "CLM001"},
        )

        success, message = claim_manager.handle_pay_claim(transaction)

        assert success is True
        assert "paid successfully" in message


class TestFitnessTracker:
    """Test fitness tracker functionality"""

    def test_handle_update_fitness_data(self, fitness_tracker):
        """Test handling updateFitnessData transaction"""
        transaction = Transaction(
            sender="ORACLE001",
            nonce=1,
            action=TransactionAction.UPDATE_FITNESS_DATA,
            data={
                "user_id": "USER001",
                "steps": 10000,
                "heart_rate": 72,
                "sleep_hours": 8.0,
            },
        )

        success, message, fitness_id = fitness_tracker.handle_update_fitness_data(transaction)

        assert success is True
        assert fitness_id is not None
        assert "added successfully" in message

    def test_calculate_wellness_metrics(self, fitness_tracker, state_manager):
        """Test calculating wellness metrics"""
        # Add fitness data
        state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=10000,
            heart_rate=72,
            sleep_hours=8.0,
        )
        state_manager.add_fitness_data(
            fitness_id="FIT002",
            user_id="USER001",
            steps=12000,
            heart_rate=70,
            sleep_hours=7.5,
        )

        metrics = fitness_tracker.calculate_wellness_metrics("USER001")

        assert metrics["average_steps"] == 11000
        assert metrics["average_heart_rate"] == 71
        assert metrics["average_sleep"] == 7.75
        assert metrics["data_points"] == 2

    def test_get_wellness_score(self, fitness_tracker, state_manager):
        """Test calculating wellness score"""
        # Add healthy fitness data
        state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=15000,
            heart_rate=75,
            sleep_hours=8.0,
        )

        score = fitness_tracker.get_wellness_score("USER001")

        assert score > 0
        assert score <= 100


class TestDiscountCalculator:
    """Test discount calculator functionality"""

    def test_calculate_discount_with_healthy_data(self, discount_calculator, state_manager):
        """Test calculating discount with healthy fitness data"""
        # Add healthy fitness data
        state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=15000,
            heart_rate=75,
            sleep_hours=8.0,
        )

        discount, details = discount_calculator.calculate_discount("USER001")

        assert discount > 0
        assert discount <= 20

    def test_apply_discount_to_policy(self, discount_calculator, state_manager):
        """Test applying discount to policy"""
        # Create policy
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        # Add fitness data
        state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=15000,
            heart_rate=75,
            sleep_hours=8.0,
        )

        success, message, discount = discount_calculator.apply_discount_to_policy(
            "POL001", "USER001"
        )

        assert success is True
        assert discount is not None
        assert discount > 0


class TestFraudDetector:
    """Test fraud detector functionality"""

    def test_detect_fraud_low_risk(self, fraud_detector, state_manager):
        """Test fraud detection with low-risk claim"""
        # Create policy and claim
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        risk_score, details = fraud_detector.detect_fraud("CLM001", "POL001")

        assert risk_score >= 0
        assert risk_score <= 1.0

    def test_detect_fraud_high_amount(self, fraud_detector, state_manager):
        """Test fraud detection with high claim amount"""
        # Create policy and claim with high amount
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("150000"),  # Exceeds coverage
            description="Medical expenses",
        )

        risk_score, details = fraud_detector.detect_fraud("CLM001", "POL001")

        assert risk_score > 0.4  # Should have high risk

    def test_get_fraud_investigation_list(self, fraud_detector, state_manager):
        """Test getting fraud investigation list"""
        # Create policy and high-risk claim
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
            fraud_risk_score=0.8,
        )

        investigation_list = fraud_detector.get_fraud_investigation_list()

        assert len(investigation_list) >= 1


class TestAuditLogger:
    """Test audit logger functionality"""

    def test_log_policy_creation(self, audit_logger, state_manager):
        """Test logging policy creation"""
        policy_data = {
            "id": "POL001",
            "holder_id": "USER001",
            "coverage_amount": 100000,
            "premium": 500,
        }

        success = audit_logger.log_policy_creation("ADMIN001", "POL001", policy_data)

        assert success is True

    def test_get_entity_history(self, audit_logger, state_manager):
        """Test getting entity history"""
        # Create a policy
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        # Get history
        history = audit_logger.get_entity_history("Policy", "POL001")

        assert len(history) >= 1

    def test_get_audit_summary(self, audit_logger, state_manager):
        """Test getting audit summary"""
        # Create some entities
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        summary = audit_logger.get_audit_summary()

        assert "total_logs" in summary
        assert "actions" in summary
        assert "actors" in summary
