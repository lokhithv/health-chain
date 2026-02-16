"""Enumerations for blockchain entities"""

from enum import Enum


class TransactionStatus(str, Enum):
    """Transaction status enumeration"""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    FAILED = "FAILED"


class TransactionAction(str, Enum):
    """Transaction action types"""

    CREATE_POLICY = "createPolicy"
    ACTIVATE_POLICY = "activatePolicy"
    DEACTIVATE_POLICY = "deactivatePolicy"
    SUBMIT_CLAIM = "submitClaim"
    APPROVE_CLAIM = "approveClaim"
    REJECT_CLAIM = "rejectClaim"
    PAY_CLAIM = "payClaim"
    UPDATE_FITNESS_DATA = "updateFitnessData"


class PolicyStatus(str, Enum):
    """Policy status enumeration"""

    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class ClaimStatus(str, Enum):
    """Claim status enumeration"""

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PAID = "PAID"


class UserRole(str, Enum):
    """User role enumeration"""

    ADMIN = "ADMIN"
    INSURER = "INSURER"
    ORACLE = "ORACLE"
    HOLDER = "HOLDER"
