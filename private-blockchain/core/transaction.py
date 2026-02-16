"""Transaction handling and management"""

import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from core.crypto import CryptoManager
from models.enums import TransactionStatus, TransactionAction


class Transaction:
    """Represents a blockchain transaction"""

    def __init__(
        self,
        sender: str,
        nonce: int,
        action: TransactionAction,
        data: Dict[str, Any],
        signature: Optional[str] = None,
        tx_id: Optional[str] = None,
        timestamp: Optional[datetime] = None,
        status: str = TransactionStatus.PENDING,
    ):
        """
        Initialize a transaction

        Args:
            sender: Address of transaction sender
            nonce: Sender's nonce for replay protection
            action: Action type
            data: Action-specific data
            signature: Transaction signature (optional, can be added later)
            tx_id: Transaction ID (optional, generated if not provided)
            timestamp: Transaction timestamp (optional, set to now if not provided)
            status: Transaction status
        """
        self.id = tx_id or str(uuid.uuid4())
        self.timestamp = timestamp or datetime.utcnow()
        self.sender = sender
        self.nonce = nonce
        self.action = action
        self.data = data
        self.signature = signature
        self.status = status

    def to_dict(self, include_signature: bool = False) -> Dict[str, Any]:
        """
        Convert transaction to dictionary

        Args:
            include_signature: Whether to include signature in output

        Returns:
            Dictionary representation of transaction
        """
        result = {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "sender": self.sender,
            "nonce": self.nonce,
            "action": self.action.value if isinstance(self.action, TransactionAction) else self.action,
            "data": self.data,
        }

        if include_signature and self.signature:
            result["signature"] = self.signature

        return result

    def to_json(self, include_signature: bool = False) -> str:
        """
        Convert transaction to JSON string

        Args:
            include_signature: Whether to include signature in output

        Returns:
            JSON string representation of transaction
        """
        return json.dumps(self.to_dict(include_signature=include_signature), default=str)

    def sign(self, private_key_pem: str) -> str:
        """
        Sign the transaction

        Args:
            private_key_pem: Private key in PEM format

        Returns:
            Signature as hex string
        """
        # Create data to sign (excluding signature)
        data_to_sign = self.to_dict(include_signature=False)

        # Sign the data
        self.signature = CryptoManager.sign_dict(data_to_sign, private_key_pem)

        return self.signature

    def verify_signature(self, public_key_pem: str) -> bool:
        """
        Verify the transaction signature

        Args:
            public_key_pem: Public key in PEM format

        Returns:
            True if signature is valid, False otherwise
        """
        if not self.signature:
            return False

        # Create data to verify (excluding signature)
        data_to_verify = self.to_dict(include_signature=False)

        # Verify the signature
        return CryptoManager.verify_dict_signature(data_to_verify, self.signature, public_key_pem)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Transaction":
        """
        Create a transaction from a dictionary

        Args:
            data: Dictionary representation of transaction

        Returns:
            Transaction instance
        """
        return Transaction(
            sender=data["sender"],
            nonce=data["nonce"],
            action=data["action"],
            data=data["data"],
            signature=data.get("signature"),
            tx_id=data.get("id"),
            timestamp=datetime.fromisoformat(data["timestamp"]) if isinstance(data.get("timestamp"), str) else data.get("timestamp"),
            status=data.get("status", TransactionStatus.PENDING),
        )


class TransactionPool:
    """Manages pending transactions"""

    def __init__(self):
        """Initialize transaction pool"""
        self.transactions: Dict[str, Transaction] = {}
        self.nonces: Dict[str, int] = {}  # Track nonce per sender

    def add_transaction(self, transaction: Transaction) -> bool:
        """
        Add a transaction to the pool

        Args:
            transaction: Transaction to add

        Returns:
            True if added successfully, False otherwise
        """
        # Check if transaction already exists
        if transaction.id in self.transactions:
            return False

        # Check nonce - for API transactions, we auto-increment
        # If nonce is 0 (default), assign the next expected nonce
        if transaction.nonce == 0:
            expected_nonce = self.nonces.get(transaction.sender, 0) + 1
            transaction.nonce = expected_nonce
        else:
            # For explicit nonces, validate they're sequential
            expected_nonce = self.nonces.get(transaction.sender, 0) + 1
            if transaction.nonce != expected_nonce:
                return False

        # Add transaction
        self.transactions[transaction.id] = transaction
        self.nonces[transaction.sender] = transaction.nonce

        return True

    def get_transaction(self, tx_id: str) -> Optional[Transaction]:
        """
        Get a transaction from the pool

        Args:
            tx_id: Transaction ID

        Returns:
            Transaction if found, None otherwise
        """
        return self.transactions.get(tx_id)

    def get_transactions_by_sender(self, sender: str) -> list:
        """
        Get all transactions from a sender

        Args:
            sender: Sender address

        Returns:
            List of transactions
        """
        return [tx for tx in self.transactions.values() if tx.sender == sender]

    def get_all_transactions(self) -> list:
        """
        Get all transactions in the pool

        Returns:
            List of all transactions
        """
        return list(self.transactions.values())

    def remove_transaction(self, tx_id: str) -> bool:
        """
        Remove a transaction from the pool

        Args:
            tx_id: Transaction ID

        Returns:
            True if removed, False if not found
        """
        if tx_id in self.transactions:
            del self.transactions[tx_id]
            return True
        return False

    def clear(self):
        """Clear all transactions from the pool"""
        self.transactions.clear()

    def get_pending_transactions(self, limit: int = 100) -> list:
        """
        Get pending transactions for block creation

        Args:
            limit: Maximum number of transactions to return

        Returns:
            List of pending transactions
        """
        # Sort by sender and nonce to maintain order
        sorted_txs = sorted(
            self.transactions.values(),
            key=lambda tx: (tx.sender, tx.nonce),
        )
        return sorted_txs[:limit]
