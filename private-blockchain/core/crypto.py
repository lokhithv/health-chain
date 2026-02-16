"""Cryptographic operations for blockchain"""

import hashlib
import json
from typing import Tuple
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidSignature


class CryptoManager:
    """Manages cryptographic operations for the blockchain"""

    # Use secp256k1 curve (same as Ethereum)
    CURVE = ec.SECP256K1()
    BACKEND = default_backend()

    @staticmethod
    def generate_keypair() -> Tuple[str, str]:
        """
        Generate a new ECDSA keypair

        Returns:
            Tuple of (private_key_pem, public_key_pem) as strings
        """
        private_key = ec.generate_private_key(CryptoManager.CURVE, CryptoManager.BACKEND)

        # Serialize private key
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode("utf-8")

        # Serialize public key
        public_key = private_key.public_key()
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("utf-8")

        return private_pem, public_pem

    @staticmethod
    def get_address_from_public_key(public_key_pem: str) -> str:
        """
        Generate an address from a public key (Ethereum-style)

        Args:
            public_key_pem: Public key in PEM format

        Returns:
            Address as hex string (0x...)
        """
        # Load public key
        public_key = serialization.load_pem_public_key(
            public_key_pem.encode("utf-8"), backend=CryptoManager.BACKEND
        )

        # Get public key bytes (uncompressed format)
        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.X962,
            format=serialization.PublicFormat.UncompressedPoint,
        )

        # Hash with Keccak-256 (using SHA-256 for simplicity in this implementation)
        # In production, use pycryptodome for Keccak-256
        hash_obj = hashlib.sha256(public_bytes).digest()

        # Take last 20 bytes and convert to hex
        address = "0x" + hash_obj[-20:].hex()
        return address

    @staticmethod
    def hash_data(data: str) -> str:
        """
        Hash data using SHA-256

        Args:
            data: Data to hash

        Returns:
            Hash as hex string
        """
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    @staticmethod
    def hash_dict(data: dict) -> str:
        """
        Hash a dictionary using SHA-256

        Args:
            data: Dictionary to hash

        Returns:
            Hash as hex string
        """
        # Sort keys for consistent hashing
        json_str = json.dumps(data, sort_keys=True, default=str)
        return CryptoManager.hash_data(json_str)

    @staticmethod
    def sign_data(data: str, private_key_pem: str) -> str:
        """
        Sign data using ECDSA

        Args:
            data: Data to sign
            private_key_pem: Private key in PEM format

        Returns:
            Signature as hex string
        """
        # Load private key
        private_key = serialization.load_pem_private_key(
            private_key_pem.encode("utf-8"),
            password=None,
            backend=CryptoManager.BACKEND,
        )

        # Hash the data
        data_hash = hashlib.sha256(data.encode("utf-8")).digest()

        # Sign the hash
        signature = private_key.sign(data_hash, ec.ECDSA(hashes.SHA256()))

        # Convert to hex
        return signature.hex()

    @staticmethod
    def sign_dict(data: dict, private_key_pem: str) -> str:
        """
        Sign a dictionary using ECDSA

        Args:
            data: Dictionary to sign
            private_key_pem: Private key in PEM format

        Returns:
            Signature as hex string
        """
        # Sort keys for consistent signing
        json_str = json.dumps(data, sort_keys=True, default=str)
        return CryptoManager.sign_data(json_str, private_key_pem)

    @staticmethod
    def verify_signature(data: str, signature: str, public_key_pem: str) -> bool:
        """
        Verify a signature using ECDSA

        Args:
            data: Original data
            signature: Signature as hex string
            public_key_pem: Public key in PEM format

        Returns:
            True if signature is valid, False otherwise
        """
        try:
            # Load public key
            public_key = serialization.load_pem_public_key(
                public_key_pem.encode("utf-8"), backend=CryptoManager.BACKEND
            )

            # Hash the data
            data_hash = hashlib.sha256(data.encode("utf-8")).digest()

            # Convert signature from hex
            signature_bytes = bytes.fromhex(signature)

            # Verify signature
            public_key.verify(signature_bytes, data_hash, ec.ECDSA(hashes.SHA256()))
            return True
        except InvalidSignature:
            return False
        except Exception:
            return False

    @staticmethod
    def verify_dict_signature(data: dict, signature: str, public_key_pem: str) -> bool:
        """
        Verify a dictionary signature using ECDSA

        Args:
            data: Original dictionary
            signature: Signature as hex string
            public_key_pem: Public key in PEM format

        Returns:
            True if signature is valid, False otherwise
        """
        # Sort keys for consistent verification
        json_str = json.dumps(data, sort_keys=True, default=str)
        return CryptoManager.verify_signature(json_str, signature, public_key_pem)
