"""Unit tests for state manager"""

import pytest
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.db import Base
from database.models import Policy, Claim, FitnessData, AuditLog
from core.state_manager import StateManager
from models.enums import PolicyStatus, ClaimStatus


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


class TestPolicyManagement:
    """Test policy management functionality"""

    def test_create_policy(self, state_manager):
        """Test creating a new policy"""
        success, message = state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
            discount_percentage=0.0,
        )

        assert success is True
        assert "created successfully" in message

        # Verify policy was created
        policy = state_manager.get_policy("POL001")
        assert policy is not None
        assert policy["holder_id"] == "USER001"
        assert policy["coverage_amount"] == 100000.0
        assert policy["premium"] == 500.0
        assert policy["status"] == PolicyStatus.ACTIVE.value

    def test_create_duplicate_policy(self, state_manager):
        """Test creating a duplicate policy fails"""
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        success, message = state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER002",
            coverage_amount=Decimal("50000"),
            premium=Decimal("250"),
        )

        assert success is False
        assert "already exists" in message

    def test_get_policy(self, state_manager):
        """Test retrieving a policy"""
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        policy = state_manager.get_policy("POL001")
        assert policy is not None
        assert policy["id"] == "POL001"
        assert policy["holder_id"] == "USER001"

    def test_get_nonexistent_policy(self, state_manager):
        """Test retrieving a nonexistent policy"""
        policy = state_manager.get_policy("NONEXISTENT")
        assert policy is None

    def test_get_policies_by_holder(self, state_manager):
        """Test retrieving policies by holder"""
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
        state_manager.create_policy(
            policy_id="POL002",
            holder_id="USER001",
            coverage_amount=Decimal("50000"),
            premium=Decimal("250"),
        )
        state_manager.create_policy(
            policy_id="POL003",
            holder_id="USER002",
            coverage_amount=Decimal("75000"),
            premium=Decimal("375"),
        )

        policies = state_manager.get_policies_by_holder("USER001")
        assert len(policies) == 2
        assert all(p["holder_id"] == "USER001" for p in policies)

    def test_update_policy_status(self, state_manager):
        """Test updating policy status"""
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        success, message = state_manager.update_policy_status(
            "POL001", PolicyStatus.INACTIVE.value
        )

        assert success is True
        policy = state_manager.get_policy("POL001")
        assert policy["status"] == PolicyStatus.INACTIVE.value

    def test_update_policy_discount(self, state_manager):
        """Test updating policy discount"""
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        success, message = state_manager.update_policy_discount("POL001", 10.0)

        assert success is True
        policy = state_manager.get_policy("POL001")
        assert policy["discount_percentage"] == 10.0


class TestClaimManagement:
    """Test claim management functionality"""

    def test_create_claim(self, state_manager):
        """Test creating a new claim"""
        success, message = state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
            fraud_risk_score=0.1,
        )

        assert success is True
        assert "created successfully" in message

        # Verify claim was created
        claim = state_manager.get_claim("CLM001")
        assert claim is not None
        assert claim["policy_id"] == "POL001"
        assert claim["amount"] == 5000.0
        assert claim["status"] == ClaimStatus.PENDING.value
        assert claim["fraud_risk_score"] == 0.1

    def test_create_duplicate_claim(self, state_manager):
        """Test creating a duplicate claim fails"""
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        success, message = state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("3000"),
            description="Different claim",
        )

        assert success is False
        assert "already exists" in message

    def test_get_claim(self, state_manager):
        """Test retrieving a claim"""
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        claim = state_manager.get_claim("CLM001")
        assert claim is not None
        assert claim["id"] == "CLM001"
        assert claim["policy_id"] == "POL001"

    def test_get_claims_by_policy(self, state_manager):
        """Test retrieving claims by policy"""
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )
        state_manager.create_claim(
            claim_id="CLM002",
            policy_id="POL001",
            amount=Decimal("3000"),
            description="Dental expenses",
        )
        state_manager.create_claim(
            claim_id="CLM003",
            policy_id="POL002",
            amount=Decimal("2000"),
            description="Vision expenses",
        )

        claims = state_manager.get_claims_by_policy("POL001")
        assert len(claims) == 2
        assert all(c["policy_id"] == "POL001" for c in claims)

    def test_update_claim_status(self, state_manager):
        """Test updating claim status"""
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        success, message = state_manager.update_claim_status(
            "CLM001", ClaimStatus.APPROVED.value
        )

        assert success is True
        claim = state_manager.get_claim("CLM001")
        assert claim["status"] == ClaimStatus.APPROVED.value

    def test_update_claim_status_to_paid(self, state_manager):
        """Test updating claim status to PAID sets paid_at"""
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        state_manager.update_claim_status("CLM001", ClaimStatus.PAID.value)

        claim = state_manager.get_claim("CLM001")
        assert claim["status"] == ClaimStatus.PAID.value
        assert claim["paid_at"] is not None

    def test_update_claim_fraud_score(self, state_manager):
        """Test updating claim fraud risk score"""
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
            fraud_risk_score=0.1,
        )

        success, message = state_manager.update_claim_fraud_score("CLM001", 0.8)

        assert success is True
        claim = state_manager.get_claim("CLM001")
        assert claim["fraud_risk_score"] == 0.8


class TestFitnessDataManagement:
    """Test fitness data management functionality"""

    def test_add_fitness_data(self, state_manager):
        """Test adding fitness data"""
        success, message = state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=10000,
            heart_rate=72,
            sleep_hours=8.0,
        )

        assert success is True
        assert "added successfully" in message

        # Verify fitness data was added
        fitness_data = state_manager.get_fitness_data_by_user("USER001")
        assert len(fitness_data) == 1
        assert fitness_data[0]["steps"] == 10000
        assert fitness_data[0]["heart_rate"] == 72
        assert fitness_data[0]["sleep_hours"] == 8.0

    def test_get_fitness_data_by_user(self, state_manager):
        """Test retrieving fitness data by user"""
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
        state_manager.add_fitness_data(
            fitness_id="FIT003",
            user_id="USER002",
            steps=8000,
            heart_rate=75,
            sleep_hours=6.5,
        )

        fitness_data = state_manager.get_fitness_data_by_user("USER001")
        assert len(fitness_data) == 2
        assert all(d["user_id"] == "USER001" for d in fitness_data)

    def test_get_recent_fitness_data(self, state_manager):
        """Test retrieving recent fitness data"""
        # Add old fitness data
        old_date = datetime.utcnow() - timedelta(days=40)
        old_fitness = FitnessData(
            id="FIT_OLD",
            user_id="USER001",
            steps=5000,
            heart_rate=70,
            sleep_hours=7.0,
            timestamp=old_date,
        )
        state_manager.db.add(old_fitness)
        state_manager.db.commit()

        # Add recent fitness data
        state_manager.add_fitness_data(
            fitness_id="FIT001",
            user_id="USER001",
            steps=10000,
            heart_rate=72,
            sleep_hours=8.0,
        )

        # Get recent data (last 30 days)
        recent_data = state_manager.get_recent_fitness_data("USER001", days=30)
        assert len(recent_data) == 1
        assert recent_data[0]["id"] == "FIT001"


class TestAuditLogging:
    """Test audit logging functionality"""

    def test_audit_log_on_policy_creation(self, state_manager):
        """Test that audit log is created on policy creation"""
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        logs = state_manager.get_audit_logs(entity_type="Policy", entity_id="POL001")
        assert len(logs) >= 1
        assert logs[0]["action"] == "CREATE_POLICY"
        assert logs[0]["entity_type"] == "Policy"
        assert logs[0]["entity_id"] == "POL001"

    def test_audit_log_on_policy_status_update(self, state_manager):
        """Test that audit log is created on policy status update"""
        state_manager.create_policy(
            policy_id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )

        state_manager.update_policy_status("POL001", PolicyStatus.INACTIVE.value)

        logs = state_manager.get_audit_logs(entity_type="Policy", entity_id="POL001")
        assert len(logs) >= 2
        assert logs[-1]["action"] == "UPDATE_POLICY_STATUS"

    def test_audit_log_on_claim_creation(self, state_manager):
        """Test that audit log is created on claim creation"""
        state_manager.create_claim(
            claim_id="CLM001",
            policy_id="POL001",
            amount=Decimal("5000"),
            description="Medical expenses",
        )

        logs = state_manager.get_audit_logs(entity_type="Claim", entity_id="CLM001")
        assert len(logs) >= 1
        assert logs[0]["action"] == "CREATE_CLAIM"
        assert logs[0]["entity_type"] == "Claim"
        assert logs[0]["entity_id"] == "CLM001"


class TestStateInitialization:
    """Test state manager initialization"""

    def test_initialize_empty_database(self, db_session):
        """Test initializing state manager with empty database"""
        manager = StateManager(db_session)
        success = manager.initialize()

        assert success is True
        assert manager.is_initialized() is True
        assert len(manager.get_all_policies()) == 0
        assert len(manager.get_all_claims()) == 0

    def test_initialize_with_existing_data(self, db_session):
        """Test initializing state manager with existing data"""
        # Add some data to database
        policy = Policy(
            id="POL001",
            holder_id="USER001",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
            status=PolicyStatus.ACTIVE.value,
        )
        db_session.add(policy)
        db_session.commit()

        # Initialize state manager
        manager = StateManager(db_session)
        success = manager.initialize()

        assert success is True
        assert len(manager.get_all_policies()) == 1
        assert manager.get_policy("POL001") is not None


class TestStateSnapshot:
    """Test state snapshot functionality"""

    def test_get_state_snapshot(self, state_manager):
        """Test getting a state snapshot"""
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

        snapshot = state_manager.get_state_snapshot()

        assert "policies" in snapshot
        assert "claims" in snapshot
        assert "fitness_data" in snapshot
        assert "audit_logs" in snapshot
        assert "timestamp" in snapshot
        assert len(snapshot["policies"]) == 1
        assert len(snapshot["claims"]) == 1
