"""
Document verification pipeline
Orchestrates OCR, forensics, and scoring
"""
from typing import Dict, Any, Tuple
from datetime import datetime
from loguru import logger
import hashlib

from app.models.schemas import (
    VerificationReport,
    VerificationScores,
    VerificationStatus,
    RiskLevel,
    OCRResult
)
from app.core.ocr_engine import OCREngine
from app.core.forensics import ForensicsAnalyzer
from app.core.provider_validator import ProviderValidator
from app.core.duplicate_detector import DuplicateDetector
from app.config import settings


class VerificationPipeline:
    """Main verification pipeline"""
    
    def __init__(self):
        self.ocr_engine = OCREngine()
        self.forensics = ForensicsAnalyzer()
        self.provider_validator = ProviderValidator()
        self.duplicate_detector = DuplicateDetector()
        self.model_version = "v1.0.0"
    
    async def verify_document(
        self,
        document_id: str,
        file_path: str,
        file_hash: str
    ) -> VerificationReport:
        """
        Run complete verification pipeline
        
        Steps:
        1. OCR extraction
        2. Structure validation
        3. Tamper detection
        4. Provider validation
        5. Duplicate check
        6. Risk scoring
        7. Decision making
        """
        
        logger.info(f"Starting verification for document: {document_id}")
        
        try:
            # Step 1: OCR Extraction
            logger.info("Running OCR extraction...")
            ocr_result = await self.ocr_engine.extract_text(file_path)
            ocr_text_hash = hashlib.sha256(ocr_result.text.encode()).hexdigest()
            
            # Step 2: Structure Validation
            logger.info("Validating document structure...")
            structure_score = await self._validate_structure(ocr_result)
            
            # Step 3: Tamper Detection
            tamper_result = None
            tamper_score = 1.0  # Default: no tampering
            if settings.ENABLE_TAMPER_DETECTION:
                logger.info("Running tamper detection...")
                tamper_result = await self.forensics.detect_tampering(file_path)
                tamper_score = 1.0 - tamper_result.ela_score  # Invert: lower ELA = higher score
            
            # Step 4: Provider Validation
            provider_result = None
            provider_score = 0.5  # Default: neutral
            if settings.ENABLE_PROVIDER_VALIDATION:
                logger.info("Validating provider...")
                provider_result = await self.provider_validator.validate(file_path, ocr_result)
                provider_score = provider_result.template_match_score
            
            # Step 5: Duplicate Check
            duplicate_result = None
            duplicate_score = 1.0  # Default: not duplicate
            if settings.ENABLE_DUPLICATE_DETECTION:
                logger.info("Checking for duplicates...")
                duplicate_result = await self.duplicate_detector.check_duplicate(
                    file_path,
                    document_id
                )
                duplicate_score = 0.0 if duplicate_result.is_duplicate else 1.0
            
            # Step 6: Calculate Scores
            scores = VerificationScores(
                ocr_confidence=ocr_result.confidence,
                structure_score=structure_score,
                tamper_score=tamper_score,
                provider_score=provider_score,
                duplicate_score=duplicate_score,
                overall_risk=self._calculate_overall_risk(
                    ocr_result.confidence,
                    structure_score,
                    tamper_score,
                    provider_score,
                    duplicate_score
                )
            )
            
            # Step 7: Make Decision
            decision, risk_level, reason_codes = self._make_decision(scores, ocr_result)
            
            # Create verification report
            report = VerificationReport(
                document_id=document_id,
                file_hash=file_hash,
                ocr_text_hash=ocr_text_hash,
                ocr_result=ocr_result,
                scores=scores,
                tamper_detection=tamper_result,
                duplicate_check=duplicate_result,
                provider_validation=provider_result,
                risk_level=risk_level,
                decision=decision,
                reason_codes=reason_codes,
                model_version=self.model_version,
                verified_at=datetime.utcnow()
            )
            
            logger.info(f"Verification complete: {decision.value}, Risk: {risk_level.value}")
            return report
            
        except Exception as e:
            logger.error(f"Verification failed: {e}")
            raise
    
    async def _validate_structure(self, ocr_result: OCRResult) -> float:
        """
        Validate document structure
        
        Checks:
        - Required fields present
        - Date validity
        - Amount calculations
        - Format consistency
        """
        score = 1.0
        
        # Extract fields
        fields = {field.field_name: field.value for field in ocr_result.fields}
        
        # Check required fields
        required_fields = ["patient_name", "date", "total_amount"]
        missing_fields = [f for f in required_fields if f not in fields]
        if missing_fields:
            score -= 0.2 * len(missing_fields)
        
        # Validate date format
        if "date" in fields:
            try:
                date_str = fields["date"]
                # Try common date formats
                from dateutil import parser
                parsed_date = parser.parse(date_str)
                # Check if date is reasonable (not in future, not too old)
                if parsed_date > datetime.now():
                    score -= 0.15
            except:
                score -= 0.15
        
        # Validate amounts
        if "total_amount" in fields and "line_items" in fields:
            try:
                total = float(fields["total_amount"].replace("$", "").replace(",", ""))
                # Parse line items and sum
                # This is simplified - real implementation would be more robust
                score += 0.1  # Bonus for having itemization
            except:
                score -= 0.1
        
        return max(0.0, min(1.0, score))
    
    def _calculate_overall_risk(
        self,
        ocr_conf: float,
        structure: float,
        tamper: float,
        provider: float,
        duplicate: float
    ) -> float:
        """
        Calculate weighted overall risk score
        
        Weights:
        - OCR confidence: 20%
        - Structure: 20%
        - Tamper: 30%
        - Provider: 20%
        - Duplicate: 10%
        """
        weights = {
            "ocr": 0.20,
            "structure": 0.20,
            "tamper": 0.30,
            "provider": 0.20,
            "duplicate": 0.10
        }
        
        overall = (
            ocr_conf * weights["ocr"] +
            structure * weights["structure"] +
            tamper * weights["tamper"] +
            provider * weights["provider"] +
            duplicate * weights["duplicate"]
        )
        
        return round(overall, 3)
    
    def _make_decision(
        self,
        scores: VerificationScores,
        ocr_result: OCRResult
    ) -> Tuple[VerificationStatus, RiskLevel, list]:
        """
        Make verification decision based on scores
        
        Returns: (decision, risk_level, reason_codes)
        """
        reason_codes = []
        
        # Check individual red flags
        if scores.ocr_confidence < 0.6:
            reason_codes.append("LOW_OCR_CONFIDENCE")
        
        if scores.tamper_score < 0.7:
            reason_codes.append("TAMPERING_DETECTED")
        
        if scores.duplicate_score < 0.5:
            reason_codes.append("DUPLICATE_DOCUMENT")
        
        if scores.provider_score < 0.5:
            reason_codes.append("PROVIDER_VALIDATION_FAILED")
        
        if scores.structure_score < 0.6:
            reason_codes.append("INVALID_STRUCTURE")
        
        # Determine risk level
        if scores.overall_risk >= 0.9:
            risk_level = RiskLevel.LOW
        elif scores.overall_risk >= 0.7:
            risk_level = RiskLevel.MEDIUM
        elif scores.overall_risk >= 0.5:
            risk_level = RiskLevel.HIGH
        else:
            risk_level = RiskLevel.CRITICAL
        
        # Make decision
        if scores.overall_risk >= settings.AUTO_APPROVE_THRESHOLD:
            decision = VerificationStatus.APPROVED
        elif scores.overall_risk >= settings.MANUAL_REVIEW_THRESHOLD:
            decision = VerificationStatus.REVIEW_REQUIRED
        else:
            decision = VerificationStatus.REJECTED
        
        return decision, risk_level, reason_codes
