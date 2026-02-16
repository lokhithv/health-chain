import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import DocumentUpload from './DocumentUpload';

describe('DocumentUploadComponent', () => {
  const mockOnUploadSuccess = jest.fn();
  const mockOnUploadError = jest.fn();
  const defaultProps = {
    claimId: 'CLM-123',
    sender: '0x1234567890abcdef',
    onUploadSuccess: mockOnUploadSuccess,
    onUploadError: mockOnUploadError,
  };

  beforeEach(() => {
    jest.clearAllMocks();
    global.fetch = jest.fn();
  });

  describe('File Type Validation', () => {
    test('accepts PDF files', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.queryByText(/invalid file type/i)).not.toBeInTheDocument();
    });

    test('accepts JPG files', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.jpg', { type: 'image/jpeg' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.queryByText(/invalid file type/i)).not.toBeInTheDocument();
    });

    test('accepts PNG files', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.png', { type: 'image/png' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.queryByText(/invalid file type/i)).not.toBeInTheDocument();
    });

    test('rejects DOCX files', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.docx', { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/invalid file type/i)).toBeInTheDocument();
    });

    test('rejects TXT files', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.txt', { type: 'text/plain' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/invalid file type/i)).toBeInTheDocument();
    });

    test('rejects EXE files', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.exe', { type: 'application/x-msdownload' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/invalid file type/i)).toBeInTheDocument();
    });
  });

  describe('File Size Validation', () => {
    test('accepts files under 5 MB', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['x'.repeat(1024 * 1024)], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.queryByText(/exceeds 5 MB/i)).not.toBeInTheDocument();
    });

    test('rejects files over 5 MB', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['x'.repeat(6 * 1024 * 1024)], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/exceeds 5 MB/i)).toBeInTheDocument();
    });

    test('displays file size in KB', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['x'.repeat(1024 * 100)], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/100\.00 KB/)).toBeInTheDocument();
    });
  });

  describe('Error Message Display', () => {
    test('displays validation error for invalid file type', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.txt', { type: 'text/plain' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/invalid file type/i)).toBeInTheDocument();
    });

    test('displays validation error for oversized file', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['x'.repeat(6 * 1024 * 1024)], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/exceeds 5 MB/i)).toBeInTheDocument();
    });

    test('clears error when valid file is selected', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      // First upload invalid file
      let file = new File(['content'], 'test.txt', { type: 'text/plain' });
      let input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      await userEvent.upload(input, file);
      expect(screen.getByText(/invalid file type/i)).toBeInTheDocument();
      
      // Then upload valid file
      file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
      input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      await userEvent.upload(input, file);
      expect(screen.queryByText(/invalid file type/i)).not.toBeInTheDocument();
    });
  });

  describe('File Selection Display', () => {
    test('displays filename on selection', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'medical_report.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/medical_report\.pdf/)).toBeInTheDocument();
    });

    test('displays file size on selection', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['x'.repeat(2048)], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/2\.00 KB/)).toBeInTheDocument();
    });

    test('displays file type on selection', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      expect(screen.getByText(/application\/pdf/)).toBeInTheDocument();
    });
  });

  describe('Upload Request Formatting', () => {
    test('sends multipart/form-data request with correct parameters', async () => {
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ document_id: 'DOC-123' }),
      });

      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      const uploadButton = screen.getByRole('button', { name: /upload document/i });
      await userEvent.click(uploadButton);
      
      await waitFor(() => {
        expect(global.fetch).toHaveBeenCalledWith(
          '/api/documents/document',
          expect.objectContaining({
            method: 'POST',
            body: expect.any(FormData),
          })
        );
      });
    });

    test('includes file, claim_id, and sender in request', async () => {
      global.fetch.mockResolvedValueOnce({
        ok: true,
        json: async () => ({ document_id: 'DOC-123' }),
      });

      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      const uploadButton = screen.getByRole('button', { name: /upload document/i });
      await userEvent.click(uploadButton);
      
      await waitFor(() => {
        const call = global.fetch.mock.calls[0];
        const formData = call[1].body;
        expect(formData.get('file')).toBe(file);
        expect(formData.get('claim_id')).toBe('CLM-123');
        expect(formData.get('sender')).toBe('0x1234567890abcdef');
      });
    });
  });

  describe('Upload Button State', () => {
    test('disables upload button when no file is selected', () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const uploadButton = screen.getByRole('button', { name: /upload document/i });
      expect(uploadButton).toBeDisabled();
    });

    test('enables upload button when valid file is selected', async () => {
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      const uploadButton = screen.getByRole('button', { name: /upload document/i });
      expect(uploadButton).not.toBeDisabled();
    });

    test('disables upload button during upload', async () => {
      global.fetch.mockImplementationOnce(() => new Promise(() => {})); // Never resolves
      
      render(<DocumentUpload {...defaultProps} />);
      
      const file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
      const input = screen.getByRole('button', { name: /choose file/i }).parentElement.querySelector('input');
      
      await userEvent.upload(input, file);
      
      const uploadButton = screen.getByRole('button', { name: /upload document/i });
      await userEvent.click(uploadButton);
      
      expect(uploadButton).toBeDisabled();
    });
  });
});
