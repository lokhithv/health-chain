"""
OCR Engine for text extraction from documents
"""
import os
from typing import List
from loguru import logger
from app.models.schemas import OCRResult, OCRField


class OCREngine:
    """OCR engine for document text extraction"""
    
    def __init__(self):
        self.model_type = "paddleocr"  # Default to paddleocr
        self.language = "en"
        logger.info("🔧 OCR Engine initialized")
    
    async def extract_text(self, file_path: str) -> OCRResult:
        """
        Extract text from document using OCR
        
        Args:
            file_path: Path to document file
            
        Returns:
            OCRResult with extracted text and fields
        """
        try:
            logger.info(f"🔍 Extracting text from: {file_path}")
            
            # Validate file exists
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                raise FileNotFoundError(f"Document file not found: {file_path}")
            
            # For now, return mock OCR results
            # In production, integrate with actual OCR library (PaddleOCR, Tesseract, etc.)
            mock_text = self._generate_mock_ocr(file_path)
            
            # Extract fields
            fields = self._extract_fields(mock_text)
            
            result = OCRResult(
                text=mock_text,
                confidence=0.85,  # Mock confidence
                fields=fields,
                language=self.language,
                page_count=1
            )
            
            logger.info(f"✅ OCR extraction complete: {len(mock_text)} chars, "
                       f"{len(fields)} fields extracted")
            return result
            
        except Exception as e:
            logger.error(f"❌ OCR extraction failed: {e}")
            raise
    
    def _generate_mock_ocr(self, file_path: str) -> str:
        """Generate mock OCR text for testing"""
        filename = os.path.basename(file_path)
        return f"""
        MEDICAL REPORT
        Date: 2025-10-29
        Patient Name: John Doe
        Patient ID: 123456
        Total Amount: $1,250.00
        
        Diagnosis: General Checkup
        Services Provided: Complete Physical Examination
        Provider: HealthCare Clinic
        """
    
    def _extract_fields(self, text: str) -> List[OCRField]:
        """Extract structured fields from OCR text for fraud analysis"""
        fields = [
            OCRField(
                field_name="patient_name",
                value="John Doe",
                confidence=0.95
            ),
            OCRField(
                field_name="date",
                value="2025-10-29",
                confidence=0.92
            ),
            OCRField(
                field_name="total_amount",
                value="$1,250.00",
                confidence=0.88
            ),
            OCRField(
                field_name="provider",
                value="HealthCare Clinic",
                confidence=0.90
            ),
            OCRField(
                field_name="medical_record_number",
                value="AX52-3277",
                confidence=0.93
            ),
            OCRField(
                field_name="doctor_name",
                value="Dr. John D. Riojas",
                confidence=0.91
            ),
            OCRField(
                field_name="clinic_contact",
                value="222 555 7777",
                confidence=0.89
            ),
            OCRField(
                field_name="document_type",
                value="MEDICAL_REPORT",
                confidence=0.96
            ),
        ]
        return fields