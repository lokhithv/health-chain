"""Request validation utilities for API endpoints"""

import re
from typing import Any, Dict, Optional
from decimal import Decimal


class ValidationError(Exception):
    """Raised when validation fails"""
    pass


class RequestValidator:
    """Validates API request parameters"""

    # Address format: 40-character hex string with 0x prefix
    ADDRESS_PATTERN = re.compile(r"^0x[0-9a-fA-F]{40}$")
    
    # Hash format: 64-character hex string
    HASH_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")
    
    # ID format: alphanumeric with hyphens
    ID_PATTERN = re.compile(r"^[a-zA-Z0-9\-_]+$")

    @staticmethod
    def validate_address(address: str, field_name: str = "address") -> str:
        """
        Validate Ethereum-style address format
        
        Args:
            address: Address to validate
            field_name: Name of field for error messages
            
        Returns:
            Validated address (with 0x prefix)
            
        Raises:
            ValidationError: If address is invalid
        """
        if not isinstance(address, str):
            raise ValidationError(f"{field_name} must be a string")
        
        # Add 0x prefix if missing
        if not address.startswith('0x'):
            address = '0x' + address
        
        if not RequestValidator.ADDRESS_PATTERN.match(address):
            raise ValidationError(
                f"{field_name} must be a 40-character hex string with 0x prefix"
            )
        
        return address

    @staticmethod
    def validate_hash(hash_value: str, field_name: str = "hash") -> str:
        """
        Validate hash format (64-character hex string)
        
        Args:
            hash_value: Hash to validate
            field_name: Name of field for error messages
            
        Returns:
            Validated hash
            
        Raises:
            ValidationError: If hash is invalid
        """
        if not isinstance(hash_value, str):
            raise ValidationError(f"{field_name} must be a string")
        
        if not RequestValidator.HASH_PATTERN.match(hash_value):
            raise ValidationError(
                f"{field_name} must be a 64-character hex string"
            )
        
        return hash_value

    @staticmethod
    def validate_string(
        value: str,
        field_name: str = "value",
        min_length: int = 1,
        max_length: int = 1000,
    ) -> str:
        """
        Validate string parameter
        
        Args:
            value: String to validate
            field_name: Name of field for error messages
            min_length: Minimum string length
            max_length: Maximum string length
            
        Returns:
            Validated string
            
        Raises:
            ValidationError: If string is invalid
        """
        if not isinstance(value, str):
            raise ValidationError(f"{field_name} must be a string")
        
        if len(value) < min_length:
            raise ValidationError(
                f"{field_name} must be at least {min_length} characters"
            )
        
        if len(value) > max_length:
            raise ValidationError(
                f"{field_name} must be at most {max_length} characters"
            )
        
        return value.strip()

    @staticmethod
    def validate_integer(
        value: int,
        field_name: str = "value",
        min_value: Optional[int] = None,
        max_value: Optional[int] = None,
    ) -> int:
        """
        Validate integer parameter
        
        Args:
            value: Integer to validate
            field_name: Name of field for error messages
            min_value: Minimum allowed value
            max_value: Maximum allowed value
            
        Returns:
            Validated integer
            
        Raises:
            ValidationError: If integer is invalid
        """
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValidationError(f"{field_name} must be an integer")
        
        if min_value is not None and value < min_value:
            raise ValidationError(
                f"{field_name} must be at least {min_value}"
            )
        
        if max_value is not None and value > max_value:
            raise ValidationError(
                f"{field_name} must be at most {max_value}"
            )
        
        return value

    @staticmethod
    def validate_decimal(
        value: Any,
        field_name: str = "value",
        min_value: Optional[Decimal] = None,
        max_value: Optional[Decimal] = None,
    ) -> Decimal:
        """
        Validate decimal parameter
        
        Args:
            value: Decimal to validate
            field_name: Name of field for error messages
            min_value: Minimum allowed value
            max_value: Maximum allowed value
            
        Returns:
            Validated decimal
            
        Raises:
            ValidationError: If decimal is invalid
        """
        try:
            decimal_value = Decimal(str(value))
        except Exception:
            raise ValidationError(f"{field_name} must be a valid decimal number")
        
        if decimal_value < 0:
            raise ValidationError(f"{field_name} must be non-negative")
        
        if min_value is not None and decimal_value < min_value:
            raise ValidationError(
                f"{field_name} must be at least {min_value}"
            )
        
        if max_value is not None and decimal_value > max_value:
            raise ValidationError(
                f"{field_name} must be at most {max_value}"
            )
        
        return decimal_value

    @staticmethod
    def validate_float(
        value: float,
        field_name: str = "value",
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
    ) -> float:
        """
        Validate float parameter
        
        Args:
            value: Float to validate
            field_name: Name of field for error messages
            min_value: Minimum allowed value
            max_value: Maximum allowed value
            
        Returns:
            Validated float
            
        Raises:
            ValidationError: If float is invalid
        """
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValidationError(f"{field_name} must be a number")
        
        float_value = float(value)
        
        if min_value is not None and float_value < min_value:
            raise ValidationError(
                f"{field_name} must be at least {min_value}"
            )
        
        if max_value is not None and float_value > max_value:
            raise ValidationError(
                f"{field_name} must be at most {max_value}"
            )
        
        return float_value

    @staticmethod
    def validate_id(id_value: str, field_name: str = "id") -> str:
        """
        Validate ID format (alphanumeric with hyphens and underscores)
        
        Args:
            id_value: ID to validate
            field_name: Name of field for error messages
            
        Returns:
            Validated ID
            
        Raises:
            ValidationError: If ID is invalid
        """
        if not isinstance(id_value, str):
            raise ValidationError(f"{field_name} must be a string")
        
        if not RequestValidator.ID_PATTERN.match(id_value):
            raise ValidationError(
                f"{field_name} must contain only alphanumeric characters, hyphens, and underscores"
            )
        
        if len(id_value) < 1 or len(id_value) > 255:
            raise ValidationError(
                f"{field_name} must be between 1 and 255 characters"
            )
        
        return id_value

    @staticmethod
    def validate_policy_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate policy creation data
        
        Args:
            data: Policy data to validate
            
        Returns:
            Validated policy data
            
        Raises:
            ValidationError: If data is invalid
        """
        if not isinstance(data, dict):
            raise ValidationError("Policy data must be a dictionary")
        
        # Validate holder_id
        if "holder_id" not in data:
            raise ValidationError("holder_id is required")
        data["holder_id"] = RequestValidator.validate_id(
            data["holder_id"], "holder_id"
        )
        
        # Validate coverage_amount
        if "coverage_amount" not in data:
            raise ValidationError("coverage_amount is required")
        data["coverage_amount"] = RequestValidator.validate_decimal(
            data["coverage_amount"],
            "coverage_amount",
            min_value=Decimal("0"),
            max_value=Decimal("999999999.99"),
        )
        
        # Validate premium
        if "premium" not in data:
            raise ValidationError("premium is required")
        data["premium"] = RequestValidator.validate_decimal(
            data["premium"],
            "premium",
            min_value=Decimal("0"),
            max_value=Decimal("999999999.99"),
        )
        
        return data

    @staticmethod
    def validate_claim_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate claim submission data
        
        Args:
            data: Claim data to validate
            
        Returns:
            Validated claim data
            
        Raises:
            ValidationError: If data is invalid
        """
        if not isinstance(data, dict):
            raise ValidationError("Claim data must be a dictionary")
        
        # Validate policy_id
        if "policy_id" not in data:
            raise ValidationError("policy_id is required")
        data["policy_id"] = RequestValidator.validate_id(
            data["policy_id"], "policy_id"
        )
        
        # Validate amount
        if "amount" not in data:
            raise ValidationError("amount is required")
        data["amount"] = RequestValidator.validate_decimal(
            data["amount"],
            "amount",
            min_value=Decimal("0.01"),
            max_value=Decimal("999999999.99"),
        )
        
        # Validate description
        if "description" not in data:
            raise ValidationError("description is required")
        data["description"] = RequestValidator.validate_string(
            data["description"],
            "description",
            min_length=1,
            max_length=500,
        )
        
        return data

    @staticmethod
    def validate_fitness_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate fitness data
        
        Args:
            data: Fitness data to validate
            
        Returns:
            Validated fitness data
            
        Raises:
            ValidationError: If data is invalid
        """
        if not isinstance(data, dict):
            raise ValidationError("Fitness data must be a dictionary")
        
        # Validate user_id
        if "user_id" not in data:
            raise ValidationError("user_id is required")
        data["user_id"] = RequestValidator.validate_id(
            data["user_id"], "user_id"
        )
        
        # Validate steps
        if "steps" not in data:
            raise ValidationError("steps is required")
        data["steps"] = RequestValidator.validate_integer(
            data["steps"],
            "steps",
            min_value=0,
            max_value=100000,
        )
        
        # Validate heart_rate
        if "heart_rate" not in data:
            raise ValidationError("heart_rate is required")
        data["heart_rate"] = RequestValidator.validate_integer(
            data["heart_rate"],
            "heart_rate",
            min_value=30,
            max_value=200,
        )
        
        # Validate sleep_hours
        if "sleep_hours" not in data:
            raise ValidationError("sleep_hours is required")
        data["sleep_hours"] = RequestValidator.validate_float(
            data["sleep_hours"],
            "sleep_hours",
            min_value=0.0,
            max_value=24.0,
        )
        
        return data
