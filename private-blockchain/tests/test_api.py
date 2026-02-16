"""API endpoint tests"""

import pytest
from fastapi.testclient import TestClient
from decimal import Decimal

from app.main import app
from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.crypto import CryptoManager
from database.db import SessionLocal, init_db, drop_db
from app.dependencies import set_blockchain, set_state_manager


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
    state_manager = StateManager(SessionLocal)
    blockchain = Blockchain(
        validator_address=validator_address,
        validator_private_key=private_key,
    )
    
    # Set global instances
    set_blockchain(blockchain)
    set_state_manager(state_manager)
    
    yield
    
    # Cleanup
    drop_db()


@pytest.fixture
def client(setup_api):
    """Create test client"""
    return TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data
        assert "version" in data


class TestRootEndpoint:
    """Test root endpoint"""
    
    def test_root(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data


class TestTransactionEndpoints:
    """Test transaction endpoints"""
    
    def test_submit_transaction(self, client):
        """Test submit transaction endpoint"""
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
        assert "id" in data
        assert "transaction_id" in data
        assert data["sender"] == "0x1234567890123456789012345678901234567890"
    
    def test_list_transactions(self, client):
        """Test list transactions endpoint"""
        response = client.get("/api/v1/transactions")
        assert response.status_code == 200
        data = response.json()
        assert "transactions" in data
        assert "total" in data
    
    def test_get_pending_transactions(self, client):
        """Test get pending transactions endpoint"""
        response = client.get("/api/v1/transactions/pending/all")
        assert response.status_code == 200
        data = response.json()
        assert "pending_transactions" in data
        assert "total" in data


class TestPolicyEndpoints:
    """Test policy endpoints"""
    
    def test_create_policy(self, client):
        """Test create policy endpoint"""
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
        assert "policy_id" in data
        assert "transaction_id" in data
    
    def test_list_policies(self, client):
        """Test list policies endpoint"""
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
        """Test get policy endpoint"""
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
        policy_id = create_response.json()["policy_id"]
        
        # Get policy
        response = client.get(f"/api/v1/policies/{policy_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == policy_id
        assert data["holder_id"] == "holder1"


class TestClaimEndpoints:
    """Test claim endpoints"""
    
    def test_submit_claim(self, client):
        """Test submit claim endpoint"""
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
        policy_id = policy_response.json()["policy_id"]
        
        # Activate policy
        client.put(
            f"/api/v1/policies/{policy_id}/activate",
            json={
                "sender": "0x1234567890123456789012345678901234567890",
                "policy_id": policy_id,
            },
        )
        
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
        assert "claim_id" in data
        assert "transaction_id" in data
    
    def test_list_claims(self, client):
        """Test list claims endpoint"""
        response = client.get("/api/v1/claims")
        assert response.status_code == 200
        data = response.json()
        assert "claims" in data
        assert "total" in data


class TestFitnessEndpoints:
    """Test fitness endpoints"""
    
    def test_submit_fitness_data(self, client):
        """Test submit fitness data endpoint"""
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
        assert "fitness_id" in data
        assert "transaction_id" in data
    
    def test_get_fitness_data(self, client):
        """Test get fitness data endpoint"""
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
        assert "fitness_data" in data
        assert "total" in data
    
    def test_get_wellness_metrics(self, client):
        """Test get wellness metrics endpoint"""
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
        assert "user_id" in data
        assert "average_steps" in data
        assert "average_heart_rate" in data
        assert "average_sleep" in data
        assert "wellness_score" in data
    
    def test_get_discount(self, client):
        """Test get discount endpoint"""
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
        assert "user_id" in data
        assert "discount_percentage" in data
        assert data["discount_percentage"] > 0


class TestBlockchainEndpoints:
    """Test blockchain endpoints"""
    
    def test_list_blocks(self, client):
        """Test list blocks endpoint"""
        response = client.get("/api/v1/blockchain/blocks")
        assert response.status_code == 200
        data = response.json()
        assert "blocks" in data
        assert "total" in data
    
    def test_get_block(self, client):
        """Test get block endpoint"""
        response = client.get("/api/v1/blockchain/blocks/0")
        assert response.status_code == 200
        data = response.json()
        assert "index" in data
        assert "hash" in data
    
    def test_get_state(self, client):
        """Test get state endpoint"""
        response = client.get("/api/v1/blockchain/state")
        assert response.status_code == 200
        data = response.json()
        assert "policies" in data
        assert "claims" in data
        assert "fitness_data" in data
    
    def test_get_stats(self, client):
        """Test get stats endpoint"""
        response = client.get("/api/v1/blockchain/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_blocks" in data
        assert "total_transactions" in data
        assert "pending_transactions" in data
    
    def test_validate_blockchain(self, client):
        """Test validate blockchain endpoint"""
        response = client.get("/api/v1/blockchain/validate")
        assert response.status_code == 200
        data = response.json()
        assert "is_valid" in data
        assert data["is_valid"] is True
