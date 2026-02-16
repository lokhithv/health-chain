"""Block structure and management"""

import json
import hashlib
from datetime import datetime
from typing import List, Dict, Any, Optional
from core.crypto import CryptoManager
from core.transaction import Transaction


class Block:
    """Represents a blockchain block"""

    def __init__(
        self,
        index: int,
        transactions: List[Transaction],
        previous_hash: str,
        validator: str,
        timestamp: Optional[datetime] = None,
        nonce: int = 0,
        validator_signature: Optional[str] = None,
        block_hash: Optional[str] = None,
    ):
        """
        Initialize a block

        Args:
            index: Block index in the chain
            transactions: List of transactions in the block
            previous_hash: Hash of the previous block
            validator: Address of the validator who created the block
            timestamp: Block creation timestamp (optional, set to now if not provided)
            nonce: Proof-of-Authority nonce
            validator_signature: Validator's signature (optional)
            block_hash: Block hash (optional, calculated if not provided)
        """
        self.index = index
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.validator = validator
        self.timestamp = timestamp or datetime.utcnow()
        self.nonce = nonce
        self.validator_signature = validator_signature
        self.merkle_root = self._calculate_merkle_root()
        self.hash = block_hash or self._calculate_hash()

    def _calculate_merkle_root(self) -> str:
        """
        Calculate the merkle root of transactions

        Returns:
            Merkle root hash as hex string
        """
        if not self.transactions:
            return CryptoManager.hash_data("")

        # Create leaf hashes
        leaf_hashes = [CryptoManager.hash_data(tx.to_json()) for tx in self.transactions]

        # Build merkle tree
        while len(leaf_hashes) > 1:
            # If odd number of hashes, duplicate the last one
            if len(leaf_hashes) % 2 != 0:
                leaf_hashes.append(leaf_hashes[-1])

            # Create parent hashes
            parent_hashes = []
            for i in range(0, len(leaf_hashes), 2):
                combined = leaf_hashes[i] + leaf_hashes[i + 1]
                parent_hash = CryptoManager.hash_data(combined)
                parent_hashes.append(parent_hash)

            leaf_hashes = parent_hashes

        return leaf_hashes[0]

    def _calculate_hash(self) -> str:
        """
        Calculate the block hash

        Returns:
            Block hash as hex string
        """
        block_data = {
            "index": self.index,
            "timestamp": self.timestamp.isoformat(),
            "previous_hash": self.previous_hash,
            "merkle_root": self.merkle_root,
            "validator": self.validator,
            "nonce": self.nonce,
        }

        return CryptoManager.hash_dict(block_data)

    def to_dict(self, include_transactions: bool = True) -> Dict[str, Any]:
        """
        Convert block to dictionary

        Args:
            include_transactions: Whether to include transactions in output

        Returns:
            Dictionary representation of block
        """
        result = {
            "index": self.index,
            "timestamp": self.timestamp.isoformat(),
            "previous_hash": self.previous_hash,
            "merkle_root": self.merkle_root,
            "validator": self.validator,
            "validator_signature": self.validator_signature,
            "nonce": self.nonce,
            "hash": self.hash,
        }

        if include_transactions:
            result["transactions"] = [tx.to_dict(include_signature=True) for tx in self.transactions]

        return result

    def to_json(self, include_transactions: bool = True) -> str:
        """
        Convert block to JSON string

        Args:
            include_transactions: Whether to include transactions in output

        Returns:
            JSON string representation of block
        """
        return json.dumps(self.to_dict(include_transactions=include_transactions), default=str)

    def sign(self, private_key_pem: str) -> str:
        """
        Sign the block

        Args:
            private_key_pem: Private key in PEM format

        Returns:
            Signature as hex string
        """
        # Create data to sign (excluding validator_signature)
        block_data = {
            "index": self.index,
            "timestamp": self.timestamp.isoformat(),
            "previous_hash": self.previous_hash,
            "merkle_root": self.merkle_root,
            "validator": self.validator,
            "nonce": self.nonce,
        }

        # Sign the data
        self.validator_signature = CryptoManager.sign_dict(block_data, private_key_pem)

        return self.validator_signature

    def verify_signature(self, public_key_pem: str) -> bool:
        """
        Verify the block signature

        Args:
            public_key_pem: Public key in PEM format

        Returns:
            True if signature is valid, False otherwise
        """
        if not self.validator_signature:
            return False

        # Create data to verify (excluding validator_signature)
        block_data = {
            "index": self.index,
            "timestamp": self.timestamp.isoformat(),
            "previous_hash": self.previous_hash,
            "merkle_root": self.merkle_root,
            "validator": self.validator,
            "nonce": self.nonce,
        }

        # Verify the signature
        return CryptoManager.verify_dict_signature(block_data, self.validator_signature, public_key_pem)

    def verify_merkle_root(self) -> bool:
        """
        Verify the merkle root is correct

        Returns:
            True if merkle root is valid, False otherwise
        """
        calculated_root = self._calculate_merkle_root()
        return calculated_root == self.merkle_root

    def verify_hash(self) -> bool:
        """
        Verify the block hash is correct

        Returns:
            True if hash is valid, False otherwise
        """
        calculated_hash = self._calculate_hash()
        return calculated_hash == self.hash

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Block":
        """
        Create a block from a dictionary

        Args:
            data: Dictionary representation of block

        Returns:
            Block instance
        """
        # Parse transactions
        transactions = []
        if "transactions" in data:
            for tx_data in data["transactions"]:
                transactions.append(Transaction.from_dict(tx_data))

        # Parse timestamp
        timestamp = data.get("timestamp")
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)

        return Block(
            index=data["index"],
            transactions=transactions,
            previous_hash=data["previous_hash"],
            validator=data["validator"],
            timestamp=timestamp,
            nonce=data.get("nonce", 0),
            validator_signature=data.get("validator_signature"),
            block_hash=data.get("hash"),
        )
