"""Property-based tests for document upload and verification feature"""

import pytest
from hypothesis import given, strategies as st, settings
from datetime import datetime
from decimal import Decimal
import uuid
import json

from database.db import SessionLocal
from database.models import Document as DocumentModel, Claim as ClaimModel, Policy as PolicyModel
from core.state_manager import StateManager


# Strategies for generating test data

@st.composite
def document_ids(draw):
    """Generate valid document IDs"""
    return f"DOC-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def claim_ids(draw):
    """Generate valid claim IDs"""
    return f"CLM-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def policy_ids(draw):
    """Generate valid policy IDs"""
    return f"POL-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def user_addresses(draw):
    """Generate valid Ethereum-like addresses"""
    return f"0x{draw(st.text(alphabet='0123456789abcdef', min_size=40, max_size=40))}"


@st.composite
def filenames(draw):
    """Generate valid filenames"""
    name = draw(st.text(alphabet='abcdefghijklmnopqrstuvwxyz0123456789_', min_size=5, max_size=20))
    ext = draw(st.sampled_from(['pdf', 'jpg', 'png']))
    return f"{name}.{ext}"


@st.composite
def mime_types(draw):
    """Generate valid MIME types"""
    return draw(st.sampled_from(['application/pdf', 'image/jpeg', 'image/png']))


@st.composite
def file_hashes(draw):
    """Generate valid SHA-256 hashes"""
    return draw(st.text(alphabet='0123456789abcdef', min_size=64, max_size=64))


@st.composite
def document_data(draw):
    """Generate complete document data"""
    return {
        'document_id': draw(document_ids()),
        'claim_id': draw(claim_ids()),
        'original_filename': draw(filenames()),
        'file_size': draw(st.integers(min_value=1, max_value=5242880)),  # 1 byte to 5MB
        'mime_type': draw(mime_types()),
        'storage_path': draw(st.just('/uploads/')) + draw(document_ids()) + '.bin',
        'file_hash': draw(file_hashes()),
        'uploaded_by': draw(user_addresses()),
    }


class TestDocumentMetadataPersistence:
    """Property 7: Document Metadata Persistence
    
    For any uploaded document, all metadata (filename, size, MIME type, upload timestamp, claim ID)
    must be persisted in State_Manager and retrievable without loss of information.
    
    Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5
    """

    @given(document_data())
    @settings(max_examples=100)
    def test_document_metadata_persistence(self, doc_data):
        """
        Property: Document metadata persists without loss of information
        
        For any document data, when created and retrieved, all fields should match exactly.
        
        Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5
        """
        db = SessionLocal()
        state_manager = StateManager(db)
        
        try:
            # Create a claim first (required for document)
            claim_id = doc_data['claim_id']
            policy_id = f"POL-{uuid.uuid4().hex[:8]}"
            
            # Create policy
            policy_model = PolicyModel(
                id=policy_id,
                holder_id=doc_data['uploaded_by'],
                coverage_amount=Decimal('100000'),
                premium=Decimal('5000'),
            )
            db.add(policy_model)
            db.commit()
            
            # Create claim
            claim_model = ClaimModel(
                id=claim_id,
                policy_id=policy_id,
                amount=Decimal('50000'),
                description='Test claim',
            )
            db.add(claim_model)
            db.commit()
            
            # Create document
            success, message = state_manager.create_document(
                document_id=doc_data['document_id'],
                claim_id=doc_data['claim_id'],
                original_filename=doc_data['original_filename'],
                file_size=doc_data['file_size'],
                mime_type=doc_data['mime_type'],
                storage_path=doc_data['storage_path'],
                file_hash=doc_data['file_hash'],
                uploaded_by=doc_data['uploaded_by'],
            )
            
            assert success, f"Failed to create document: {message}"
            
            # Retrieve document
            retrieved = state_manager.get_document(doc_data['document_id'])
            
            assert retrieved is not None, "Document not found after creation"
            assert retrieved['id'] == doc_data['document_id']
            assert retrieved['claim_id'] == doc_data['claim_id']
            assert retrieved['original_filename'] == doc_data['original_filename']
            assert retrieved['file_size'] == doc_data['file_size']
            assert retrieved['mime_type'] == doc_data['mime_type']
            assert retrieved['storage_path'] == doc_data['storage_path']
            assert retrieved['file_hash'] == doc_data['file_hash']
            assert retrieved['uploaded_by'] == doc_data['uploaded_by']
            assert retrieved['verification_status'] == 'PENDING'
        finally:
            db.close()

    @given(st.lists(document_data(), min_size=1, max_size=10))
    @settings(max_examples=50)
    def test_multiple_documents_per_claim(self, documents_list):
        """
        Property: Multiple documents can be associated with a single claim
        
        For any claim, multiple documents should be retrievable and all metadata preserved.
        
        Validates: Requirements 3.1, 3.4, 3.5
        """
        db = SessionLocal()
        state_manager = StateManager(db)
        
        try:
            # Use same claim for all documents
            claim_id = documents_list[0]['claim_id']
            policy_id = f"POL-{uuid.uuid4().hex[:8]}"
            
            # Create policy
            policy_model = PolicyModel(
                id=policy_id,
                holder_id=documents_list[0]['uploaded_by'],
                coverage_amount=Decimal('100000'),
                premium=Decimal('5000'),
            )
            db.add(policy_model)
            db.commit()
            
            # Create claim
            claim_model = ClaimModel(
                id=claim_id,
                policy_id=policy_id,
                amount=Decimal('50000'),
                description='Test claim',
            )
            db.add(claim_model)
            db.commit()
            
            # Create all documents
            for doc_data in documents_list:
                doc_data['claim_id'] = claim_id  # Ensure same claim
                success, _ = state_manager.create_document(
                    document_id=doc_data['document_id'],
                    claim_id=doc_data['claim_id'],
                    original_filename=doc_data['original_filename'],
                    file_size=doc_data['file_size'],
                    mime_type=doc_data['mime_type'],
                    storage_path=doc_data['storage_path'],
                    file_hash=doc_data['file_hash'],
                    uploaded_by=doc_data['uploaded_by'],
                )
                assert success
            
            # Retrieve all documents for claim
            retrieved_docs = state_manager.get_documents_by_claim(claim_id)
            
            assert len(retrieved_docs) == len(documents_list)
            
            # Verify all documents are present
            retrieved_ids = {doc['id'] for doc in retrieved_docs}
            expected_ids = {doc['document_id'] for doc in documents_list}
            assert retrieved_ids == expected_ids
        finally:
            db.close()

    @given(document_data())
    @settings(max_examples=100)
    def test_document_verification_status_update(self, doc_data):
        """
        Property: Document verification status can be updated and persists
        
        For any document, verification status updates should be persisted and retrievable.
        
        Validates: Requirements 3.1, 3.4, 3.5
        """
        db = SessionLocal()
        state_manager = StateManager(db)
        
        try:
            # Setup
            claim_id = doc_data['claim_id']
            policy_id = f"POL-{uuid.uuid4().hex[:8]}"
            
            policy_model = PolicyModel(
                id=policy_id,
                holder_id=doc_data['uploaded_by'],
                coverage_amount=Decimal('100000'),
                premium=Decimal('5000'),
            )
            db.add(policy_model)
            db.commit()
            
            claim_model = ClaimModel(
                id=claim_id,
                policy_id=policy_id,
                amount=Decimal('50000'),
                description='Test claim',
            )
            db.add(claim_model)
            db.commit()
            
            # Create document
            state_manager.create_document(
                document_id=doc_data['document_id'],
                claim_id=doc_data['claim_id'],
                original_filename=doc_data['original_filename'],
                file_size=doc_data['file_size'],
                mime_type=doc_data['mime_type'],
                storage_path=doc_data['storage_path'],
                file_hash=doc_data['file_hash'],
                uploaded_by=doc_data['uploaded_by'],
            )
            
            # Update verification status
            verification_result = {
                'status': 'VERIFIED',
                'authenticity_score': 0.95,
                'ocr_text': 'Sample OCR text',
            }
            
            success, _ = state_manager.update_document_verification_status(
                document_id=doc_data['document_id'],
                verification_status='VERIFIED',
                verification_result=verification_result,
            )
            
            assert success
            
            # Retrieve and verify
            retrieved = state_manager.get_document(doc_data['document_id'])
            assert retrieved['verification_status'] == 'VERIFIED'
            assert retrieved['verification_result'] == verification_result
            assert retrieved['verified_at'] is not None
        finally:
            db.close()

    @given(document_data())
    @settings(max_examples=100)
    def test_document_file_hash_integrity(self, doc_data):
        """
        Property: Document file hash is preserved exactly as provided
        
        For any document, the file hash should be stored and retrieved without modification.
        
        Validates: Requirements 3.1, 3.4, 3.5
        """
        db = SessionLocal()
        state_manager = StateManager(db)
        
        try:
            # Setup
            claim_id = doc_data['claim_id']
            policy_id = f"POL-{uuid.uuid4().hex[:8]}"
            
            policy_model = PolicyModel(
                id=policy_id,
                holder_id=doc_data['uploaded_by'],
                coverage_amount=Decimal('100000'),
                premium=Decimal('5000'),
            )
            db.add(policy_model)
            db.commit()
            
            claim_model = ClaimModel(
                id=claim_id,
                policy_id=policy_id,
                amount=Decimal('50000'),
                description='Test claim',
            )
            db.add(claim_model)
            db.commit()
            
            # Create document
            state_manager.create_document(
                document_id=doc_data['document_id'],
                claim_id=doc_data['claim_id'],
                original_filename=doc_data['original_filename'],
                file_size=doc_data['file_size'],
                mime_type=doc_data['mime_type'],
                storage_path=doc_data['storage_path'],
                file_hash=doc_data['file_hash'],
                uploaded_by=doc_data['uploaded_by'],
            )
            
            # Retrieve and verify hash
            retrieved = state_manager.get_document(doc_data['document_id'])
            assert retrieved['file_hash'] == doc_data['file_hash']
        finally:
            db.close()
