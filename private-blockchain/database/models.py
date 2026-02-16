"""SQLAlchemy database models"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.types import Numeric

from database.db import Base


class Block(Base):
    """Block model"""

    __tablename__ = "blocks"

    id = Column(String, primary_key=True)
    index = Column(Integer, unique=True, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    previous_hash = Column(String, nullable=False)
    merkle_root = Column(String, nullable=False)
    validator = Column(String, nullable=False)
    validator_signature = Column(String, nullable=False)
    nonce = Column(Integer, nullable=False)
    hash = Column(String, unique=True, nullable=False)

    # Relationships
    transactions = relationship("Transaction", back_populates="block")

    # Indexes
    __table_args__ = (Index("idx_block_index", "index"), Index("idx_block_hash", "hash"))


class Transaction(Base):
    """Transaction model"""

    __tablename__ = "transactions"

    id = Column(String, primary_key=True)
    block_id = Column(String, ForeignKey("blocks.id"), nullable=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    sender = Column(String, nullable=False)
    nonce = Column(Integer, nullable=False)
    action = Column(String, nullable=False)
    data = Column(Text, nullable=False)  # JSON string
    signature = Column(String, nullable=False)
    status = Column(String, nullable=False, default="PENDING")

    # Relationships
    block = relationship("Block", back_populates="transactions")

    # Indexes
    __table_args__ = (
        Index("idx_transaction_id", "id"),
        Index("idx_transaction_sender", "sender"),
        Index("idx_transaction_status", "status"),
    )


class Policy(Base):
    """Policy model"""

    __tablename__ = "policies"

    id = Column(String, primary_key=True)
    holder_id = Column(String, nullable=False)
    coverage_amount = Column(Numeric(18, 2), nullable=False)
    premium = Column(Numeric(18, 2), nullable=False)
    claimed_amount = Column(Numeric(18, 2), nullable=False, default=0)
    discount_percentage = Column(Float, nullable=False, default=0.0)
    status = Column(String, nullable=False, default="ACTIVE")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Indexes
    __table_args__ = (
        Index("idx_policy_id", "id"),
        Index("idx_policy_holder", "holder_id"),
        Index("idx_policy_status", "status"),
    )


class Claim(Base):
    """Claim model"""

    __tablename__ = "claims"

    id = Column(String, primary_key=True)
    policy_id = Column(String, nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    description = Column(String, nullable=False)
    status = Column(String, nullable=False, default="PENDING")
    fraud_risk_score = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    paid_at = Column(DateTime, nullable=True)

    # Indexes
    __table_args__ = (
        Index("idx_claim_id", "id"),
        Index("idx_claim_policy", "policy_id"),
        Index("idx_claim_status", "status"),
    )


class FitnessData(Base):
    """Fitness data model"""

    __tablename__ = "fitness_data"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    steps = Column(Integer, nullable=False)
    heart_rate = Column(Integer, nullable=False)
    sleep_hours = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Indexes
    __table_args__ = (
        Index("idx_fitness_user", "user_id"),
        Index("idx_fitness_timestamp", "timestamp"),
    )


class AuditLog(Base):
    """Audit log model"""

    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    actor = Column(String, nullable=False)
    action = Column(String, nullable=False)
    entity_type = Column(String, nullable=False)
    entity_id = Column(String, nullable=False)
    old_value = Column(Text, nullable=True)  # JSON string
    new_value = Column(Text, nullable=True)  # JSON string
    details = Column(String, nullable=True)

    # Indexes
    __table_args__ = (
        Index("idx_audit_timestamp", "timestamp"),
        Index("idx_audit_entity", "entity_type", "entity_id"),
        Index("idx_audit_actor", "actor"),
    )


class User(Base):
    """User model for role-based access control"""

    __tablename__ = "users"

    id = Column(String, primary_key=True)
    address = Column(String, unique=True, nullable=False)
    role = Column(String, nullable=False, default="HOLDER")
    public_key = Column(Text, nullable=False)
    is_active = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Indexes
    __table_args__ = (
        Index("idx_user_address", "address"),
        Index("idx_user_role", "role"),
        Index("idx_user_active", "is_active"),
    )


class Role(Base):
    """Role model for role-based access control"""

    __tablename__ = "roles"

    id = Column(String, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    permissions = Column(Text, nullable=False)  # JSON string of permissions
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Indexes
    __table_args__ = (
        Index("idx_role_name", "name"),
    )


class WellnessRedemption(Base):
    """Wellness points redemption model"""

    __tablename__ = "wellness_redemptions"

    user_id = Column(String, primary_key=True)
    redeemed_points = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class Document(Base):
    """Document model for uploaded medical documents"""

    __tablename__ = "documents"

    id = Column(String, primary_key=True)  # DOC-12345678
    claim_id = Column(String, ForeignKey("claims.id"), nullable=False)
    original_filename = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    storage_path = Column(String, nullable=False)
    file_hash = Column(String, nullable=False)  # SHA-256 for integrity
    verification_status = Column(String, nullable=False, default="PENDING")
    verification_result = Column(Text, nullable=True)  # JSON
    uploaded_by = Column(String, nullable=False)  # User address
    uploaded_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    claim = relationship("Claim", foreign_keys=[claim_id])

    # Indexes
    __table_args__ = (
        Index("idx_document_id", "id"),
        Index("idx_document_claim", "claim_id"),
        Index("idx_document_verification_status", "verification_status"),
        Index("idx_document_uploaded_by", "uploaded_by"),
    )
