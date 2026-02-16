"""Audit logging service"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime

from core.state_manager import StateManager

logger = logging.getLogger("healthchain")


class AuditLogger:
    """Manages audit logging for all state changes"""

    def __init__(self, state_manager: StateManager):
        """
        Initialize audit logger

        Args:
            state_manager: State manager instance
        """
        self.state_manager = state_manager

    def log_policy_creation(
        self, actor: str, policy_id: str, policy_data: Dict[str, Any]
    ) -> bool:
        """
        Log policy creation

        Args:
            actor: User who created the policy
            policy_id: Policy ID
            policy_data: Policy data

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="CREATE_POLICY",
            entity_type="Policy",
            entity_id=policy_id,
            old_value=None,
            new_value=policy_data,
            details=f"Policy created for holder {policy_data.get('holder_id')}",
        )

    def log_policy_status_change(
        self,
        actor: str,
        policy_id: str,
        old_status: str,
        new_status: str,
    ) -> bool:
        """
        Log policy status change

        Args:
            actor: User who changed the status
            policy_id: Policy ID
            old_status: Previous status
            new_status: New status

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="UPDATE_POLICY_STATUS",
            entity_type="Policy",
            entity_id=policy_id,
            old_value={"status": old_status},
            new_value={"status": new_status},
            details=f"Policy status changed from {old_status} to {new_status}",
        )

    def log_policy_discount_change(
        self,
        actor: str,
        policy_id: str,
        old_discount: float,
        new_discount: float,
    ) -> bool:
        """
        Log policy discount change

        Args:
            actor: User who changed the discount
            policy_id: Policy ID
            old_discount: Previous discount
            new_discount: New discount

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="UPDATE_POLICY_DISCOUNT",
            entity_type="Policy",
            entity_id=policy_id,
            old_value={"discount_percentage": old_discount},
            new_value={"discount_percentage": new_discount},
            details=f"Policy discount changed from {old_discount}% to {new_discount}%",
        )

    def log_claim_creation(
        self, actor: str, claim_id: str, claim_data: Dict[str, Any]
    ) -> bool:
        """
        Log claim creation

        Args:
            actor: User who created the claim
            claim_id: Claim ID
            claim_data: Claim data

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="CREATE_CLAIM",
            entity_type="Claim",
            entity_id=claim_id,
            old_value=None,
            new_value=claim_data,
            details=f"Claim created for policy {claim_data.get('policy_id')}",
        )

    def log_claim_status_change(
        self,
        actor: str,
        claim_id: str,
        old_status: str,
        new_status: str,
    ) -> bool:
        """
        Log claim status change

        Args:
            actor: User who changed the status
            claim_id: Claim ID
            old_status: Previous status
            new_status: New status

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="UPDATE_CLAIM_STATUS",
            entity_type="Claim",
            entity_id=claim_id,
            old_value={"status": old_status},
            new_value={"status": new_status},
            details=f"Claim status changed from {old_status} to {new_status}",
        )

    def log_claim_fraud_score_change(
        self,
        actor: str,
        claim_id: str,
        old_score: float,
        new_score: float,
    ) -> bool:
        """
        Log claim fraud score change

        Args:
            actor: User who changed the score
            claim_id: Claim ID
            old_score: Previous score
            new_score: New score

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="UPDATE_CLAIM_FRAUD_SCORE",
            entity_type="Claim",
            entity_id=claim_id,
            old_value={"fraud_risk_score": old_score},
            new_value={"fraud_risk_score": new_score},
            details=f"Claim fraud score changed from {old_score} to {new_score}",
        )

    def log_fitness_data_addition(
        self, actor: str, fitness_id: str, fitness_data: Dict[str, Any]
    ) -> bool:
        """
        Log fitness data addition

        Args:
            actor: User who added the data
            fitness_id: Fitness data ID
            fitness_data: Fitness data

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="ADD_FITNESS_DATA",
            entity_type="FitnessData",
            entity_id=fitness_id,
            old_value=None,
            new_value=fitness_data,
            details=f"Fitness data added for user {fitness_data.get('user_id')}",
        )

    def log_transaction(
        self,
        actor: str,
        transaction_id: str,
        action: str,
        data: Dict[str, Any],
    ) -> bool:
        """
        Log transaction

        Args:
            actor: User who submitted the transaction
            transaction_id: Transaction ID
            action: Transaction action
            data: Transaction data

        Returns:
            True if logged successfully, False otherwise
        """
        return self.state_manager._log_audit(
            actor=actor,
            action="SUBMIT_TRANSACTION",
            entity_type="Transaction",
            entity_id=transaction_id,
            old_value=None,
            new_value={"action": action, "data": data},
            details=f"Transaction submitted with action {action}",
        )

    def get_audit_logs(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        actor: Optional[str] = None,
        action: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get audit logs with optional filtering

        Args:
            entity_type: Filter by entity type (optional)
            entity_id: Filter by entity ID (optional)
            actor: Filter by actor (optional)
            action: Filter by action (optional)

        Returns:
            List of audit logs
        """
        logs = self.state_manager.get_audit_logs(entity_type, entity_id)

        if actor:
            logs = [log for log in logs if log["actor"] == actor]

        if action:
            logs = [log for log in logs if log["action"] == action]

        return logs

    def get_entity_history(self, entity_type: str, entity_id: str) -> List[Dict[str, Any]]:
        """
        Get complete history of an entity

        Args:
            entity_type: Type of entity
            entity_id: Entity ID

        Returns:
            List of audit logs for the entity
        """
        return self.state_manager.get_audit_logs(entity_type, entity_id)

    def get_actor_activity(self, actor: str) -> List[Dict[str, Any]]:
        """
        Get all activity by an actor

        Args:
            actor: Actor ID

        Returns:
            List of audit logs for the actor
        """
        all_logs = self.state_manager._audit_logs_cache
        return [log for log in all_logs if log["actor"] == actor]

    def get_recent_activity(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get recent activity

        Args:
            hours: Number of hours to look back

        Returns:
            List of recent audit logs
        """
        from datetime import timedelta

        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        all_logs = self.state_manager._audit_logs_cache

        return [
            log
            for log in all_logs
            if datetime.fromisoformat(log["timestamp"]) >= cutoff_time
        ]

    def get_audit_summary(self) -> Dict[str, Any]:
        """
        Get audit summary statistics

        Returns:
            Dictionary with audit statistics
        """
        all_logs = self.state_manager._audit_logs_cache

        actions = {}
        actors = {}
        entity_types = {}

        for log in all_logs:
            action = log["action"]
            actor = log["actor"]
            entity_type = log["entity_type"]

            actions[action] = actions.get(action, 0) + 1
            actors[actor] = actors.get(actor, 0) + 1
            entity_types[entity_type] = entity_types.get(entity_type, 0) + 1

        return {
            "total_logs": len(all_logs),
            "actions": actions,
            "actors": actors,
            "entity_types": entity_types,
            "first_log_timestamp": all_logs[0]["timestamp"] if all_logs else None,
            "last_log_timestamp": all_logs[-1]["timestamp"] if all_logs else None,
        }

    def verify_audit_trail_integrity(self) -> Tuple[bool, str]:
        """
        Verify audit trail integrity

        Returns:
            Tuple of (is_valid, message)
        """
        try:
            all_logs = self.state_manager._audit_logs_cache

            if not all_logs:
                return True, "Audit trail is empty"

            # Check that logs are in chronological order
            for i in range(1, len(all_logs)):
                prev_timestamp = datetime.fromisoformat(all_logs[i - 1]["timestamp"])
                curr_timestamp = datetime.fromisoformat(all_logs[i]["timestamp"])

                if curr_timestamp < prev_timestamp:
                    return False, f"Audit trail is not in chronological order at index {i}"

            logger.info("Audit trail integrity verified")
            return True, "Audit trail integrity verified"

        except Exception as e:
            logger.error(f"Failed to verify audit trail integrity: {e}")
            return False, f"Failed to verify audit trail: {str(e)}"
