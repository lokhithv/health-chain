"""Integration tests for end-to-end workflows"""

import pytest
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import threading
import time

from database.db import Base
from core.state_manager import StateManager
from core.blockchain import Blockchain
from core.crypto import CryptoManager
from core.transaction import Transaction
from services.policy_manager import PolicyManager
from services.claim_manager import ClaimManager
from services.fitness_tracker import FitnessTracker
from services.discount_calculator import DiscountCalculator
from services.fraud_detector import FraudDetector
from services.audit_logger import AuditLogger
from models.enums import (
    TransactionAction,
    PolicyStatus,
    ClaimStatus,
)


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
def blockchain(db_session):
    """Create a blockchain instance"""
    private_key, public_key = CryptoManager.generate_keypair()
    validator_address = CryptoManager.get_address_from_public_key(public_key)
    
    bc = Blockchain(
        validator_address=validator_address,
        validator_private_key=private_key,
    )
    bc.state_manager = StateManager(db_session)
    bc.state_manager.initialize()
    return bc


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


class TestEndToEndTransactionFlow:
    """Test complete end-to-end transaction flows"""

    def test_complete_policy_to_claim_flow(
        self,
        state_manager,
        policy_manager,
        claim_manager,
        fraud_detector,
    ):
        """Test complete flow: create policy -> submit claim -> approve -> pay"""
        # Step 1: Create policy
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True
        assert policy_id is not None

        # Verify policy was created
        policy = state_manager.get_policy(policy_id)
        assert policy is not None
        assert policy["status"] == PolicyStatus.ACTIVE.value

        # Step 2: Submit claim
        tx_submit = Transaction(
            sender="USER001",
            nonce=1,
            action=TransactionAction.SUBMIT_CLAIM,
            data={
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical expenses",
            },
        )
        success, message, claim_id = claim_manager.handle_submit_claim(tx_submit)
        assert success is True
        assert claim_id is not None

        # Verify claim was created
        claim = state_manager.get_claim(claim_id)
        assert claim is not None
        assert claim["status"] == ClaimStatus.PENDING.value
        assert claim["amount"] == 5000.0

        # Step 3: Check fraud detection
        risk_score, details = fraud_detector.detect_fraud(claim_id, policy_id)
        assert risk_score >= 0
        assert risk_score <= 1.0

        # Step 4: Approve claim
        tx_approve = Transaction(
            sender="INSURER001",
            nonce=2,
            action=TransactionAction.APPROVE_CLAIM,
            data={"claim_id": claim_id},
        )
        success, message = claim_manager.handle_approve_claim(tx_approve)
        assert success is True

        # Verify claim was approved
        claim = state_manager.get_claim(claim_id)
        assert claim["status"] == ClaimStatus.APPROVED.value

        # Step 5: Pay claim
        tx_pay = Transaction(
            sender="INSURER001",
            nonce=3,
            action=TransactionAction.PAY_CLAIM,
            data={"claim_id": claim_id},
        )
        success, message = claim_manager.handle_pay_claim(tx_pay)
        assert success is True

        # Verify claim was paid
        claim = state_manager.get_claim(claim_id)
        assert claim["status"] == ClaimStatus.PAID.value
        assert claim["paid_at"] is not None

    def test_policy_activation_deactivation_flow(
        self,
        state_manager,
        policy_manager,
    ):
        """Test policy activation and deactivation flow"""
        # Create policy
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        # Verify policy is active
        policy = state_manager.get_policy(policy_id)
        assert policy["status"] == PolicyStatus.ACTIVE.value

        # Deactivate policy
        tx_deactivate = Transaction(
            sender="INSURER001",
            nonce=2,
            action=TransactionAction.DEACTIVATE_POLICY,
            data={"policy_id": policy_id},
        )
        success, message = policy_manager.handle_deactivate_policy(tx_deactivate)
        assert success is True

        # Verify policy is inactive
        policy = state_manager.get_policy(policy_id)
        assert policy["status"] == PolicyStatus.INACTIVE.value

        # Activate policy again
        tx_activate = Transaction(
            sender="INSURER001",
            nonce=3,
            action=TransactionAction.ACTIVATE_POLICY,
            data={"policy_id": policy_id},
        )
        success, message = policy_manager.handle_activate_policy(tx_activate)
        assert success is True

        # Verify policy is active again
        policy = state_manager.get_policy(policy_id)
        assert policy["status"] == PolicyStatus.ACTIVE.value

    def test_fitness_data_to_discount_flow(
        self,
        state_manager,
        fitness_tracker,
        discount_calculator,
        policy_manager,
    ):
        """Test fitness data tracking and discount calculation flow"""
        # Create policy
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        # Submit fitness data
        tx_fitness = Transaction(
            sender="ORACLE001",
            nonce=1,
            action=TransactionAction.UPDATE_FITNESS_DATA,
            data={
                "user_id": "USER001",
                "steps": 15000,
                "heart_rate": 75,
                "sleep_hours": 8.0,
            },
        )
        success, message, fitness_id = fitness_tracker.handle_update_fitness_data(
            tx_fitness
        )
        assert success is True

        # Calculate discount
        discount, details = discount_calculator.calculate_discount("USER001")
        assert discount > 0
        assert discount <= 20

        # Apply discount to policy
        success, message, applied_discount = (
            discount_calculator.apply_discount_to_policy(policy_id, "USER001")
        )
        assert success is True
        assert applied_discount == discount

        # Verify policy has discount
        policy = state_manager.get_policy(policy_id)
        assert policy["discount_percentage"] == discount


class TestPolicyManagement:
    """Test policy creation and management workflows"""

    def test_create_multiple_policies_for_holder(self, state_manager, policy_manager):
        """Test creating multiple policies for same holder"""
        holder_id = "USER001"

        # Create first policy
        tx1 = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": holder_id,
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success1, message1, policy_id1 = policy_manager.handle_create_policy(tx1)
        assert success1 is True

        # Create second policy
        tx2 = Transaction(
            sender="INSURER001",
            nonce=2,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": holder_id,
                "coverage_amount": 50000,
                "premium": 250,
            },
        )
        success2, message2, policy_id2 = policy_manager.handle_create_policy(tx2)
        assert success2 is True

        # Verify both policies exist
        policies = state_manager.get_policies_by_holder(holder_id)
        assert len(policies) == 2
        assert policy_id1 in [p["id"] for p in policies]
        assert policy_id2 in [p["id"] for p in policies]

    def test_policy_status_transitions(self, state_manager, policy_manager):
        """Test valid policy status transitions"""
        # Create policy (starts as ACTIVE)
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        policy = state_manager.get_policy(policy_id)
        assert policy["status"] == PolicyStatus.ACTIVE.value

        # Deactivate
        tx_deactivate = Transaction(
            sender="INSURER001",
            nonce=2,
            action=TransactionAction.DEACTIVATE_POLICY,
            data={"policy_id": policy_id},
        )
        success, message = policy_manager.handle_deactivate_policy(tx_deactivate)
        assert success is True

        policy = state_manager.get_policy(policy_id)
        assert policy["status"] == PolicyStatus.INACTIVE.value

        # Reactivate
        tx_activate = Transaction(
            sender="INSURER001",
            nonce=3,
            action=TransactionAction.ACTIVATE_POLICY,
            data={"policy_id": policy_id},
        )
        success, message = policy_manager.handle_activate_policy(tx_activate)
        assert success is True

        policy = state_manager.get_policy(policy_id)
        assert policy["status"] == PolicyStatus.ACTIVE.value


class TestClaimProcessing:
    """Test claim submission and processing workflows"""

    def test_multiple_claims_for_policy(self, state_manager, policy_manager, claim_manager):
        """Test submitting multiple claims for same policy"""
        # Create policy
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        # Submit first claim
        tx_claim1 = Transaction(
            sender="USER001",
            nonce=1,
            action=TransactionAction.SUBMIT_CLAIM,
            data={
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical expenses",
            },
        )
        success1, message1, claim_id1 = claim_manager.handle_submit_claim(tx_claim1)
        assert success1 is True

        # Submit second claim
        tx_claim2 = Transaction(
            sender="USER001",
            nonce=2,
            action=TransactionAction.SUBMIT_CLAIM,
            data={
                "policy_id": policy_id,
                "amount": 3000,
                "description": "Dental expenses",
            },
        )
        success2, message2, claim_id2 = claim_manager.handle_submit_claim(tx_claim2)
        assert success2 is True

        # Verify both claims exist
        claims = state_manager.get_claims_by_policy(policy_id)
        assert len(claims) == 2
        assert claim_id1 in [c["id"] for c in claims]
        assert claim_id2 in [c["id"] for c in claims]

    def test_claim_rejection_flow(self, state_manager, policy_manager, claim_manager):
        """Test claim rejection workflow"""
        # Create policy
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        # Submit claim
        tx_submit = Transaction(
            sender="USER001",
            nonce=1,
            action=TransactionAction.SUBMIT_CLAIM,
            data={
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical expenses",
            },
        )
        success, message, claim_id = claim_manager.handle_submit_claim(tx_submit)
        assert success is True

        # Reject claim
        tx_reject = Transaction(
            sender="INSURER001",
            nonce=2,
            action=TransactionAction.REJECT_CLAIM,
            data={"claim_id": claim_id},
        )
        success, message = claim_manager.handle_reject_claim(tx_reject)
        assert success is True

        # Verify claim is rejected
        claim = state_manager.get_claim(claim_id)
        assert claim["status"] == ClaimStatus.REJECTED.value


class TestFitnessDataTracking:
    """Test fitness data tracking and wellness metrics"""

    def test_fitness_data_accumulation(self, state_manager, fitness_tracker):
        """Test accumulating fitness data over time"""
        user_id = "USER001"

        # Add fitness data for multiple days
        for i in range(5):
            tx = Transaction(
                sender="ORACLE001",
                nonce=i + 1,
                action=TransactionAction.UPDATE_FITNESS_DATA,
                data={
                    "user_id": user_id,
                    "steps": 10000 + (i * 1000),
                    "heart_rate": 70 + i,
                    "sleep_hours": 7.0 + (i * 0.2),
                },
            )
            success, message, fitness_id = fitness_tracker.handle_update_fitness_data(tx)
            assert success is True

        # Verify all data was stored
        fitness_data = state_manager.get_fitness_data_by_user(user_id)
        assert len(fitness_data) == 5

        # Verify metrics calculation
        metrics = fitness_tracker.calculate_wellness_metrics(user_id)
        assert metrics["data_points"] == 5
        assert metrics["average_steps"] > 0
        assert metrics["average_heart_rate"] > 0
        assert metrics["average_sleep"] > 0

    def test_wellness_score_calculation(self, state_manager, fitness_tracker):
        """Test wellness score calculation"""
        user_id = "USER001"

        # Add healthy fitness data
        for i in range(3):
            state_manager.add_fitness_data(
                fitness_id=f"FIT{i:03d}",
                user_id=user_id,
                steps=15000,
                heart_rate=75,
                sleep_hours=8.0,
            )

        # Calculate wellness score
        score = fitness_tracker.get_wellness_score(user_id)
        assert score > 0
        assert score <= 100


class TestFraudDetection:
    """Test fraud detection workflows"""

    def test_fraud_detection_high_amount(self, state_manager, fraud_detector, policy_manager, claim_manager):
        """Test fraud detection for high claim amounts"""
        # Create policy with limited coverage
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 10000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        # Submit claim exceeding coverage
        tx_submit = Transaction(
            sender="USER001",
            nonce=1,
            action=TransactionAction.SUBMIT_CLAIM,
            data={
                "policy_id": policy_id,
                "amount": 15000,  # Exceeds coverage
                "description": "Medical expenses",
            },
        )
        success, message, claim_id = claim_manager.handle_submit_claim(tx_submit)
        # Claim may fail if validation prevents exceeding coverage
        if success:
            # Check fraud detection
            risk_score, details = fraud_detector.detect_fraud(claim_id, policy_id)
            assert risk_score >= 0  # Should have some risk
            assert risk_score <= 1.0

    def test_fraud_detection_multiple_claims(self, state_manager, fraud_detector, policy_manager, claim_manager):
        """Test fraud detection for multiple claims in short time"""
        # Create policy
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        # Submit multiple claims
        claim_ids = []
        for i in range(4):
            tx_submit = Transaction(
                sender="USER001",
                nonce=i + 1,
                action=TransactionAction.SUBMIT_CLAIM,
                data={
                    "policy_id": policy_id,
                    "amount": 5000,
                    "description": f"Claim {i+1}",
                },
            )
            success, message, claim_id = claim_manager.handle_submit_claim(tx_submit)
            assert success is True
            claim_ids.append(claim_id)

        # Check fraud detection for last claim
        risk_score, details = fraud_detector.detect_fraud(claim_ids[-1], policy_id)
        assert risk_score >= 0
        assert risk_score <= 1.0


class TestStatePersistenceAndRecovery:
    """Test state persistence and recovery"""

    def test_state_persistence_after_operations(self, db_session, state_manager):
        """Test that state is persisted after operations"""
        # Create policy
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        # Create claim
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        # Add fitness data
        state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=10000,
            heart_rate=72,
            sleep_hours=8.0,
        )

        # Create new state manager with same database
        new_manager = StateManager(db_session)
        new_manager.initialize()

        # Verify all data is recovered
        policy = new_manager.get_policy("POL001")
        assert policy is not None
        assert policy["holder_id"] == "USER001"

        claim = new_manager.get_claim("CLM001")
        assert claim is not None
        assert claim["policy_id"] == "POL001"

        fitness_data = new_manager.get_fitness_data_by_user("USER001")
        assert len(fitness_data) == 1

    def test_state_snapshot_consistency(self, state_manager):
        """Test state snapshot consistency"""
        # Create multiple entities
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
        state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=10000,
            heart_rate=72,
            sleep_hours=8.0,
        )

        # Get snapshot
        snapshot = state_manager.get_state_snapshot()

        # Verify snapshot contains all entities
        assert len(snapshot["policies"]) == 1
        assert len(snapshot["claims"]) == 1
        assert len(snapshot["fitness_data"]) == 1
        assert "timestamp" in snapshot


class TestConcurrentTransactionHandling:
    """Test concurrent transaction handling"""

    @pytest.mark.skip(reason="SQLite doesn't support concurrent access from multiple threads in tests")
    def test_concurrent_policy_creation(self, state_manager, policy_manager):
        """Test creating policies concurrently"""
        results = []
        errors = []

        def create_policy(holder_id, nonce):
            try:
                tx = Transaction(
                    sender="INSURER001",
                    nonce=nonce,
                    action=TransactionAction.CREATE_POLICY,
                    data={
                        "holder_id": holder_id,
                        "coverage_amount": 100000,
                        "premium": 500,
                    },
                )
                success, message, policy_id = policy_manager.handle_create_policy(tx)
                results.append((success, policy_id))
            except Exception as e:
                errors.append(str(e))

        # Create threads for concurrent policy creation
        threads = []
        for i in range(5):
            thread = threading.Thread(
                target=create_policy,
                args=(f"USER{i:03d}", i + 1),
            )
            threads.append(thread)
            thread.start()

        # Wait for all threads
        for thread in threads:
            thread.join()

        # Verify all policies were created
        assert len(errors) == 0
        assert len(results) == 5
        assert all(r[0] is True for r in results)

        # Verify all policies exist
        all_policies = state_manager.get_all_policies()
        assert len(all_policies) == 5

    @pytest.mark.skip(reason="SQLite doesn't support concurrent access from multiple threads in tests")
    def test_concurrent_claim_submission(self, state_manager, policy_manager, claim_manager):
        """Test submitting claims concurrently"""
        # Create policy first
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        results = []
        errors = []

        def submit_claim(claim_num, nonce):
            try:
                tx = Transaction(
                    sender="USER001",
                    nonce=nonce,
                    action=TransactionAction.SUBMIT_CLAIM,
                    data={
                        "policy_id": policy_id,
                        "amount": 5000,
                        "description": f"Claim {claim_num}",
                    },
                )
                success, message, claim_id = claim_manager.handle_submit_claim(tx)
                results.append((success, claim_id))
            except Exception as e:
                errors.append(str(e))

        # Create threads for concurrent claim submission
        threads = []
        for i in range(5):
            thread = threading.Thread(
                target=submit_claim,
                args=(i + 1, i + 1),
            )
            threads.append(thread)
            thread.start()

        # Wait for all threads
        for thread in threads:
            thread.join()

        # Verify all claims were submitted
        assert len(errors) == 0
        assert len(results) == 5
        assert all(r[0] is True for r in results)

        # Verify all claims exist
        claims = state_manager.get_claims_by_policy(policy_id)
        assert len(claims) == 5


class TestAccessControlIntegration:
    """Test access control integration with transactions"""

    def test_policy_creation_by_insurer(self, state_manager, policy_manager):
        """Test that INSURER can create policies"""
        tx = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx)
        assert success is True
        assert policy_id is not None

    def test_claim_submission_by_holder(self, state_manager, policy_manager, claim_manager):
        """Test that HOLDER can submit claims"""
        # Create policy first
        tx_create = Transaction(
            sender="INSURER001",
            nonce=1,
            action=TransactionAction.CREATE_POLICY,
            data={
                "holder_id": "USER001",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        success, message, policy_id = policy_manager.handle_create_policy(tx_create)
        assert success is True

        # Submit claim as holder
        tx_submit = Transaction(
            sender="USER001",
            nonce=1,
            action=TransactionAction.SUBMIT_CLAIM,
            data={
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical expenses",
            },
        )
        success, message, claim_id = claim_manager.handle_submit_claim(tx_submit)
        assert success is True
        assert claim_id is not None

    def test_fitness_data_update_by_oracle(self, state_manager, fitness_tracker):
        """Test that ORACLE can update fitness data"""
        tx = Transaction(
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
        success, message, fitness_id = fitness_tracker.handle_update_fitness_data(tx)
        assert success is True
        assert fitness_id is not None
