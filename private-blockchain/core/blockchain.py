"""Main blockchain implementation"""

import logging
from datetime import datetime
from typing import List, Optional, Tuple
from core.block import Block
from core.transaction import Transaction, TransactionPool
from core.consensus import ConsensusEngine
from core.crypto import CryptoManager

logger = logging.getLogger("healthchain")


class Blockchain:
    """Main blockchain implementation"""

    def __init__(self, validator_address: str, validator_private_key: str):
        """
        Initialize blockchain

        Args:
            validator_address: Address of the validator
            validator_private_key: Private key of the validator
        """
        self.validator_address = validator_address
        self.validator_private_key = validator_private_key
        self.chain: List[Block] = []
        self.transaction_pool = TransactionPool()
        self.consensus_engine = ConsensusEngine([validator_address])
        self.account_nonces: dict = {}  # Track nonce per account

        # Register validator (skip key loading for development)
        try:
            _, public_key = self._get_validator_keys()
        except Exception as e:
            logger.warning(f"Could not load validator keys: {e}. Using placeholder.")
            public_key = "placeholder_public_key"
        
        self.consensus_engine.register_validator(validator_address, public_key)

        # Create genesis block
        self._create_genesis_block()

        logger.info(f"Blockchain initialized with validator {validator_address}")

    def _get_validator_keys(self) -> Tuple[str, str]:
        """
        Get validator's private and public keys

        Returns:
            Tuple of (private_key_pem, public_key_pem)
        """
        # In a real implementation, these would be loaded from secure storage
        # For now, we'll use the provided private key and derive the public key
        private_key = self.validator_private_key
        
        # Handle escaped newlines in environment variables
        private_key = private_key.replace('\\n', '\n')

        # Generate public key from private key
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.backends import default_backend

        private_key_obj = serialization.load_pem_private_key(
            private_key.encode("utf-8"),
            password=None,
            backend=default_backend(),
        )
        public_key_obj = private_key_obj.public_key()
        public_key = public_key_obj.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("utf-8")

        return private_key, public_key

    def _create_genesis_block(self):
        """Create the genesis block"""
        genesis_block = Block(
            index=0,
            transactions=[],
            previous_hash="0" * 64,
            validator=self.validator_address,
            timestamp=datetime.utcnow(),
            nonce=0,
        )

        # Sign genesis block (skip if key loading failed)
        try:
            private_key, _ = self._get_validator_keys()
            genesis_block.sign(private_key)
        except Exception as e:
            logger.warning(f"Could not sign genesis block: {e}. Skipping signature.")

        self.chain.append(genesis_block)
        logger.info(f"Genesis block created with hash {genesis_block.hash}")

    def get_latest_block(self) -> Block:
        """
        Get the latest block in the chain

        Returns:
            Latest block
        """
        return self.chain[-1] if self.chain else None

    def get_block(self, index: int) -> Optional[Block]:
        """
        Get a block by index

        Args:
            index: Block index

        Returns:
            Block if found, None otherwise
        """
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None

    def get_chain_height(self) -> int:
        """
        Get the height of the blockchain

        Returns:
            Number of blocks in the chain
        """
        return len(self.chain)

    def add_transaction(self, transaction: Transaction) -> Tuple[bool, str]:
        """
        Add a transaction to the transaction pool

        Args:
            transaction: Transaction to add

        Returns:
            Tuple of (success, message)
        """
        # Validate transaction format
        is_valid, error = self.consensus_engine.validate_transaction(transaction)
        if not is_valid:
            logger.warning(f"Transaction validation failed: {error}")
            return False, error

        # For API transactions with nonce=0, auto-assign the next nonce
        if transaction.nonce == 0:
            current_nonce = self.account_nonces.get(transaction.sender, -1)
            transaction.nonce = current_nonce + 1
            logger.debug(f"Auto-assigned nonce {transaction.nonce} to transaction {transaction.id}")
        else:
            # Validate nonce for explicit nonces
            current_nonce = self.account_nonces.get(transaction.sender, -1)
            is_valid, error = self.consensus_engine.validate_transaction_nonce(transaction, current_nonce)
            if not is_valid:
                logger.warning(f"Transaction nonce validation failed: {error}")
                return False, error

        # Add to transaction pool
        if self.transaction_pool.add_transaction(transaction):
            self.account_nonces[transaction.sender] = transaction.nonce
            logger.info(f"Transaction {transaction.id} added to pool with nonce {transaction.nonce}")
            return True, "Transaction added to pool"
        else:
            logger.warning(f"Failed to add transaction {transaction.id} to pool")
            return False, "Failed to add transaction to pool"

    def create_block(self, transactions: Optional[List[Transaction]] = None) -> Tuple[bool, Block, str]:
        """
        Create a new block

        Args:
            transactions: List of transactions to include (optional, uses pool if not provided)

        Returns:
            Tuple of (success, block, message)
        """
        # Get transactions to include
        if transactions is None:
            transactions = self.transaction_pool.get_pending_transactions(limit=100)

        # Get previous block
        previous_block = self.get_latest_block()
        if not previous_block:
            return False, None, "No previous block found"

        # Create new block
        new_block = Block(
            index=len(self.chain),
            transactions=transactions,
            previous_hash=previous_block.hash,
            validator=self.validator_address,
            timestamp=datetime.utcnow(),
            nonce=0,
        )

        # Sign block
        _, private_key = self._get_validator_keys()
        new_block.sign(private_key)

        # Validate block
        is_valid, error = self.consensus_engine.validate_block(
            new_block, previous_block.hash
        )
        if not is_valid:
            logger.error(f"Block validation failed: {error}")
            return False, None, error

        # Add block to chain
        self.chain.append(new_block)

        # Remove transactions from pool
        for tx in transactions:
            self.transaction_pool.remove_transaction(tx.id)

        logger.info(f"Block {new_block.index} created with hash {new_block.hash}")
        return True, new_block, "Block created successfully"

    def validate_chain(self) -> Tuple[bool, str]:
        """
        Validate the entire blockchain

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.chain:
            return False, "Blockchain is empty"

        # Check genesis block
        genesis_block = self.chain[0]
        if genesis_block.index != 0:
            return False, "Genesis block has invalid index"

        if genesis_block.previous_hash != "0" * 64:
            return False, "Genesis block has invalid previous hash"

        # Check all blocks
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Check index
            if current_block.index != i:
                return False, f"Block {i} has invalid index"

            # Check previous hash
            if current_block.previous_hash != previous_block.hash:
                return False, f"Block {i} has invalid previous hash"

            # Validate block
            is_valid, error = self.consensus_engine.validate_block(
                current_block, previous_block.hash
            )
            if not is_valid:
                return False, f"Block {i} validation failed: {error}"

        logger.info("Blockchain validation successful")
        return True, ""

    def get_transaction(self, tx_id: str) -> Optional[Transaction]:
        """
        Get a transaction by ID

        Args:
            tx_id: Transaction ID

        Returns:
            Transaction if found, None otherwise
        """
        # Check transaction pool
        tx = self.transaction_pool.get_transaction(tx_id)
        if tx:
            return tx

        # Check blocks
        for block in self.chain:
            for tx in block.transactions:
                if tx.id == tx_id:
                    return tx

        return None

    def get_account_nonce(self, address: str) -> int:
        """
        Get the current nonce for an account

        Args:
            address: Account address

        Returns:
            Current nonce
        """
        return self.account_nonces.get(address, -1)

    def get_pending_transactions(self) -> List[Transaction]:
        """
        Get all pending transactions

        Returns:
            List of pending transactions
        """
        return self.transaction_pool.get_all_transactions()

    def get_transaction_count(self) -> int:
        """
        Get total transaction count

        Returns:
            Total number of transactions
        """
        count = len(self.transaction_pool.get_all_transactions())
        for block in self.chain:
            count += len(block.transactions)
        return count
