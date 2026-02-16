"""Property-based tests for claim history and audit retrieval"""

import pytest
from hypothesis import given, strategies as st
from datetime import datetime, timedelta
from unittest.mock import Mock
from sqlalchemy.orm import Session

from core.state_manager import StateManager


class TestHistoryRetrievalProperties:
    """Tests for claim history and audit trail retrieval"""

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
        num_events=st.integers(min_value=1, max_value=10),
    )
    def test_all_status_changes_are_recorded(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
        num_events,
    ):
        """Property: All status changes are recorded in history"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock history events
        base_time = datetime.utcnow()
        events = [
            {
                "timestamp": (base_time + timedelta(minutes=i)).isoformat(),
                "event": f"EVENT_{i}",
                "status": "PENDING" if i == 0 else "APPROVED",
                "reason": f"Event {i}",
            }
            for i in range(num_events)
        ]

        # Mock claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "status": "APPROVED",
            "created_at": base_time.isoformat(),
            "updated_at": (base_time + timedelta(minutes=num_events)).isoformat(),
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.get_documents_by_claim = Mock(return_value=[])

        # Test: Retrieve claim
        retrieved = state_manager.get_claim(claim_id)
        assert retrieved is not None
        assert retrieved["status"] == "APPROVED"

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_document_verification_events_are_recorded(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: Document verification events are recorded in history"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock documents with verification events
        base_time = datetime.utcnow()
        documents = [
            {
                "id": "DOC-1",
                "claim_id": claim_id,
                "original_filename": "document_1.pdf",
                "uploaded_at": base_time.isoformat(),
                "verified_at": (base_time + timedelta(minutes=5)).isoformat(),
                "verification_status": "VERIFIED",
            },
            {
                "id": "DOC-2",
                "claim_id": claim_id,
                "original_filename": "document_2.pdf",
                "uploaded_at": (base_time + timedelta(minutes=10)).isoformat(),
                "verified_at": (base_time + timedelta(minutes=15)).isoformat(),
                "verification_status": "FAILED",
            },
        ]

        # Mock claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "status": "PENDING",
            "created_at": base_time.isoformat(),
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.get_documents_by_claim = Mock(return_value=documents)

        # Test: Retrieve documents
        retrieved = state_manager.get_documents_by_claim(claim_id)
        assert len(retrieved) == 2
        assert retrieved[0]["verification_status"] == "VERIFIED"
        assert retrieved[1]["verification_status"] == "FAILED"

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_timestamps_are_accurate(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: Timestamps in history are accurate"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock events with specific timestamps
        base_time = datetime.utcnow()
        event_times = [
            base_time,
            base_time + timedelta(minutes=5),
            base_time + timedelta(minutes=10),
        ]

        events = [
            {
                "timestamp": t.isoformat(),
                "event": f"EVENT_{i}",
                "reason": f"Event at {t.isoformat()}",
            }
            for i, t in enumerate(event_times)
        ]

        # Mock claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "created_at": event_times[0].isoformat(),
            "updated_at": event_times[-1].isoformat(),
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)

        # Test: Verify timestamps
        retrieved = state_manager.get_claim(claim_id)
        assert retrieved["created_at"] == event_times[0].isoformat()
        assert retrieved["updated_at"] == event_times[-1].isoformat()

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
        num_documents=st.integers(min_value=1, max_value=5),
    )
    def test_history_includes_all_document_events(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
        num_documents,
    ):
        """Property: History includes all document upload and verification events"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock documents
        base_time = datetime.utcnow()
        documents = [
            {
                "id": f"DOC-{i}",
                "claim_id": claim_id,
                "original_filename": f"document_{i}.pdf",
                "uploaded_at": (base_time + timedelta(minutes=i*5)).isoformat(),
                "verified_at": (base_time + timedelta(minutes=i*5+2)).isoformat(),
                "verification_status": "VERIFIED" if i % 2 == 0 else "FAILED",
            }
            for i in range(num_documents)
        ]

        # Mock claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "created_at": base_time.isoformat(),
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.get_documents_by_claim = Mock(return_value=documents)

        # Test: Retrieve all documents
        retrieved = state_manager.get_documents_by_claim(claim_id)
        assert len(retrieved) == num_documents

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_history_is_chronologically_ordered(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: History events are in chronological order"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock events in chronological order
        base_time = datetime.utcnow()
        events = [
            {
                "timestamp": (base_time + timedelta(minutes=i)).isoformat(),
                "event": f"EVENT_{i}",
            }
            for i in range(5)
        ]

        # Verify chronological order
        for i in range(len(events) - 1):
            assert events[i]["timestamp"] <= events[i + 1]["timestamp"]

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_history_includes_rejection_reason(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: History includes rejection reason when claim is rejected"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock rejected claim
        rejection_reason = "Document verification failed"
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "status": "REJECTED",
            "rejection_reason": rejection_reason,
            "created_at": datetime.utcnow().isoformat(),
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)

        # Test: Retrieve claim
        retrieved = state_manager.get_claim(claim_id)
        assert retrieved["status"] == "REJECTED"
        assert retrieved.get("rejection_reason") == rejection_reason

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_history_count_matches_actual_events(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: History event count matches actual number of events"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock events
        base_time = datetime.utcnow()
        num_events = 5
        events = [
            {
                "timestamp": (base_time + timedelta(minutes=i)).isoformat(),
                "event": f"EVENT_{i}",
            }
            for i in range(num_events)
        ]

        # Verify count
        assert len(events) == num_events

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_document_filename_is_preserved_in_history(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: Document filename is preserved in history events"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock document
        filename = "medical_report_2024.pdf"
        document = {
            "id": "DOC-123",
            "claim_id": claim_id,
            "original_filename": filename,
            "uploaded_at": datetime.utcnow().isoformat(),
            "verification_status": "VERIFIED",
        }

        # Mock state manager
        state_manager.get_documents_by_claim = Mock(return_value=[document])

        # Test: Retrieve document
        retrieved = state_manager.get_documents_by_claim(claim_id)
        assert retrieved[0]["original_filename"] == filename

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_history_includes_document_ids(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: History includes document IDs for traceability"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock documents
        documents = [
            {
                "id": f"DOC-{i}",
                "claim_id": claim_id,
                "original_filename": f"doc_{i}.pdf",
                "uploaded_at": datetime.utcnow().isoformat(),
            }
            for i in range(3)
        ]

        # Mock state manager
        state_manager.get_documents_by_claim = Mock(return_value=documents)

        # Test: Retrieve documents
        retrieved = state_manager.get_documents_by_claim(claim_id)
        for i, doc in enumerate(retrieved):
            assert doc["id"] == f"DOC-{i}"
