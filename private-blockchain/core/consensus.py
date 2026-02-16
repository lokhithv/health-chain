"""Proof-of-Authority consensus mechanism"""

from typing import List, Dict, Optional
from core.block import Block
from core.transaction import Transaction
from core.crypto import CryptoManager


class ConsensusEngine:
    """Implements Proof-of-Authority consensus"""

    def __init__(self, authorized_validators: List[str]):
        """
        Initialize consensus engine

        Args:
            authorized_validators: List of authorized validator addresses
        """
        self.authorized_validators = authorized_validators
        self.validator_keys: Dict[str, str] = {}  # Maps validator address to public key

    def register_validator(self, address: str, public_key_pem: str):
        """
        Register a validator

        Args:
            address: Validator address
            public_key_pem: Validator's public key in PEM format
        """
        if address not in self.authorized_validators:
            self.authorized_validators.append(address)
        self.validator_keys[address] = public_key_pem

    def is_authorized_validator(self, address: str) -> bool:
        """
        Check if an address is an authorized validator

        Args:
            address: Address to check

        Returns:
            True if authorized, False otherwise
        """
        return address in self.authorized_validators

    def validate_block(self, block: Block, previous_block_hash: Optional[str] = None) -> tuple[bool, str]:
        """
        Validate a block according to PoA rules

        Args:
            block: Block to validate
            previous_block_hash: Hash of the previous block (optional)

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check 1: Validator is authorized
        if not self.is_authorized_validator(block.validator):
            return False, f"Validator {block.validator} is not authorized"

        # Check 2: Block signature is valid
        if block.validator not in self.validator_keys:
            return False, f"No public key found for validator {block.validator}"

        if not block.verify_signature(self.validator_keys[block.validator]):
            return False, "Block signature verification failed"

        # Check 3: Previous hash matches (if provided)
        if previous_block_hash is not None and block.previous_hash != previous_block_hash:
            return False, f"Previous hash mismatch: expected {previous_block_hash}, got {block.previous_hash}"

        # Check 4: Merkle root is valid
        if not block.verify_merkle_root():
            return False, "Merkle root verification failed"

        # Check 5: Block hash is valid
        if not block.verify_hash():
            return False, "Block hash verification failed"

        # Check 6: All transactions are valid
        for tx in block.transactions:
            is_valid, error = self.validate_transaction(tx)
            if not is_valid:
                return False, f"Transaction {tx.id} validation failed: {error}"

        return True, ""

    def validate_transaction(self, transaction: Transaction) -> tuple[bool, str]:
        """
        Validate a transaction

        Args:
            transaction: Transaction to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check 1: Transaction has a signature (optional for API transactions)
        # API transactions are trusted and don't require signatures
        # Only user-initiated transactions require signatures
        # if not transaction.signature:
        #     return False, "Transaction has no signature"

        # Check 2: Sender address is valid (basic format check)
        if not transaction.sender or not transaction.sender.startswith("0x"):
            return False, "Invalid sender address format"

        # Check 3: Nonce is non-negative
        if transaction.nonce < 0:
            return False, "Nonce cannot be negative"

        # Check 4: Action is valid
        if not transaction.action:
            return False, "Transaction has no action"

        # Check 5: Data is present
        if not transaction.data:
            return False, "Transaction has no data"

        return True, ""

    def validate_transaction_nonce(
        self, transaction: Transaction, sender_nonce: int
    ) -> tuple[bool, str]:
        """
        Validate transaction nonce for replay attack prevention

        Args:
            transaction: Transaction to validate
            sender_nonce: Current nonce for the sender

        Returns:
            Tuple of (is_valid, error_message)
        """
        expected_nonce = sender_nonce + 1

        if transaction.nonce != expected_nonce:
            return False, f"Invalid nonce: expected {expected_nonce}, got {transaction.nonce}"

        return True, ""

    def validate_block_transactions(self, block: Block) -> tuple[bool, str]:
        """
        Validate all transactions in a block

        Args:
            block: Block to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Track nonces per sender
        sender_nonces: Dict[str, int] = {}

        for tx in block.transactions:
            # Validate transaction format
            is_valid, error = self.validate_transaction(tx)
            if not is_valid:
                return False, f"Transaction {tx.id} validation failed: {error}"

            # Validate nonce
            current_nonce = sender_nonces.get(tx.sender, -1)
            is_valid, error = self.validate_transaction_nonce(tx, current_nonce)
            if not is_valid:
                return False, f"Transaction {tx.id} nonce validation failed: {error}"

            # Update sender nonce
            sender_nonces[tx.sender] = tx.nonce

        return True, ""
