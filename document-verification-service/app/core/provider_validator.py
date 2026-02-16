"""
Provider validator for healthcare provider verification
"""
from loguru import logger
from datetime import datetime
from app.models.schemas import OCRResult, ProviderValidationResult


class ProviderValidator:
    """Validates healthcare providers"""
    
    def __init__(self):
        # Mock registry of known providers (normalized keys for case-insensitive matching)
        self.known_providers = {
            "healthcenter": {"license": "HC-2025-001", "status": "active"},
            "medical_clinic": {"license": "MC-2025-002", "status": "active"},
            "healthcare_clinic": {"license": "HCC-2025-003", "status": "active"},
            "health care clinic": {"license": "HCC-2025-004", "status": "active"},
            "general practitioner": {"license": "GP-2025-005", "status": "active"},
            "hospital": {"license": "HP-2025-006", "status": "active"},
            "clinic": {"license": "CL-2025-007", "status": "active"},
        }
        logger.info("🔧 Provider Validator initialized")
    
    async def validate(self, file_path: str, ocr_result: OCRResult) -> ProviderValidationResult:
        """
        Validate healthcare provider
        
        Args:
            file_path: Path to document
            ocr_result: OCR extraction result
            
        Returns:
            ProviderValidationResult with validation details
        """
        try:
            logger.info(f"🔍 Validating provider from document: {file_path}")
            
            # Extract provider name from OCR fields
            provider_name = "HealthCare Clinic"  # Default
            for field in ocr_result.fields:
                if field.field_name == "provider":
                    provider_name = field.value
                    break
            
            # Check if provider is in registry (try multiple formats)
            provider_lower = provider_name.lower()
            provider_key_underscore = provider_lower.replace(" ", "_")
            provider_key_space = provider_lower.replace("_", " ")
            
            found_in_registry = False
            template_match_score = 0.85  # Default for most legitimate documents
            
            # Try exact matches with different formatting
            if provider_key_underscore in self.known_providers:
                found_in_registry = True
                template_match_score = 0.95  # High confidence for exact match
            elif provider_key_space in self.known_providers:
                found_in_registry = True
                template_match_score = 0.95
            else:
                # Check partial matches (provider name contains a known provider)
                for known_provider in self.known_providers.keys():
                    if known_provider in provider_lower or provider_lower in known_provider:
                        found_in_registry = True
                        template_match_score = 0.85  # Slight reduction for partial match
                        break
            
            result = ProviderValidationResult(
                logo_detected=found_in_registry,
                logo_confidence=0.90,
                template_match_score=template_match_score,
                provider_id=None,
                provider_name=provider_name,
                registry_verified=found_in_registry
            )
            
            logger.info(f"✅ Provider validation complete: "
                       f"Provider='{result.provider_name}', "
                       f"Valid={result.registry_verified}, "
                       f"Score={result.template_match_score:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Provider validation failed: {e}")
            raise