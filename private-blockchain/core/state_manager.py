"""State management and persistence layer"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from decimal import Decimal
from sqlalchemy.orm import Session

from database.models import (
    Policy as PolicyModel,
    Claim as ClaimModel,
    FitnessData as FitnessDataModel,
    AuditLog as AuditLogModel,
    Block as BlockModel,
    Transaction as TransactionModel,
    Document as DocumentModel,
)
from models.enums import PolicyStatus, ClaimStatus

logger = logging.getLogger("healthchain")


class StateManager:
    """Manages blockchain state with in-memory cache and database persistence"""

    def __init__(self, db_session: Session):
        """
        Initialize state manager

        Args:
            db_session: SQLAlchemy database session
        """
        self.db = db_session
        self._policies_cache: Dict[str, Dict[str, Any]] = {}
        self._claims_cache: Dict[str, Dict[str, Any]] = {}
        self._fitness_data_cache: Dict[str, List[Dict[str, Any]]] = {}
        self._audit_logs_cache: List[Dict[str, Any]] = []
        self._is_initialized = False

    def initialize(self) -> bool:
        """
        Initialize state from database

        Returns:
            True if initialization successful, False otherwise
        """
        try:
            logger.info("Initializing state manager from database")

            # Load policies
            policies = self.db.query(PolicyModel).all()
            for policy in policies:
                self._policies_cache[policy.id] = self._policy_to_dict(policy)

            # Load claims
            claims = self.db.query(ClaimModel).all()
            for claim in claims:
                self._claims_cache[claim.id] = self._claim_to_dict(claim)

            # Load fitness data
            fitness_data = self.db.query(FitnessDataModel).all()
            for data in fitness_data:
                user_id = data.user_id
                if user_id not in self._fitness_data_cache:
                    self._fitness_data_cache[user_id] = []
                self._fitness_data_cache[user_id].append(self._fitness_data_to_dict(data))

            # Load audit logs
            audit_logs = self.db.query(AuditLogModel).all()
            for log in audit_logs:
                self._audit_logs_cache.append(self._audit_log_to_dict(log))

            self._is_initialized = True
            logger.info(
                f"State manager initialized: {len(self._policies_cache)} policies, "
                f"{len(self._claims_cache)} claims, {len(self._fitness_data_cache)} users"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to initialize state manager: {e}")
            return False

    def is_initialized(self) -> bool:
        """
        Check if state manager is initialized

        Returns:
            True if initialized, False otherwise
        """
        return self._is_initialized

    # Policy Management

    def create_policy(
        self,
        policy_id: str,
        holder_id: str,
        coverage_amount: Decimal,
        premium: Decimal,
        discount_percentage: float = 0.0,
    ) -> Tuple[bool, str]:
        """
        Create a new policy

        Args:
            policy_id: Unique policy ID
            holder_id: ID of policy holder
            coverage_amount: Maximum coverage amount
            premium: Monthly premium
            discount_percentage: Applied discount percentage

        Returns:
            Tuple of (success, message)
        """
        try:
            # Check if policy already exists
            if policy_id in self._policies_cache:
                return False, f"Policy {policy_id} already exists"

            # Create policy in cache
            policy_data = {
                "id": policy_id,
                "holder_id": holder_id,
                "coverage_amount": float(coverage_amount),
                "claimed_amount": 0.0,
                "premium": float(premium),
                "discount_percentage": discount_percentage,
                "status": PolicyStatus.ACTIVE.value,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
            }
            self._policies_cache[policy_id] = policy_data

            # Persist to database
            try:
                policy_model = PolicyModel(
                    id=policy_id,
                    holder_id=holder_id,
                    coverage_amount=Decimal(str(coverage_amount)),
                    claimed_amount=Decimal("0"),
                    premium=Decimal(str(premium)),
                    discount_percentage=float(discount_percentage),
                    status=PolicyStatus.ACTIVE.value,
                )
                self.db.add(policy_model)
                self.db.flush()  # Flush to catch constraint errors
                self.db.commit()
            except Exception as db_error:
                self.db.rollback()
                logger.error(f"Database error creating policy: {db_error}")
                # Still return success if cache was updated, as this is the primary store
                logger.warning(f"Policy {policy_id} created in cache but database persistence failed: {db_error}")
                return True, f"Policy {policy_id} created successfully (cache only)"

            # Log audit
            self._log_audit(
                actor="system",
                action="CREATE_POLICY",
                entity_type="Policy",
                entity_id=policy_id,
                old_value=None,
                new_value=policy_data,
            )

            logger.info(f"Policy {policy_id} created for holder {holder_id}")
            return True, f"Policy {policy_id} created successfully"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create policy: {e}", exc_info=True)
            return False, f"Failed to create policy: {str(e)}"

    def get_policy(self, policy_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a policy by ID

        Args:
            policy_id: Policy ID

        Returns:
            Policy data if found, None otherwise
        """
        return self._policies_cache.get(policy_id)

    def get_policies_by_holder(self, holder_id: str) -> List[Dict[str, Any]]:
        """
        Get all policies for a holder

        Args:
            holder_id: Holder ID

        Returns:
            List of policies
        """
        return [
            policy
            for policy in self._policies_cache.values()
            if policy["holder_id"] == holder_id
        ]

    def get_all_policies(self) -> List[Dict[str, Any]]:
        """
        Get all policies

        Returns:
            List of all policies
        """
        return list(self._policies_cache.values())

    def delete_policy(self, policy_id: str) -> Tuple[bool, str]:
        """
        Delete a policy

        Args:
            policy_id: Policy ID to delete

        Returns:
            Tuple of (success, message)
        """
        try:
            # Check if policy exists
            if policy_id not in self._policies_cache:
                return False, f"Policy {policy_id} not found"

            # Get policy data before deletion for audit logging
            policy_data = self._policies_cache[policy_id]

            # Delete from cache
            del self._policies_cache[policy_id]

            # Delete from database
            try:
                policy_model = self.db.query(PolicyModel).filter(PolicyModel.id == policy_id).first()
                if policy_model:
                    self.db.delete(policy_model)
                    self.db.commit()
            except Exception as db_error:
                self.db.rollback()
                logger.warning(f"Failed to delete policy from database: {db_error}")
                # Continue anyway since cache deletion succeeded

            # Log audit
            self._log_audit(
                actor="system",
                action="DELETE_POLICY",
                entity_type="Policy",
                entity_id=policy_id,
                old_value=policy_data,
                new_value=None,
            )

            logger.info(f"Policy {policy_id} deleted successfully")
            return True, f"Policy {policy_id} deleted successfully"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete policy: {e}")
            return False, f"Failed to delete policy: {str(e)}"

    def update_policy_status(
        self, policy_id: str, status: str
    ) -> Tuple[bool, str]:
        """
        Update policy status

        Args:
            policy_id: Policy ID
            status: New status

        Returns:
            Tuple of (success, message)
        """
        try:
            policy = self._policies_cache.get(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            old_value = policy.copy()
            policy["status"] = status
            policy["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            policy_model = self.db.query(PolicyModel).filter_by(id=policy_id).first()
            if policy_model:
                policy_model.status = status
                policy_model.updated_at = datetime.utcnow()
                self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action=f"UPDATE_POLICY_STATUS",
                entity_type="Policy",
                entity_id=policy_id,
                old_value=old_value,
                new_value=policy,
            )

            logger.info(f"Policy {policy_id} status updated to {status}")
            return True, f"Policy {policy_id} status updated to {status}"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update policy status: {e}")
            return False, f"Failed to update policy status: {str(e)}"

    def update_policy_discount(
        self, policy_id: str, discount_percentage: float
    ) -> Tuple[bool, str]:
        """
        Update policy discount percentage

        Args:
            policy_id: Policy ID
            discount_percentage: New discount percentage

        Returns:
            Tuple of (success, message)
        """
        try:
            policy = self._policies_cache.get(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            old_value = policy.copy()
            policy["discount_percentage"] = discount_percentage
            policy["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            policy_model = self.db.query(PolicyModel).filter_by(id=policy_id).first()
            if policy_model:
                policy_model.discount_percentage = discount_percentage
                policy_model.updated_at = datetime.utcnow()
                self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action="UPDATE_POLICY_DISCOUNT",
                entity_type="Policy",
                entity_id=policy_id,
                old_value=old_value,
                new_value=policy,
            )

            logger.info(f"Policy {policy_id} discount updated to {discount_percentage}%")
            return True, f"Policy {policy_id} discount updated"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update policy discount: {e}")
            return False, f"Failed to update policy discount: {str(e)}"

    def update_policy_claimed_amount(
        self, policy_id: str, claimed_amount
    ) -> Tuple[bool, str]:
        """
        Update policy claimed amount (deduct coverage)

        Args:
            policy_id: Policy ID
            claimed_amount: New claimed amount

        Returns:
            Tuple of (success, message)
        """
        try:
            from decimal import Decimal
            
            policy = self._policies_cache.get(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            old_value = policy.copy()
            policy["claimed_amount"] = float(claimed_amount)
            policy["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            policy_model = self.db.query(PolicyModel).filter_by(id=policy_id).first()
            if policy_model:
                policy_model.claimed_amount = Decimal(str(claimed_amount))
                policy_model.updated_at = datetime.utcnow()
                self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action="UPDATE_POLICY_CLAIMED_AMOUNT",
                entity_type="Policy",
                entity_id=policy_id,
                old_value=old_value,
                new_value=policy,
            )

            logger.info(f"Policy {policy_id} claimed amount updated to ₹{claimed_amount}")
            return True, f"Policy {policy_id} claimed amount updated"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update policy claimed amount: {e}")
            return False, f"Failed to update policy claimed amount: {str(e)}"

    # Claim Management

    def create_claim(
        self,
        claim_id: str,
        policy_id: str,
        amount: Decimal,
        description: str,
        fraud_risk_score: float = 0.0,
    ) -> Tuple[bool, str]:
        """
        Create a new claim

        Args:
            claim_id: Unique claim ID
            policy_id: Associated policy ID
            amount: Claim amount
            description: Claim description
            fraud_risk_score: Fraud detection score

        Returns:
            Tuple of (success, message)
        """
        try:
            # Check if claim already exists
            if claim_id in self._claims_cache:
                return False, f"Claim {claim_id} already exists"

            # Create claim in cache
            claim_data = {
                "id": claim_id,
                "policy_id": policy_id,
                "amount": float(amount),
                "description": description,
                "status": ClaimStatus.PENDING.value,
                "fraud_risk_score": fraud_risk_score,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "paid_at": None,
            }
            self._claims_cache[claim_id] = claim_data

            # Persist to database
            claim_model = ClaimModel(
                id=claim_id,
                policy_id=policy_id,
                amount=amount,
                description=description,
                status=ClaimStatus.PENDING.value,
                fraud_risk_score=fraud_risk_score,
            )
            self.db.add(claim_model)
            self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action="CREATE_CLAIM",
                entity_type="Claim",
                entity_id=claim_id,
                old_value=None,
                new_value=claim_data,
            )

            logger.info(f"Claim {claim_id} created for policy {policy_id}")
            return True, f"Claim {claim_id} created successfully"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create claim: {e}")
            return False, f"Failed to create claim: {str(e)}"

    def get_claim(self, claim_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a claim by ID

        Args:
            claim_id: Claim ID

        Returns:
            Claim data if found, None otherwise
        """
        return self._claims_cache.get(claim_id)

    def get_claims_by_policy(self, policy_id: str) -> List[Dict[str, Any]]:
        """
        Get all claims for a policy

        Args:
            policy_id: Policy ID

        Returns:
            List of claims
        """
        return [
            claim
            for claim in self._claims_cache.values()
            if claim["policy_id"] == policy_id
        ]

    def get_all_claims(self) -> List[Dict[str, Any]]:
        """
        Get all claims

        Returns:
            List of all claims
        """
        return list(self._claims_cache.values())

    def update_claim_status(self, claim_id: str, status: str) -> Tuple[bool, str]:
        """
        Update claim status

        Args:
            claim_id: Claim ID
            status: New status

        Returns:
            Tuple of (success, message)
        """
        try:
            claim = self._claims_cache.get(claim_id)
            if not claim:
                return False, f"Claim {claim_id} not found"

            old_value = claim.copy()
            claim["status"] = status
            claim["updated_at"] = datetime.utcnow().isoformat()

            # Update paid_at if status is PAID
            if status == ClaimStatus.PAID.value:
                claim["paid_at"] = datetime.utcnow().isoformat()

            # Update in database
            claim_model = self.db.query(ClaimModel).filter_by(id=claim_id).first()
            if claim_model:
                claim_model.status = status
                claim_model.updated_at = datetime.utcnow()
                if status == ClaimStatus.PAID.value:
                    claim_model.paid_at = datetime.utcnow()
                self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action="UPDATE_CLAIM_STATUS",
                entity_type="Claim",
                entity_id=claim_id,
                old_value=old_value,
                new_value=claim,
            )

            logger.info(f"Claim {claim_id} status updated to {status}")
            return True, f"Claim {claim_id} status updated to {status}"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update claim status: {e}")
            return False, f"Failed to update claim status: {str(e)}"

    def update_claim_fraud_score(
        self, claim_id: str, fraud_risk_score: float
    ) -> Tuple[bool, str]:
        """
        Update claim fraud risk score

        Args:
            claim_id: Claim ID
            fraud_risk_score: New fraud risk score

        Returns:
            Tuple of (success, message)
        """
        try:
            claim = self._claims_cache.get(claim_id)
            if not claim:
                return False, f"Claim {claim_id} not found"

            old_value = claim.copy()
            claim["fraud_risk_score"] = fraud_risk_score
            claim["updated_at"] = datetime.utcnow().isoformat()

            # Update in database
            claim_model = self.db.query(ClaimModel).filter_by(id=claim_id).first()
            if claim_model:
                claim_model.fraud_risk_score = fraud_risk_score
                claim_model.updated_at = datetime.utcnow()
                self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action="UPDATE_CLAIM_FRAUD_SCORE",
                entity_type="Claim",
                entity_id=claim_id,
                old_value=old_value,
                new_value=claim,
            )

            logger.info(f"Claim {claim_id} fraud score updated to {fraud_risk_score}")
            return True, f"Claim {claim_id} fraud score updated"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update claim fraud score: {e}")
            return False, f"Failed to update claim fraud score: {str(e)}"

    def delete_claim(self, claim_id: str) -> Tuple[bool, str]:
        """
        Delete a claim (only PENDING claims can be deleted)

        Args:
            claim_id: Claim ID

        Returns:
            Tuple of (success, message)
        """
        try:
            claim = self._claims_cache.get(claim_id)
            if not claim:
                return False, f"Claim {claim_id} not found"

            # Only allow deletion of PENDING claims
            if claim["status"] != ClaimStatus.PENDING.value:
                return False, f"Cannot delete claim with status {claim['status']}"

            old_value = claim.copy()

            # Delete from cache
            del self._claims_cache[claim_id]

            # Delete from database
            claim_model = self.db.query(ClaimModel).filter_by(id=claim_id).first()
            if claim_model:
                self.db.delete(claim_model)
                self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action="DELETE_CLAIM",
                entity_type="Claim",
                entity_id=claim_id,
                old_value=old_value,
                new_value=None,
            )

            logger.info(f"Claim {claim_id} deleted successfully")
            return True, f"Claim {claim_id} deleted successfully"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete claim: {e}")
            return False, f"Failed to delete claim: {str(e)}"

    # Fitness Data Management

    def add_fitness_data(
        self,
        fitness_id: str,
        user_id: str,
        steps: int,
        heart_rate: int,
        sleep_hours: float,
    ) -> Tuple[bool, str]:
        """
        Add fitness data for a user

        Args:
            fitness_id: Unique fitness data ID
            user_id: User ID
            steps: Daily steps
            heart_rate: Average heart rate
            sleep_hours: Sleep duration

        Returns:
            Tuple of (success, message)
        """
        try:
            # Create fitness data in cache
            fitness_data = {
                "id": fitness_id,
                "user_id": user_id,
                "steps": steps,
                "heart_rate": heart_rate,
                "sleep_hours": sleep_hours,
                "timestamp": datetime.utcnow().isoformat(),
            }

            if user_id not in self._fitness_data_cache:
                self._fitness_data_cache[user_id] = []

            self._fitness_data_cache[user_id].append(fitness_data)

            # Persist to database
            fitness_model = FitnessDataModel(
                id=fitness_id,
                user_id=user_id,
                steps=steps,
                heart_rate=heart_rate,
                sleep_hours=sleep_hours,
            )
            self.db.add(fitness_model)
            self.db.commit()

            # Log audit
            self._log_audit(
                actor="system",
                action="ADD_FITNESS_DATA",
                entity_type="FitnessData",
                entity_id=fitness_id,
                old_value=None,
                new_value=fitness_data,
            )

            logger.info(f"Fitness data {fitness_id} added for user {user_id}")
            return True, f"Fitness data {fitness_id} added successfully"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to add fitness data: {e}")
            return False, f"Failed to add fitness data: {str(e)}"

    def get_fitness_data_by_user(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all fitness data for a user

        Args:
            user_id: User ID

        Returns:
            List of fitness data
        """
        # Query database directly to ensure we get the latest data
        try:
            fitness_data_models = (
                self.db.query(FitnessDataModel)
                .filter(FitnessDataModel.user_id == user_id)
                .order_by(FitnessDataModel.timestamp.desc())
                .all()
            )
            
            return [self._fitness_data_to_dict(data) for data in fitness_data_models]
        except Exception as e:
            logger.error(f"Failed to query fitness data from database: {e}")
            # Fallback to cache if database query fails
            return self._fitness_data_cache.get(user_id, [])

    def get_recent_fitness_data(
        self, user_id: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Get recent fitness data for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            List of recent fitness data
        """
        from datetime import timedelta

        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Query database directly instead of relying on cache
        # This ensures we get the latest data even with new StateManager instances
        try:
            fitness_data_models = (
                self.db.query(FitnessDataModel)
                .filter(FitnessDataModel.user_id == user_id)
                .filter(FitnessDataModel.timestamp >= cutoff_date)
                .order_by(FitnessDataModel.timestamp.desc())
                .all()
            )
            
            result = [self._fitness_data_to_dict(data) for data in fitness_data_models]
            logger.info(f"Retrieved {len(result)} recent fitness records for user {user_id} from database")
            return result
        except Exception as e:
            logger.error(f"Failed to query recent fitness data from database: {e}")
            # Fallback to cache if database query fails
            fitness_data = self.get_fitness_data_by_user(user_id)
            return [
                data
                for data in fitness_data
                if datetime.fromisoformat(data["timestamp"]) >= cutoff_date
            ]

    # Audit Logging

    def _log_audit(
        self,
        actor: str,
        action: str,
        entity_type: str,
        entity_id: str,
        old_value: Optional[Dict[str, Any]] = None,
        new_value: Optional[Dict[str, Any]] = None,
        details: Optional[str] = None,
    ) -> bool:
        """
        Log an audit entry

        Args:
            actor: User who performed the action
            action: Action performed
            entity_type: Type of entity affected
            entity_id: ID of entity affected
            old_value: Previous state
            new_value: New state
            details: Additional details

        Returns:
            True if logged successfully, False otherwise
        """
        try:
            import uuid

            audit_id = str(uuid.uuid4())
            audit_data = {
                "id": audit_id,
                "timestamp": datetime.utcnow().isoformat(),
                "actor": actor,
                "action": action,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "old_value": old_value,
                "new_value": new_value,
                "details": details,
            }

            self._audit_logs_cache.append(audit_data)

            # Persist to database
            audit_model = AuditLogModel(
                id=audit_id,
                actor=actor,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                old_value=json.dumps(old_value) if old_value else None,
                new_value=json.dumps(new_value) if new_value else None,
                details=details,
            )
            self.db.add(audit_model)
            try:
                self.db.commit()
            except Exception as commit_error:
                self.db.rollback()
                logger.warning(f"Failed to persist audit log to database: {commit_error}")
                # Don't fail the operation if audit logging fails

            return True

        except Exception as e:
            logger.error(f"Failed to log audit entry: {e}")
            self.db.rollback()
            return False

    def get_audit_logs(
        self, entity_type: Optional[str] = None, entity_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get audit logs

        Args:
            entity_type: Filter by entity type (optional)
            entity_id: Filter by entity ID (optional)

        Returns:
            List of audit logs
        """
        logs = self._audit_logs_cache

        if entity_type:
            logs = [log for log in logs if log["entity_type"] == entity_type]

        if entity_id:
            logs = [log for log in logs if log["entity_id"] == entity_id]

        return logs

    # Wellness Points Redemption

    def get_redeemed_points(self, user_id: str) -> int:
        """
        Get total redeemed points for user

        Args:
            user_id: User ID

        Returns:
            Total redeemed points
        """
        try:
            # Store redeemed points in a simple JSON file for now
            import os
            import json
            import tempfile
            
            redemption_file = os.path.join(tempfile.gettempdir(), "wellness_redemptions.json")
            
            if os.path.exists(redemption_file):
                with open(redemption_file, 'r') as f:
                    data = json.load(f)
                    redeemed = data.get(user_id, 0)
                    # Ensure it's never negative
                    return max(0, int(redeemed))
            return 0
        except Exception as e:
            logger.warning(f"Could not get redeemed points for user {user_id}: {e}")
            return 0

    def set_redeemed_points(self, user_id: str, redeemed_points: int) -> bool:
        """
        Set redeemed points for user

        Args:
            user_id: User ID
            redeemed_points: Total redeemed points

        Returns:
            True if successful, False otherwise
        """
        try:
            import os
            import json
            import tempfile
            
            redemption_file = os.path.join(tempfile.gettempdir(), "wellness_redemptions.json")
            
            # Load existing data
            data = {}
            if os.path.exists(redemption_file):
                with open(redemption_file, 'r') as f:
                    data = json.load(f)
            
            # Update with new value
            data[user_id] = redeemed_points
            
            # Save back to file
            with open(redemption_file, 'w') as f:
                json.dump(data, f)
            
            logger.info(f"Set redeemed points for user {user_id}: {redeemed_points}")
            return True
        except Exception as e:
            logger.error(f"Failed to set redeemed points for user {user_id}: {e}")
            return False

    # Document Management

    def create_document(
        self,
        document_id: str,
        claim_id: str,
        original_filename: str,
        file_size: int,
        mime_type: str,
        storage_path: str,
        file_hash: str,
        uploaded_by: str,
    ) -> Tuple[bool, str]:
        """
        Create a new document record

        Args:
            document_id: Unique document ID
            claim_id: Associated claim ID
            original_filename: Original filename
            file_size: File size in bytes
            mime_type: MIME type
            storage_path: Path where file is stored
            file_hash: SHA-256 hash of file
            uploaded_by: User address who uploaded

        Returns:
            Tuple of (success, message)
        """
        try:
            from database.models import Document as DocumentModel
            
            # Create document in database
            document_model = DocumentModel(
                id=document_id,
                claim_id=claim_id,
                original_filename=original_filename,
                file_size=file_size,
                mime_type=mime_type,
                storage_path=storage_path,
                file_hash=file_hash,
                verification_status="PENDING",
                uploaded_by=uploaded_by,
            )
            self.db.add(document_model)
            self.db.commit()

            # Log audit
            document_data = {
                "id": document_id,
                "claim_id": claim_id,
                "original_filename": original_filename,
                "file_size": file_size,
                "mime_type": mime_type,
                "storage_path": storage_path,
                "file_hash": file_hash,
                "verification_status": "PENDING",
                "uploaded_by": uploaded_by,
                "uploaded_at": datetime.utcnow().isoformat(),
            }
            self._log_audit(
                actor=uploaded_by,
                action="CREATE_DOCUMENT",
                entity_type="Document",
                entity_id=document_id,
                old_value=None,
                new_value=document_data,
            )

            logger.info(f"Document {document_id} created for claim {claim_id}")
            return True, f"Document {document_id} created successfully"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create document: {e}")
            return False, f"Failed to create document: {str(e)}"

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a document by ID

        Args:
            document_id: Document ID

        Returns:
            Document data if found, None otherwise
        """
        try:
            from database.models import Document as DocumentModel
            
            document_model = self.db.query(DocumentModel).filter_by(id=document_id).first()
            if document_model:
                return self._document_to_dict(document_model)
            return None
        except Exception as e:
            logger.error(f"Failed to get document: {e}")
            return None

    def get_documents_by_claim(self, claim_id: str) -> List[Dict[str, Any]]:
        """
        Get all documents for a claim

        Args:
            claim_id: Claim ID

        Returns:
            List of documents
        """
        try:
            from database.models import Document as DocumentModel
            
            documents = self.db.query(DocumentModel).filter_by(claim_id=claim_id).all()
            return [self._document_to_dict(doc) for doc in documents]
        except Exception as e:
            logger.error(f"Failed to get documents for claim: {e}")
            return []

    def update_document_verification_status(
        self, document_id: str, verification_status: str, verification_result: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, str]:
        """
        Update document verification status

        Args:
            document_id: Document ID
            verification_status: New verification status (PENDING, VERIFIED, FAILED)
            verification_result: Verification result details

        Returns:
            Tuple of (success, message)
        """
        try:
            from database.models import Document as DocumentModel
            
            document_model = self.db.query(DocumentModel).filter_by(id=document_id).first()
            if not document_model:
                return False, f"Document {document_id} not found"

            old_value = self._document_to_dict(document_model)
            
            document_model.verification_status = verification_status
            if verification_result:
                document_model.verification_result = json.dumps(verification_result)
            if verification_status == "VERIFIED":
                document_model.verified_at = datetime.utcnow()
            
            self.db.commit()

            new_value = self._document_to_dict(document_model)
            
            # Log audit
            self._log_audit(
                actor="system",
                action="UPDATE_DOCUMENT_VERIFICATION_STATUS",
                entity_type="Document",
                entity_id=document_id,
                old_value=old_value,
                new_value=new_value,
            )

            logger.info(f"Document {document_id} verification status updated to {verification_status}")
            return True, f"Document {document_id} verification status updated"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update document verification status: {e}")
            return False, f"Failed to update document verification status: {str(e)}"

    def store_verification_result(
        self, document_id: str, verification_result: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        Store verification result for a document

        Args:
            document_id: Document ID
            verification_result: Verification result details

        Returns:
            Tuple of (success, message)
        """
        try:
            from database.models import Document as DocumentModel
            
            document_model = self.db.query(DocumentModel).filter_by(id=document_id).first()
            if not document_model:
                return False, f"Document {document_id} not found"

            document_model.verification_result = json.dumps(verification_result)
            self.db.commit()

            logger.info(f"Verification result stored for document {document_id}")
            return True, f"Verification result stored successfully"

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to store verification result: {e}")
            return False, f"Failed to store verification result: {str(e)}"

    @staticmethod
    def _document_to_dict(document) -> Dict[str, Any]:
        """Convert document model to dictionary"""
        return {
            "id": document.id,
            "claim_id": document.claim_id,
            "original_filename": document.original_filename,
            "file_size": document.file_size,
            "mime_type": document.mime_type,
            "storage_path": document.storage_path,
            "file_hash": document.file_hash,
            "verification_status": document.verification_status,
            "verification_result": json.loads(document.verification_result) if document.verification_result else None,
            "uploaded_by": document.uploaded_by,
            "uploaded_at": document.uploaded_at.isoformat(),
            "verified_at": document.verified_at.isoformat() if document.verified_at else None,
            "created_at": document.created_at.isoformat(),
            "updated_at": document.updated_at.isoformat(),
        }

    # Helper Methods

    @staticmethod
    def _policy_to_dict(policy: PolicyModel) -> Dict[str, Any]:
        """Convert policy model to dictionary"""
        return {
            "id": policy.id,
            "holder_id": policy.holder_id,
            "coverage_amount": float(policy.coverage_amount),
            "claimed_amount": float(policy.claimed_amount) if hasattr(policy, 'claimed_amount') else 0.0,
            "premium": float(policy.premium),
            "discount_percentage": policy.discount_percentage,
            "status": policy.status,
            "created_at": policy.created_at.isoformat(),
            "updated_at": policy.updated_at.isoformat(),
        }

    @staticmethod
    def _claim_to_dict(claim: ClaimModel) -> Dict[str, Any]:
        """Convert claim model to dictionary"""
        return {
            "id": claim.id,
            "policy_id": claim.policy_id,
            "amount": float(claim.amount),
            "description": claim.description,
            "status": claim.status,
            "fraud_risk_score": claim.fraud_risk_score,
            "created_at": claim.created_at.isoformat(),
            "updated_at": claim.updated_at.isoformat(),
            "paid_at": claim.paid_at.isoformat() if claim.paid_at else None,
        }

    @staticmethod
    def _fitness_data_to_dict(data: FitnessDataModel) -> Dict[str, Any]:
        """Convert fitness data model to dictionary"""
        return {
            "id": data.id,
            "user_id": data.user_id,
            "steps": data.steps,
            "heart_rate": data.heart_rate,
            "sleep_hours": data.sleep_hours,
            "timestamp": data.timestamp.isoformat(),
        }

    @staticmethod
    def _audit_log_to_dict(log: AuditLogModel) -> Dict[str, Any]:
        """Convert audit log model to dictionary"""
        return {
            "id": log.id,
            "timestamp": log.timestamp.isoformat(),
            "actor": log.actor,
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "old_value": json.loads(log.old_value) if log.old_value else None,
            "new_value": json.loads(log.new_value) if log.new_value else None,
            "details": log.details,
        }

    def get_state_snapshot(self) -> Dict[str, Any]:
        """
        Get a snapshot of the current state

        Returns:
            Dictionary containing current state
        """
        return {
            "policies": self.get_all_policies(),
            "claims": self.get_all_claims(),
            "fitness_data": self._fitness_data_cache,
            "audit_logs": self._audit_logs_cache,
            "timestamp": datetime.utcnow().isoformat(),
        }
