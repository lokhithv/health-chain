"""Fraud detection service"""

import logging
from typing import Dict, Any, Tuple, Optional
from datetime import datetime, timedelta
from decimal import Decimal

from core.state_manager import StateManager
from models.enums import ClaimStatus

logger = logging.getLogger("healthchain")


class FraudDetector:
    """Detects fraudulent claims and calculates fraud risk scores"""

    def __init__(self, state_manager: StateManager):
        """
        Initialize fraud detector

        Args:
            state_manager: State manager instance
        """
        self.state_manager = state_manager

    def detect_fraud(
        self, claim_id: str, policy_id: str
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Detect fraud for a claim using multi-factor analysis

        Args:
            claim_id: Claim ID
            policy_id: Policy ID

        Returns:
            Tuple of (fraud_risk_score, details)
        """
        try:
            # Get claim and policy
            claim = self.state_manager.get_claim(claim_id)
            policy = self.state_manager.get_policy(policy_id)

            if not claim or not policy:
                return 0.0, {"error": "Claim or policy not found"}

            # Get claim history
            claim_history = self.state_manager.get_claims_by_policy(policy_id)

            risk_score = 0.0
            details = {
                "claim_amount": float(claim["amount"]),
                "coverage_amount": float(policy["coverage_amount"]),
                "risk_factors": {},
            }

            # 1. Check claim amount vs coverage (weighted 25%)
            amount_risk = self._check_claim_amount(claim, policy)
            risk_score += amount_risk * 0.25
            if amount_risk > 0:
                details["risk_factors"]["claim_amount_analysis"] = amount_risk * 0.25

            # 2. Check claim frequency (weighted 20%)
            frequency_risk = self._check_claim_frequency(policy_id)
            risk_score += frequency_risk * 0.20
            if frequency_risk > 0:
                details["risk_factors"]["claim_frequency"] = frequency_risk * 0.20

            # 3. Check claim patterns (weighted 20%)
            pattern_risk = self._check_claim_patterns(claim, claim_history)
            risk_score += pattern_risk * 0.20
            if pattern_risk > 0:
                details["risk_factors"]["suspicious_pattern"] = pattern_risk * 0.20

            # 4. Check claim timing (weighted 15%)
            timing_risk = self._check_claim_timing(claim)
            risk_score += timing_risk * 0.15
            if timing_risk > 0:
                details["risk_factors"]["unusual_timing"] = timing_risk * 0.15

            # 5. Check document verification status (weighted 20%)
            doc_risk = self._check_document_verification(claim)
            risk_score += doc_risk * 0.20
            if doc_risk > 0:
                details["risk_factors"]["document_verification"] = doc_risk * 0.20

            # Cap risk score at 1.0
            risk_score = min(risk_score, 1.0)
            details["total_risk_score"] = risk_score

            logger.info(f"Fraud detection for claim {claim_id}: risk score {risk_score:.2%}")
            return risk_score, details

        except Exception as e:
            logger.error(f"Failed to detect fraud for claim {claim_id}: {e}")
            return 0.0, {"error": str(e)}

    def _get_recent_claims(self, policy_id: str, days: int = 30) -> list:
        """
        Get recent claims for a policy

        Args:
            policy_id: Policy ID
            days: Number of days to look back

        Returns:
            List of recent claims
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        claims = self.state_manager.get_claims_by_policy(policy_id)

        return [
            claim
            for claim in claims
            if datetime.fromisoformat(claim["created_at"]) >= cutoff_date
        ]

    def _check_claim_amount(self, claim: Dict[str, Any], policy: Dict[str, Any]) -> float:
        """
        Check claim amount against coverage limits

        Args:
            claim: Current claim
            policy: Policy information

        Returns:
            Risk score (0-1)
        """
        risk_score = 0.0
        claim_amount = Decimal(str(claim["amount"]))
        coverage_amount = Decimal(str(policy["coverage_amount"]))

        # Exceeds coverage limit
        if claim_amount > coverage_amount:
            risk_score = 1.0
        # Claims 75-100% of coverage - moderate-high risk
        elif claim_amount > coverage_amount * Decimal("0.75"):
            risk_score = 0.75
        # Claims 60-75% of coverage - moderate risk
        elif claim_amount > coverage_amount * Decimal("0.60"):
            risk_score = 0.65
        # Claims 45-60% of coverage - moderate-low risk
        elif claim_amount > coverage_amount * Decimal("0.45"):
            risk_score = 0.50
        # Claims 30-45% of coverage - low-moderate risk
        elif claim_amount > coverage_amount * Decimal("0.30"):
            risk_score = 0.30
        # Claims 15-30% of coverage - low risk
        elif claim_amount > coverage_amount * Decimal("0.15"):
            risk_score = 0.15

        return risk_score

    def _check_claim_frequency(self, policy_id: str) -> float:
        """
        Check claim frequency patterns

        Args:
            policy_id: Policy ID

        Returns:
            Risk score (0-1)
        """
        risk_score = 0.0
        
        # Check 30-day frequency
        recent_claims_30 = self._get_recent_claims(policy_id, days=30)
        if len(recent_claims_30) > 8:
            risk_score = 1.0
        elif len(recent_claims_30) > 6:
            risk_score = 0.85
        elif len(recent_claims_30) >= 5:
            risk_score = 0.60
        elif len(recent_claims_30) >= 4:
            risk_score = 0.60
        elif len(recent_claims_30) >= 3:
            risk_score = 0.40
        elif len(recent_claims_30) >= 2:
            risk_score = 0.25

        return risk_score

    def _check_claim_patterns(
        self, claim: Dict[str, Any], claim_history: list
    ) -> float:
        """
        Check for suspicious claim patterns

        Args:
            claim: Current claim
            claim_history: Historical claims

        Returns:
            Risk score for patterns (0-1)
        """
        risk_score = 0.0
        claim_amount = Decimal(str(claim["amount"]))

        # Check for duplicate amounts
        duplicate_count = 0
        for historical_claim in claim_history:
            if historical_claim["id"] != claim["id"]:
                historical_amount = Decimal(str(historical_claim["amount"]))
                if claim_amount == historical_amount:
                    duplicate_count += 1

        if duplicate_count >= 3:
            risk_score = 0.85
        elif duplicate_count >= 2:
            risk_score = 0.65
        elif duplicate_count >= 1:
            risk_score = 0.40

        return risk_score

    def _check_document_verification(self, claim: Dict[str, Any]) -> float:
        """
        Check document verification status

        Args:
            claim: Claim to check

        Returns:
            Risk score (0-1)
        """
        risk_score = 0.0

        # If documents not verified, higher risk
        if claim.get("document_verified") == False:
            risk_score = 0.75
        elif claim.get("document_verified") == None:
            risk_score = 0.55

        return risk_score

    def _check_claim_timing(self, claim: Dict[str, Any]) -> float:
        """
        Check for unusual claim timing patterns

        Args:
            claim: Claim to check

        Returns:
            Risk score (0-1)
        """
        risk_score = 0.0

        try:
            claim_time = datetime.fromisoformat(claim["created_at"])
            hour = claim_time.hour
            day_of_week = claim_time.weekday()  # 0=Monday, 6=Sunday

            # Flag claims submitted at very unusual times (2 AM - 5 AM)
            if 2 <= hour <= 5:
                risk_score += 0.3

            # Flag claims submitted on weekends
            if day_of_week >= 5:  # Saturday or Sunday
                risk_score += 0.2

            # Flag claims submitted late at night (11 PM - 1 AM)
            if hour >= 23 or hour <= 1:
                risk_score += 0.15

            # Cap at 1.0
            risk_score = min(risk_score, 1.0)
        except Exception as e:
            logger.warning(f"Could not check claim timing: {e}")

        return risk_score

    def flag_fraudulent_claim(
        self, claim_id: str, reason: str
    ) -> Tuple[bool, str]:
        """
        Flag a claim as fraudulent

        Args:
            claim_id: Claim ID
            reason: Reason for flagging

        Returns:
            Tuple of (success, message)
        """
        try:
            claim = self.state_manager.get_claim(claim_id)
            if not claim:
                return False, f"Claim {claim_id} not found"

            # Update fraud risk score to maximum
            success, message = self.state_manager.update_claim_fraud_score(
                claim_id, 1.0
            )

            if success:
                logger.warning(f"Claim {claim_id} flagged as fraudulent: {reason}")
                return True, f"Claim {claim_id} flagged as fraudulent"
            else:
                return False, message

        except Exception as e:
            logger.error(f"Failed to flag claim {claim_id} as fraudulent: {e}")
            return False, f"Failed to flag claim: {str(e)}"

    def get_fraud_investigation_list(self) -> list:
        """
        Get list of claims requiring fraud investigation

        Returns:
            List of claims with high fraud risk
        """
        claims = self.state_manager.get_all_claims()

        # Filter claims with high fraud risk score
        investigation_list = [
            claim
            for claim in claims
            if claim["fraud_risk_score"] > 0.5
            and claim["status"] == ClaimStatus.PENDING.value
        ]

        return sorted(
            investigation_list,
            key=lambda c: c["fraud_risk_score"],
            reverse=True,
        )

    def get_fraud_statistics(self) -> Dict[str, Any]:
        """
        Get fraud detection statistics

        Returns:
            Dictionary with fraud statistics
        """
        claims = self.state_manager.get_all_claims()

        total_claims = len(claims)
        high_risk_claims = len([c for c in claims if c["fraud_risk_score"] > 0.7])
        medium_risk_claims = len([c for c in claims if 0.4 < c["fraud_risk_score"] <= 0.7])
        low_risk_claims = len([c for c in claims if 0 < c["fraud_risk_score"] <= 0.4])
        no_risk_claims = len([c for c in claims if c["fraud_risk_score"] == 0])

        return {
            "total_claims": total_claims,
            "high_risk_claims": high_risk_claims,
            "medium_risk_claims": medium_risk_claims,
            "low_risk_claims": low_risk_claims,
            "no_risk_claims": no_risk_claims,
            "high_risk_percentage": (high_risk_claims / total_claims * 100) if total_claims > 0 else 0,
            "average_fraud_score": sum(c["fraud_risk_score"] for c in claims) / total_claims if total_claims > 0 else 0,
        }

    def validate_fraud_score(self, score: float) -> Tuple[bool, str]:
        """
        Validate fraud risk score

        Args:
            score: Fraud risk score

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(score, (int, float)):
            return False, "Fraud score must be a number"

        if score < 0 or score > 1.0:
            return False, "Fraud score must be between 0 and 1.0"

        return True, ""

    def get_fraud_risk_thresholds(self) -> Dict[str, Any]:
        """
        Get fraud risk thresholds

        Returns:
            Dictionary of fraud risk thresholds
        """
        return {
            "low_risk": {"min": 0, "max": 0.3},
            "medium_risk": {"min": 0.3, "max": 0.7},
            "high_risk": {"min": 0.7, "max": 1.0},
            "auto_reject_threshold": 0.9,
            "auto_approve_threshold": 0.1,
        }
