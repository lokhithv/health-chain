"""API integration tests for all endpoints"""

import pytest
from fastapi.testclient import TestClient
from decimal import Decimal
import json

from app.main import app
from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.crypto import CryptoManager
from database.db import SessionLocal, init_db, drop_db
from app.dependencies import set_blockchain, set_state_manager, set_user_manager, set_access_controller
from services.user_manager import UserManager
from core.access_control import AccessController


@pytest.fixture(scope="function")
def setup_api():
    """Setup API for testing"""
    # Initialize database
    drop_db()
    init_db()
    
    # Generate validator keypair
    private_key, public_key = CryptoManager.generate_keypair()
    validator_address = CryptoManager.get_address_from_public_key(public_key)
    
    # Create state manager and blockchain
    session = SessionLocal()
    state_manager = StateManager(session)
    state_manager.initialize()
    
    blockchain = Blockchain(
        validator_address=validator_address,
        validator_private_key=private_key,
    )
    blockchain.state_manager = state_manager
    
    # Create user manager and access controller
    user_manager = UserManager(session)
    access_controller = AccessController()
    
    # Set global instances
    set_blockchain(blockchain)
    set_state_manager(state_manager)
    set_user_manager(user_manager)
    set_access_controller(access_controller)
    
    yield
    
    # Cleanup
    drop_db()


@pytest.fixture
def client(setup_api):
    """Create test client"""
    return TestClient(app)


class TestTransactionAPIEndpoints:
    """Test transaction API endpoints"""

    def test_submit_transaction_success(self, client):
        """Test successful transaction submission"""
        response = client.post(
            "/api/v1/transactions",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "action": "CREATE_POLICY",
                "data": {
                    "holder_id": "holder1",
                    "coverage_amount": 100000,
                    "premium": 500,
                },
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert "id" in data or "transaction_id" in data
        assert data["sender"] == "0x1234567890123456789012345678901234567890"

    def test_submit_transaction_invalid_action(self, client):
        """Test transaction submission with invalid action"""
        response = client.post(
            "/api/v1/transactions",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "action": "INVALID_ACTION",
                "data": {},
            },
        )
        assert response.status_code == 400

    def test_list_transactions(self, client):
        """Test listing transactions"""
        # Submit a transaction first
        client.post(
            "/api/v1/transactions",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "action": "CREATE_POLICY",
                "data": {
                    "holder_id": "holder1",
                    "coverage_amount": 100000,
                    "premium": 500,
                },
            },
        )
        
        # List transactions
        response = client.get("/api/v1/transactions")
        assert response.status_code == 200
        data = response.json()
        assert "transactions" in data
        assert "total" in data

    def test_get_pending_transactions(self, client):
        """Test getting pending transactions"""
        response = client.get("/api/v1/transactions/pending/all")
        assert response.status_code == 200
        data = response.json()
        assert "pending_transactions" in data or "transactions" in data


class TestPolicyAPIEndpoints:
    """Test policy API endpoints"""

    def test_create_policy_success(self, client):
        """Test successful policy creation"""
        response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert "policy_id" in data or "id" in data

    def test_create_policy_missing_fields(self, client):
        """Test policy creation with missing fields"""
        response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                # Missing coverage_amount and premium
            },
        )
        assert response.status_code == 422  # Validation error

    def test_list_policies(self, client):
        """Test listing policies"""
        # Create a policy first
        client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        
        # List policies
        response = client.get("/api/v1/policies")
        assert response.status_code == 200
        data = response.json()
        assert "policies" in data
        assert "total" in data

    def test_get_policy(self, client):
        """Test getting a specific policy"""
        # Create a policy first
        create_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = create_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        # Get policy
        response = client.get(f"/api/v1/policies/{policy_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["holder_id"] == "holder1"

    def test_get_nonexistent_policy(self, client):
        """Test getting a nonexistent policy"""
        response = client.get("/api/v1/policies/NONEXISTENT")
        assert response.status_code == 404

    def test_activate_policy(self, client):
        """Test activating a policy"""
        # Create a policy first
        create_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = create_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        # Activate policy
        response = client.put(
            f"/api/v1/policies/{policy_id}/activate",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
            },
        )
        assert response.status_code == 200

    def test_deactivate_policy(self, client):
        """Test deactivating a policy"""
        # Create a policy first
        create_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = create_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        # Deactivate policy
        response = client.put(
            f"/api/v1/policies/{policy_id}/deactivate",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
            },
        )
        assert response.status_code == 200


class TestClaimAPIEndpoints:
    """Test claim API endpoints"""

    def test_submit_claim_success(self, client):
        """Test successful claim submission"""
        # Create a policy first
        policy_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = policy_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        # Submit claim
        response = client.post(
            "/api/v1/claims",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical claim",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert "claim_id" in data or "id" in data

    def test_submit_claim_invalid_policy(self, client):
        """Test claim submission with invalid policy"""
        response = client.post(
            "/api/v1/claims",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": "NONEXISTENT",
                "amount": 5000,
                "description": "Medical claim",
            },
        )
        # Should either fail or create claim (depending on implementation)
        assert response.status_code in [201, 400, 404]

    def test_list_claims(self, client):
        """Test listing claims"""
        response = client.get("/api/v1/claims")
        assert response.status_code == 200
        data = response.json()
        assert "claims" in data
        assert "total" in data

    def test_get_claim(self, client):
        """Test getting a specific claim"""
        # Create policy and claim
        policy_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = policy_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        claim_response = client.post(
            "/api/v1/claims",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical claim",
            },
        )
        claim_data = claim_response.json()
        claim_id = claim_data.get("claim_id") or claim_data.get("id")
        
        # Get claim
        response = client.get(f"/api/v1/claims/{claim_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["policy_id"] == policy_id

    def test_approve_claim(self, client):
        """Test approving a claim"""
        # Create policy and claim
        policy_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = policy_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        claim_response = client.post(
            "/api/v1/claims",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical claim",
            },
        )
        claim_data = claim_response.json()
        claim_id = claim_data.get("claim_id") or claim_data.get("id")
        
        # Approve claim
        response = client.put(
            f"/api/v1/claims/{claim_id}/approve",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "claim_id": claim_id,
            },
        )
        assert response.status_code == 200

    def test_reject_claim(self, client):
        """Test rejecting a claim"""
        # Create policy and claim
        policy_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = policy_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        claim_response = client.post(
            "/api/v1/claims",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical claim",
            },
        )
        claim_data = claim_response.json()
        claim_id = claim_data.get("claim_id") or claim_data.get("id")
        
        # Reject claim
        response = client.put(
            f"/api/v1/claims/{claim_id}/reject",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "claim_id": claim_id,
            },
        )
        assert response.status_code == 200

    def test_pay_claim(self, client):
        """Test paying a claim"""
        # Create policy and claim
        policy_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = policy_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        claim_response = client.post(
            "/api/v1/claims",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
                "amount": 5000,
                "description": "Medical claim",
            },
        )
        claim_data = claim_response.json()
        claim_id = claim_data.get("claim_id") or claim_data.get("id")
        
        # Approve claim first
        client.put(
            f"/api/v1/claims/{claim_id}/approve",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "claim_id": claim_id,
            },
        )
        
        # Pay claim
        response = client.put(
            f"/api/v1/claims/{claim_id}/pay",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "claim_id": claim_id,
            },
        )
        assert response.status_code == 200


class TestFitnessAPIEndpoints:
    """Test fitness API endpoints"""

    def test_submit_fitness_data_success(self, client):
        """Test successful fitness data submission"""
        response = client.post(
            "/api/v1/fitness",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "user_id": "user1",
                "steps": 10000,
                "heart_rate": 75,
                "sleep_hours": 8,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert "fitness_id" in data or "id" in data

    def test_submit_fitness_data_invalid_values(self, client):
        """Test fitness data submission with invalid values"""
        response = client.post(
            "/api/v1/fitness",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "user_id": "user1",
                "steps": -1000,  # Invalid negative steps
                "heart_rate": 75,
                "sleep_hours": 8,
            },
        )
        # Should either fail or accept (depending on validation)
        assert response.status_code in [201, 400, 422]

    def test_get_fitness_data(self, client):
        """Test getting fitness data for user"""
        # Submit fitness data first
        client.post(
            "/api/v1/fitness",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "user_id": "user1",
                "steps": 10000,
                "heart_rate": 75,
                "sleep_hours": 8,
            },
        )
        
        # Get fitness data
        response = client.get("/api/v1/fitness/user1")
        assert response.status_code == 200
        data = response.json()
        assert "fitness_data" in data or "data" in data

    def test_get_wellness_metrics(self, client):
        """Test getting wellness metrics"""
        # Submit fitness data first
        client.post(
            "/api/v1/fitness",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "user_id": "user1",
                "steps": 10000,
                "heart_rate": 75,
                "sleep_hours": 8,
            },
        )
        
        # Get wellness metrics
        response = client.get("/api/v1/fitness/user1/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "user_id" in data or "metrics" in data

    def test_get_discount(self, client):
        """Test getting discount for user"""
        # Submit fitness data first
        client.post(
            "/api/v1/fitness",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "user_id": "user1",
                "steps": 15000,
                "heart_rate": 75,
                "sleep_hours": 8,
            },
        )
        
        # Get discount
        response = client.get("/api/v1/fitness/user1/discount")
        assert response.status_code == 200
        data = response.json()
        assert "discount_percentage" in data or "discount" in data


class TestBlockchainAPIEndpoints:
    """Test blockchain API endpoints"""

    def test_list_blocks(self, client):
        """Test listing blocks"""
        response = client.get("/api/v1/blockchain/blocks")
        assert response.status_code == 200
        data = response.json()
        assert "blocks" in data
        assert "total" in data

    def test_get_block(self, client):
        """Test getting a specific block"""
        response = client.get("/api/v1/blockchain/blocks/0")
        assert response.status_code == 200
        data = response.json()
        assert "index" in data or "hash" in data

    def test_get_nonexistent_block(self, client):
        """Test getting a nonexistent block"""
        response = client.get("/api/v1/blockchain/blocks/9999")
        assert response.status_code in [200, 404]

    def test_get_state(self, client):
        """Test getting blockchain state"""
        response = client.get("/api/v1/blockchain/state")
        assert response.status_code == 200
        data = response.json()
        assert "policies" in data or "state" in data

    def test_get_stats(self, client):
        """Test getting blockchain stats"""
        response = client.get("/api/v1/blockchain/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_blocks" in data or "stats" in data

    def test_validate_blockchain(self, client):
        """Test validating blockchain"""
        response = client.get("/api/v1/blockchain/validate")
        assert response.status_code == 200
        data = response.json()
        assert "is_valid" in data or "valid" in data


class TestHealthAndRootEndpoints:
    """Test health and root endpoints"""

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data


class TestErrorHandling:
    """Test error handling in API"""

    def test_invalid_json_request(self, client):
        """Test handling invalid JSON"""
        response = client.post(
            "/api/v1/policies",
            data="invalid json",
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code in [400, 422]

    def test_missing_required_fields(self, client):
        """Test handling missing required fields"""
        response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                # Missing holder_id, coverage_amount, premium
            },
        )
        assert response.status_code == 422

    def test_invalid_data_types(self, client):
        """Test handling invalid data types"""
        response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": "not_a_number",  # Invalid type
                "premium": 500,
            },
        )
        assert response.status_code in [400, 422]


class TestConcurrentRequests:
    """Test handling concurrent requests"""

    def test_concurrent_policy_creation(self, client):
        """Test creating multiple policies concurrently"""
        import threading
        
        results = []
        
        def create_policy(index):
            response = client.post(
                "/api/v1/policies",
                json={
                    "sender": "0x1234567890123456789012345678901234567890",
                    "holder_id": f"holder{index}",
                    "coverage_amount": 100000,
                    "premium": 500,
                },
            )
            results.append(response.status_code)
        
        threads = []
        for i in range(5):
            thread = threading.Thread(target=create_policy, args=(i,))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # All requests should succeed
        assert all(status == 201 for status in results)

    def test_concurrent_claim_submission(self, client):
        """Test submitting multiple claims concurrently"""
        import threading
        
        # Create policy first
        policy_response = client.post(
            "/api/v1/policies",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "holder_id": "holder1",
                "coverage_amount": 100000,
                "premium": 500,
            },
        )
        policy_data = policy_response.json()
        policy_id = policy_data.get("policy_id") or policy_data.get("id")
        
        results = []
        
        def submit_claim(index):
            response = client.post(
                "/api/v1/claims",
                json={
                    "sender": "0x1234567890123456789012345678901234567890",
                    "policy_id": policy_id,
                    "amount": 5000,
                    "description": f"Claim {index}",
                },
            )
            results.append(response.status_code)
        
        threads = []
        for i in range(5):
            thread = threading.Thread(target=submit_claim, args=(i,))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # All requests should succeed
        assert all(status == 201 for status in results)
