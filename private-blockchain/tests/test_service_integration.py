"""Integration tests for service clients"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from requests.exceptions import Timeout, ConnectionError

from services.fitness_api_client import FitnessAPIClient
from services.document_verification_client import DocumentVerificationClient


class TestFitnessAPIClient:
    """Tests for FitnessAPIClient"""

    @pytest.fixture
    def client(self):
        """Create fitness API client instance"""
        return FitnessAPIClient(base_url="http://localhost:8001", timeout=10)

    def test_init(self):
        """Test client initialization"""
        client = FitnessAPIClient(
            base_url="http://localhost:8001",
            timeout=10,
            max_retries=3,
        )
        assert client.base_url == "http://localhost:8001"
        assert client.timeout == 10
        assert client.max_retries == 3
        assert client.session is not None

    def test_init_strips_trailing_slash(self):
        """Test that base URL trailing slash is stripped"""
        client = FitnessAPIClient(base_url="http://localhost:8001/")
        assert client.base_url == "http://localhost:8001"

    @patch("services.fitness_api_client.requests.Session.get")
    def test_get_user_fitness_data_success(self, mock_get, client):
        """Test successful fitness data retrieval"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "user_id": "user123",
            "steps": 12000,
            "heart_rate": 75,
            "sleep_hours": 7.5,
        }
        mock_get.return_value = mock_response

        result = client.get_user_fitness_data("user123")

        assert result["user_id"] == "user123"
        assert result["steps"] == 12000
        assert result["heart_rate"] == 75
        assert result["sleep_hours"] == 7.5
        mock_get.assert_called_once()

    @patch("services.fitness_api_client.requests.Session.get")
    def test_get_user_fitness_data_not_found(self, mock_get, client):
        """Test fitness data retrieval when user not found"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError):
            client.get_user_fitness_data("nonexistent")

    @patch("services.fitness_api_client.requests.Session.get")
    def test_get_user_fitness_data_timeout(self, mock_get, client):
        """Test fitness data retrieval timeout"""
        mock_get.side_effect = Timeout("Request timeout")

        with pytest.raises(Timeout):
            client.get_user_fitness_data("user123")

    @patch("services.fitness_api_client.requests.Session.get")
    def test_get_user_fitness_data_connection_error(self, mock_get, client):
        """Test fitness data retrieval connection error"""
        mock_get.side_effect = ConnectionError("Connection failed")

        with pytest.raises(ConnectionError):
            client.get_user_fitness_data("user123")

    @patch("services.fitness_api_client.requests.Session.get")
    def test_get_wellness_score_success(self, mock_get, client):
        """Test successful wellness score retrieval"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "user_id": "user123",
            "wellness_score": 85.5,
            "metrics": {
                "steps": 12000,
                "heart_rate": 75,
                "sleep_hours": 7.5,
            },
        }
        mock_get.return_value = mock_response

        result = client.get_wellness_score("user123")

        assert result["user_id"] == "user123"
        assert result["wellness_score"] == 85.5
        mock_get.assert_called_once()

    @patch("services.fitness_api_client.requests.Session.get")
    def test_get_wellness_score_timeout(self, mock_get, client):
        """Test wellness score retrieval timeout"""
        mock_get.side_effect = Timeout("Request timeout")

        with pytest.raises(Timeout):
            client.get_wellness_score("user123")

    @patch("services.fitness_api_client.FitnessAPIClient.get_user_fitness_data")
    def test_calculate_discount_high_activity(self, mock_get_data, client):
        """Test discount calculation with high activity"""
        mock_get_data.return_value = {
            "steps": 15000,
            "heart_rate": 75,
            "sleep_hours": 7.5,
        }

        discount = client.calculate_discount("user123")

        assert discount == 20.0  # 10 + 5 + 5

    @patch("services.fitness_api_client.FitnessAPIClient.get_user_fitness_data")
    def test_calculate_discount_moderate_activity(self, mock_get_data, client):
        """Test discount calculation with moderate activity"""
        mock_get_data.return_value = {
            "steps": 10000,
            "heart_rate": 75,
            "sleep_hours": 7.5,
        }

        discount = client.calculate_discount("user123")

        assert discount == 15.0  # 5 + 5 + 5

    @patch("services.fitness_api_client.FitnessAPIClient.get_user_fitness_data")
    def test_calculate_discount_low_activity(self, mock_get_data, client):
        """Test discount calculation with low activity"""
        mock_get_data.return_value = {
            "steps": 5000,
            "heart_rate": 120,
            "sleep_hours": 5.0,
        }

        discount = client.calculate_discount("user123")

        assert discount == 0.0

    @patch("services.fitness_api_client.FitnessAPIClient.get_user_fitness_data")
    def test_sync_fitness_data_to_blockchain_success(self, mock_get_data, client):
        """Test successful fitness data sync to blockchain"""
        mock_get_data.return_value = {
            "steps": 12000,
            "heart_rate": 75,
            "sleep_hours": 7.5,
        }

        mock_state_manager = Mock()
        mock_state_manager.create_fitness_data.return_value = "fitness_id_123"

        success, message = client.sync_fitness_data_to_blockchain("user123", mock_state_manager)

        assert success is True
        assert "fitness_id_123" in message
        mock_state_manager.create_fitness_data.assert_called_once()

    @patch("services.fitness_api_client.FitnessAPIClient.get_user_fitness_data")
    def test_sync_fitness_data_to_blockchain_missing_field(self, mock_get_data, client):
        """Test fitness data sync with missing required field"""
        mock_get_data.return_value = {
            "steps": 12000,
            "heart_rate": 75,
            # Missing sleep_hours
        }

        mock_state_manager = Mock()

        success, message = client.sync_fitness_data_to_blockchain("user123", mock_state_manager)

        assert success is False
        assert "Missing required field" in message

    @patch("services.fitness_api_client.FitnessAPIClient.get_user_fitness_data")
    def test_sync_fitness_data_to_blockchain_api_error(self, mock_get_data, client):
        """Test fitness data sync with API error"""
        mock_get_data.side_effect = requests.RequestException("API error")

        mock_state_manager = Mock()

        success, message = client.sync_fitness_data_to_blockchain("user123", mock_state_manager)

        assert success is False
        assert "Failed to fetch fitness data" in message

    @patch("services.fitness_api_client.requests.Session.get")
    def test_health_check_success(self, mock_get, client):
        """Test successful health check"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        result = client.health_check()

        assert result is True

    @patch("services.fitness_api_client.requests.Session.get")
    def test_health_check_failure(self, mock_get, client):
        """Test failed health check"""
        mock_get.side_effect = Exception("Connection failed")

        result = client.health_check()

        assert result is False


class TestDocumentVerificationClient:
    """Tests for DocumentVerificationClient"""

    @pytest.fixture
    def client(self):
        """Create document verification client instance"""
        return DocumentVerificationClient(
            base_url="http://localhost:8002", timeout=10
        )

    def test_init(self):
        """Test client initialization"""
        client = DocumentVerificationClient(
            base_url="http://localhost:8002",
            timeout=10,
            max_retries=3,
        )
        assert client.base_url == "http://localhost:8002"
        assert client.timeout == 10
        assert client.max_retries == 3
        assert client.session is not None

    def test_init_strips_trailing_slash(self):
        """Test that base URL trailing slash is stripped"""
        client = DocumentVerificationClient(base_url="http://localhost:8002/")
        assert client.base_url == "http://localhost:8002"

    @patch("services.document_verification_client.requests.Session.post")
    def test_verify_document_success(self, mock_post, client):
        """Test successful document verification"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "document_id": "doc123",
            "verified": True,
            "status": "VERIFIED",
        }
        mock_post.return_value = mock_response

        result = client.verify_document("doc123", "policy")

        assert result["document_id"] == "doc123"
        assert result["verified"] is True
        mock_post.assert_called_once()

    @patch("services.document_verification_client.requests.Session.post")
    def test_verify_document_invalid(self, mock_post, client):
        """Test document verification with invalid document"""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.raise_for_status.side_effect = requests.HTTPError("400 Bad Request")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError):
            client.verify_document("invalid_doc", "policy")

    @patch("services.document_verification_client.requests.Session.post")
    def test_verify_document_timeout(self, mock_post, client):
        """Test document verification timeout"""
        mock_post.side_effect = Timeout("Request timeout")

        with pytest.raises(Timeout):
            client.verify_document("doc123", "policy")

    @patch("services.document_verification_client.requests.Session.post")
    def test_verify_document_connection_error(self, mock_post, client):
        """Test document verification connection error"""
        mock_post.side_effect = ConnectionError("Connection failed")

        with pytest.raises(ConnectionError):
            client.verify_document("doc123", "policy")

    @patch("services.document_verification_client.requests.Session.get")
    def test_get_verification_status_success(self, mock_get, client):
        """Test successful verification status retrieval"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "document_id": "doc123",
            "status": "VERIFIED",
            "verified_at": "2024-01-01T00:00:00Z",
        }
        mock_get.return_value = mock_response

        result = client.get_verification_status("doc123")

        assert result["document_id"] == "doc123"
        assert result["status"] == "VERIFIED"
        mock_get.assert_called_once()

    @patch("services.document_verification_client.requests.Session.get")
    def test_get_verification_status_timeout(self, mock_get, client):
        """Test verification status retrieval timeout"""
        mock_get.side_effect = Timeout("Request timeout")

        with pytest.raises(Timeout):
            client.get_verification_status("doc123")

    @patch("services.document_verification_client.requests.Session.get")
    def test_get_verification_result_success(self, mock_get, client):
        """Test successful verification result retrieval"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "document_id": "doc123",
            "verified": True,
            "result": "PASSED",
        }
        mock_get.return_value = mock_response

        result = client.get_verification_result("doc123")

        assert result["document_id"] == "doc123"
        assert result["verified"] is True
        mock_get.assert_called_once()

    @patch("services.document_verification_client.requests.Session.get")
    def test_get_verification_result_timeout(self, mock_get, client):
        """Test verification result retrieval timeout"""
        mock_get.side_effect = Timeout("Request timeout")

        with pytest.raises(Timeout):
            client.get_verification_result("doc123")

    @patch("services.document_verification_client.DocumentVerificationClient.verify_document")
    def test_validate_policy_documents_success(self, mock_verify, client):
        """Test successful policy document validation"""
        mock_verify.return_value = {
            "document_id": "doc123",
            "verified": True,
        }

        mock_state_manager = Mock()
        mock_state_manager.get_policy.return_value = {"id": "policy123"}
        mock_state_manager.get_policy_documents.return_value = [
            {"id": "doc123", "type": "policy"},
            {"id": "doc124", "type": "claim"},
        ]

        success, message = client.validate_policy_documents("policy123", mock_state_manager)

        assert success is True
        assert "verified" in message.lower()
        mock_state_manager.update_policy_validation_status.assert_called_once_with(
            "policy123", "VERIFIED"
        )

    def test_validate_policy_documents_policy_not_found(self, client):
        """Test policy document validation when policy not found"""
        mock_state_manager = Mock()
        mock_state_manager.get_policy.return_value = None

        success, message = client.validate_policy_documents("nonexistent", mock_state_manager)

        assert success is False
        assert "not found" in message.lower()

    def test_validate_policy_documents_no_documents(self, client):
        """Test policy document validation when no documents found"""
        mock_state_manager = Mock()
        mock_state_manager.get_policy.return_value = {"id": "policy123"}
        mock_state_manager.get_policy_documents.return_value = []

        success, message = client.validate_policy_documents("policy123", mock_state_manager)

        assert success is False
        assert "no documents" in message.lower()

    @patch("services.document_verification_client.DocumentVerificationClient.verify_document")
    def test_validate_policy_documents_verification_failed(self, mock_verify, client):
        """Test policy document validation when verification fails"""
        mock_verify.return_value = {
            "document_id": "doc123",
            "verified": False,
        }

        mock_state_manager = Mock()
        mock_state_manager.get_policy.return_value = {"id": "policy123"}
        mock_state_manager.get_policy_documents.return_value = [
            {"id": "doc123", "type": "policy"},
        ]

        success, message = client.validate_policy_documents("policy123", mock_state_manager)

        assert success is False
        assert "failed" in message.lower()
        mock_state_manager.update_policy_validation_status.assert_called_once_with(
            "policy123", "FAILED"
        )

    @patch("services.document_verification_client.requests.Session.get")
    def test_health_check_success(self, mock_get, client):
        """Test successful health check"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        result = client.health_check()

        assert result is True

    @patch("services.document_verification_client.requests.Session.get")
    def test_health_check_failure(self, mock_get, client):
        """Test failed health check"""
        mock_get.side_effect = Exception("Connection failed")

        result = client.health_check()

        assert result is False
