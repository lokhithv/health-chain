import React, { useState } from 'react';

export default function DocumentUpload({ claimId, sender, onUploadSuccess, onUploadError }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [validationError, setValidationError] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);

  const ALLOWED_TYPES = ['application/pdf', 'image/jpeg', 'image/png'];
  const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5 MB

  const validateFileType = (file) => {
    if (!ALLOWED_TYPES.includes(file.type)) {
      return {
        valid: false,
        error: 'Invalid file type. Allowed: PDF, JPG, PNG'
      };
    }
    return { valid: true };
  };

  const validateFileSize = (file) => {
    if (file.size > MAX_FILE_SIZE) {
      return {
        valid: false,
        error: `File size exceeds 5 MB limit (${(file.size / 1024 / 1024).toFixed(2)} MB)`
      };
    }
    return { valid: true };
  };

  const handleFileSelect = (event) => {
    const selectedFile = event.target.files?.[0];
    if (!selectedFile) {
      setFile(null);
      setValidationError(null);
      return;
    }

    // Validate file type
    const typeValidation = validateFileType(selectedFile);
    if (!typeValidation.valid) {
      setValidationError(typeValidation.error);
      setFile(null);
      return;
    }

    // Validate file size
    const sizeValidation = validateFileSize(selectedFile);
    if (!sizeValidation.valid) {
      setValidationError(sizeValidation.error);
      setFile(null);
      return;
    }

    // File is valid
    setFile(selectedFile);
    setValidationError(null);
  };

  const handleUpload = async () => {
    if (!file) {
      setValidationError('Please select a file to upload');
      return;
    }

    if (!claimId || !sender) {
      setValidationError('Claim ID and sender address are required');
      return;
    }

    try {
      setUploading(true);
      setValidationError(null);
      setUploadProgress(0);

      // Create form data with all required fields
      const formData = new FormData();
      formData.append('file', file);
      formData.append('claim_id', claimId);
      formData.append('document_type', 'medical_bill');
      formData.append('patient_id', sender);
      formData.append('patient_wallet', sender);
      formData.append('consent_given', 'true');
      formData.append('sender', sender);

      // Upload document to verification service via proxy
      const response = await fetch('/api/documents/document', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Upload failed');
      }

      const result = await response.json();
      setUploadProgress(100);

      // Call success callback
      if (onUploadSuccess) {
        onUploadSuccess(result);
      }

      // Reset form
      setFile(null);
      setUploadProgress(0);

    } catch (error) {
      setValidationError(error.message);
      if (onUploadError) {
        onUploadError(error);
      }
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="document-upload-component">
      <h3>Upload Supporting Document</h3>

      {/* File Input */}
      <div className="file-input-wrapper">
        <input
          type="file"
          accept=".pdf,.jpg,.jpeg,.png"
          onChange={handleFileSelect}
          disabled={uploading}
          id="document-file-input"
        />
        <label htmlFor="document-file-input" className="file-input-label">
          Choose File (PDF, JPG, PNG - Max 5 MB)
        </label>
      </div>

      {/* File Info */}
      {file && (
        <div className="file-info">
          <p>
            <strong>Selected File:</strong> {file.name}
          </p>
          <p>
            <strong>File Size:</strong> {(file.size / 1024).toFixed(2)} KB
          </p>
          <p>
            <strong>File Type:</strong> {file.type || 'Unknown'}
          </p>
        </div>
      )}

      {/* Validation Error */}
      {validationError && (
        <div className="validation-error">
          <p>{validationError}</p>
        </div>
      )}

      {/* Upload Progress */}
      {uploading && (
        <div className="upload-progress">
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
          <p>Uploading... {uploadProgress}%</p>
        </div>
      )}

      {/* Upload Button */}
      <button
        onClick={handleUpload}
        disabled={!file || uploading}
        className="btn-upload-document"
      >
        {uploading ? 'Uploading...' : 'Upload Document'}
      </button>

      {/* Help Text */}
      <div className="help-text">
        <p>
          <strong>Supported formats:</strong> PDF, JPG, PNG
        </p>
        <p>
          <strong>Maximum file size:</strong> 5 MB
        </p>
        <p>
          <strong>Note:</strong> Your document will be verified for authenticity
          and may take a few moments to process.
        </p>
      </div>
    </div>
  );
}
