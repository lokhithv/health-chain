# Implementation Plan: Document Upload and Verification

## Overview

This implementation plan breaks down the document-upload-and-verification feature into discrete, incremental coding tasks. Each task builds on previous tasks and includes integrated testing. The plan follows a bottom-up approach: start with data models and core services, then build API endpoints, then integrate with frontend components.

## Tasks

- [x] 1. Create database models and state manager extensions
  - [x] 1.1 Add Document model to database/models.py
    - Create Document table with all required fields (id, claim_id, filename, file_size, mime_type, storage_path, file_hash, verification_status, verification_result, uploaded_by, uploaded_at, verified_at)
    - Add indexes on claim_id, verification_status, uploaded_by
    - Add relationship to Claim model
    - _Requirements: 3.1, 3.2, 3.3_
  
  - [x] 1.2 Write property test for Document model creation
    - **Property 7: Document Metadata Persistence**
    - **Validates: Requirements 3.1, 3.2, 3.3**
  
  - [x] 1.3 Extend State_Manager with document methods
    - Implement create_document() method
    - Implement get_document() method
    - Implement get_documents_by_claim() method
    - Implement update_document_verification_status() method
    - Implement store_verification_result() method
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [x] 1.4 Write property tests for State_Manager document methods
    - **Property 7: Document Metadata Persistence**
    - **Validates: Requirements 3.1, 3.4, 3.5**

- [x] 2. Implement file storage and validation service
  - [x] 2.1 Create FileStorageService class
    - Implement store_file() method to save files with document ID as filename
    - Implement retrieve_file() method to load files from storage
    - Implement calculate_file_hash() method using SHA-256
    - Implement validate_file_exists() method
    - Implement validate_file_readable() method
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [x] 2.2 Write property tests for FileStorageService
    - **Property 2: Document Verification Round Trip**
    - **Property 9: File Integrity Verification**
    - **Validates: Requirements 2.4, 2.5, 8.5**
  
  - [x] 2.3 Create FileValidationService class
    - Implement validate_file_type() method (PDF, JPG, PNG)
    - Implement validate_file_size() method (max 5 MB)
    - Implement get_mime_type() method
    - _Requirements: 1.2, 1.3, 2.1, 2.2_
  
  - [x] 2.4 Write property tests for FileValidationService
    - **Property 1: File Upload Idempotence** (partial)
    - **Validates: Requirements 1.2, 1.3**

- [x] 3. Implement document verification orchestrator
  - [x] 3.1 Create DocumentVerificationOrchestrator class
    - Implement verify_document() method to call DocumentVerificationClient
    - Implement handle_verification_result() method to process results
    - Implement retry_verification() method with exponential backoff (max 3 retries)
    - Implement mark_verification_pending() method for timeouts
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 7.3_
  
  - [x] 3.2 Write property tests for DocumentVerificationOrchestrator
    - **Property 3: Verification Status Consistency**
    - **Property 10: Error Recovery Consistency**
    - **Validates: Requirements 4.4, 4.5, 7.3, 7.6**

- [x] 4. Implement claim eligibility validator
  - [x] 4.1 Create ClaimEligibilityValidator class
    - Implement validate_claim_eligibility() method
    - Implement validate_policy_status() method
    - Implement validate_claim_amount() method
    - Implement validate_coverage_availability() method
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_
  
  - [x] 4.2 Write property tests for ClaimEligibilityValidator
    - **Property 4: Claim Eligibility Invariant**
    - **Validates: Requirements 5.2, 5.3, 5.4, 5.5, 5.6**

- [x] 5. Implement blockchain transaction handler
  - [x] 5.1 Create BlockchainTransactionHandler class
    - Implement record_claim_decision() method
    - Implement create_transaction() method for APPROVE_CLAIM and REJECT_CLAIM
    - Implement retry_transaction() method with exponential backoff (max 3 retries)
    - Implement update_claim_status_after_blockchain() method
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 7.5, 7.6_
  
  - [x] 5.2 Write property tests for BlockchainTransactionHandler
    - **Property 5: Claim Status Transition Validity**
    - **Property 6: Blockchain Transaction Immutability**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**

- [x] 6. Create document upload API endpoint
  - [x] 6.1 Create app/api/documents.py with upload endpoint
    - Implement POST /api/documents/upload endpoint
    - Extract file from multipart/form-data request
    - Validate claim_id and sender parameters
    - Call FileValidationService to validate file
    - Call FileStorageService to store file
    - Call State_Manager to persist metadata
    - Return document ID and storage path
    - _Requirements: 1.6, 2.1, 2.2, 2.3, 2.4, 2.5, 2.7, 3.1_
  
  - [x] 6.2 Write property tests for upload endpoint
    - **Property 1: File Upload Idempotence**
    - **Property 2: Document Verification Round Trip**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.7**

- [x] 7. Implement document verification workflow
  - [x] 7.1 Create document verification trigger in upload endpoint
    - After successful file storage, call DocumentVerificationOrchestrator
    - Handle verification results (VERIFIED or FAILED)
    - If VERIFIED, trigger ClaimEligibilityValidator
    - If FAILED, update claim status to REJECTED
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7_
  
  - [x] 7.2 Write integration tests for verification workflow
    - Test successful verification flow
    - Test failed verification flow
    - Test timeout and retry flow
    - **Property 3: Verification Status Consistency**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7**

- [x] 8. Implement claim eligibility validation workflow
  - [x] 8.1 Create claim eligibility validation trigger in verification workflow
    - After successful document verification, call ClaimEligibilityValidator
    - If all checks pass, update claim status to APPROVED
    - If any check fails, update claim status to REJECTED with reason
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_
  
  - [x] 8.2 Write integration tests for eligibility validation workflow
    - Test successful eligibility validation
    - Test policy status validation failure
    - Test claim amount validation failures
    - Test coverage availability validation failure
    - **Property 4: Claim Eligibility Invariant**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7**

- [x] 9. Implement blockchain recording workflow
  - [x] 9.1 Create blockchain transaction trigger in eligibility validation workflow
    - After claim status update (APPROVED or REJECTED), call BlockchainTransactionHandler
    - Create appropriate blockchain transaction (APPROVE_CLAIM or REJECT_CLAIM)
    - Include claim ID, reason, and verification details in transaction
    - Add transaction to blockchain via Claim_Manager
    - Update claim status in State_Manager to reflect blockchain state
    - Record audit log entry
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_
  
  - [x] 9.2 Write integration tests for blockchain recording workflow
    - Test successful claim approval and blockchain recording
    - Test successful claim rejection and blockchain recording
    - Test transaction retry logic
    - **Property 5: Claim Status Transition Validity**
    - **Property 6: Blockchain Transaction Immutability**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5, 6.6**

- [x] 10. Implement access control and security
  - [x] 10.1 Add authentication and authorization checks to upload endpoint
    - Verify user is authenticated (check sender address)
    - Verify user is policy holder for the claim's policy
    - _Requirements: 8.1, 8.2_
  
  - [x] 10.2 Add file permission and integrity checks
    - Set restricted file permissions on stored files
    - Validate file hash on retrieval to detect tampering
    - _Requirements: 8.4, 8.5_
  
  - [x] 10.3 Write property tests for access control
    - **Property 8: Access Control Enforcement**
    - **Validates: Requirements 8.1, 8.2, 8.3**

- [x] 11. Create document retrieval endpoints
  - [x] 11.1 Create GET /api/documents/{document_id} endpoint
    - Verify user is authenticated and authorized
    - Return document metadata (filename, upload date, file size, verification status)
    - _Requirements: 10.2_
  
  - [x] 11.2 Create GET /api/documents/{document_id}/download endpoint
    - Verify user is authenticated and authorized (policy holder only)
    - Validate file hash before returning
    - Return document file
    - _Requirements: 10.4_
  
  - [x] 11.3 Create GET /api/claims/{claim_id}/documents endpoint
    - Verify user is authenticated and authorized
    - Return all documents associated with claim
    - _Requirements: 10.1_
  
  - [x] 11.4 Write property tests for document retrieval
    - **Property 8: Access Control Enforcement**
    - **Validates: Requirements 10.1, 10.2, 10.4**

- [x] 12. Implement error handling and recovery
  - [x] 12.1 Add error handling to upload endpoint
    - Handle file not found errors
    - Handle invalid file type errors
    - Handle file size errors
    - Handle storage failures with retry logic
    - Handle metadata persistence failures with retry logic
    - _Requirements: 7.1, 7.2_
  
  - [x] 12.2 Add error handling to verification workflow
    - Handle verification timeouts (mark as VERIFICATION_PENDING, retry asynchronously)
    - Handle verification failures (update claim status to REJECTED)
    - Handle service unavailable errors (retry with exponential backoff)
    - _Requirements: 7.3, 7.4_
  
  - [x] 12.3 Add error handling to blockchain workflow
    - Handle transaction failures (retry up to 3 times with exponential backoff)
    - Handle blockchain unavailable errors (retry with exponential backoff)
    - Handle state update failures (mark claim as FAILED_TO_PROCESS, alert admin)
    - _Requirements: 7.5, 7.6_
  
  - [x] 12.4 Write property tests for error recovery
    - **Property 10: Error Recovery Consistency**
    - **Validates: Requirements 7.3, 7.5, 7.6**

- [x] 13. Integrate with ClaimsManagement component
  - [x] 13.1 Update ClaimsManagement component to include document upload
    - Add DocumentUploadComponent to claim submission form
    - Pass claim ID and sender to upload component
    - Handle upload success/failure responses
    - Display upload status to user
    - _Requirements: 9.1, 9.2, 9.3_
  
  - [x] 13.2 Update ClaimsManagement component to display claim status
    - Display claim status (PENDING, APPROVED, REJECTED, PAID)
    - Display rejection reason if applicable
    - Display document verification status
    - _Requirements: 9.4, 9.5_
  
  - [x] 13.3 Write integration tests for ClaimsManagement integration
    - Test document upload from ClaimsManagement component
    - Test claim status display after verification
    - **Property 9: Error Recovery Consistency** (partial)
    - **Validates: Requirements 9.1, 9.2, 9.3, 9.4, 9.5**

- [x] 14. Create frontend DocumentUploadComponent
  - [x] 14.1 Create DocumentUploadComponent in healthchain-frontend/src/components/DocumentUpload.jsx
    - Create file input element
    - Implement file type validation (PDF, JPG, PNG)
    - Implement file size validation (max 5 MB)
    - Display validation errors with specific reasons
    - Display filename and file size on selection
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_
  
  - [x] 14.2 Implement file upload to backend
    - Create multipart/form-data request with file, claim_id, sender
    - Send POST request to /api/documents/upload endpoint
    - Handle upload progress
    - Handle upload errors with retry logic
    - _Requirements: 1.6_
  
  - [x] 14.3 Write unit tests for DocumentUploadComponent
    - Test file type validation
    - Test file size validation
    - Test error message display
    - Test upload request formatting
    - **Property 1: File Upload Idempotence** (partial)
    - **Validates: Requirements 1.2, 1.3, 1.4, 1.5, 1.6**

- [x] 15. Checkpoint - Ensure all tests pass
  - Ensure all unit tests pass
  - Ensure all property-based tests pass (minimum 100 iterations each)
  - Ensure all integration tests pass
  - Verify code coverage is at least 85%
  - Ask the user if questions arise

- [x] 16. Create document history and audit endpoints
  - [x] 16.1 Create GET /api/claims/{claim_id}/history endpoint
    - Return all status changes with timestamps and reasons
    - Include document verification events
    - _Requirements: 10.5_
  
  - [x] 16.2 Write property tests for history retrieval
    - Verify all status changes are recorded
    - Verify timestamps are accurate
    - **Validates: Requirements 10.5**

- [x] 17. Final checkpoint - Ensure all tests pass
  - Ensure all unit tests pass
  - Ensure all property-based tests pass (minimum 100 iterations each)
  - Ensure all integration tests pass
  - Verify code coverage is at least 85%
  - Verify all requirements are covered by tests
  - Ask the user if questions arise

## Notes

- All tasks are required for comprehensive college-level implementation
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- All tests should use pytest with pytest-asyncio for async operations
- Property tests should use Hypothesis for Python
- Minimum 100 iterations per property test
- Target code coverage: 85% minimum

