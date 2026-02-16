from __future__ import annotations

from dataclasses import dataclass

from eth_account import Account
from loguru import logger
from web3 import Web3

from app.config import settings


_HEALTH_DATA_REGISTRY_ABI = [
    {
        "inputs": [
            {"internalType": "string", "name": "recordId", "type": "string"},
            {"internalType": "address", "name": "patient", "type": "address"},
            {"internalType": "bytes32", "name": "dataHash", "type": "bytes32"},
            {"internalType": "string", "name": "uri", "type": "string"},
            {"internalType": "bytes32", "name": "recordType", "type": "bytes32"},
        ],
        "name": "registerRecord",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "string", "name": "recordId", "type": "string"}],
        "name": "getRecord",
        "outputs": [
            {"internalType": "address", "name": "patient", "type": "address"},
            {"internalType": "address", "name": "issuer", "type": "address"},
            {"internalType": "bytes32", "name": "dataHash", "type": "bytes32"},
            {"internalType": "bytes32", "name": "recordType", "type": "bytes32"},
            {"internalType": "string", "name": "uri", "type": "string"},
            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
        ],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [
            {"internalType": "address", "name": "patient", "type": "address"},
            {"internalType": "address", "name": "insurer", "type": "address"},
            {"internalType": "string", "name": "recordId", "type": "string"},
        ],
        "name": "hasValidConsent",
        "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [
            {"internalType": "address", "name": "patient", "type": "address"},
            {"internalType": "address", "name": "insurer", "type": "address"},
            {"internalType": "string", "name": "recordId", "type": "string"},
        ],
        "name": "getConsent",
        "outputs": [
            {"internalType": "uint256", "name": "expiry", "type": "uint256"},
            {"internalType": "bytes32", "name": "scope", "type": "bytes32"},
            {"internalType": "bool", "name": "exists", "type": "bool"},
        ],
        "stateMutability": "view",
        "type": "function",
    },
]


@dataclass(frozen=True)
class HealthRecordOnChain:
    patient: str
    issuer: str
    data_hash: str
    record_type: str
    uri: str
    timestamp: int


def _get_web3() -> Web3:
    return Web3(Web3.HTTPProvider(settings.BLOCKCHAIN_RPC_URL))


def _get_contract(w3: Web3):
    if not settings.HEALTHDATAREGISTRY_CONTRACT_ADDRESS:
        raise RuntimeError("HEALTHDATAREGISTRY_CONTRACT_ADDRESS not configured")

    return w3.eth.contract(
        address=Web3.to_checksum_address(settings.HEALTHDATAREGISTRY_CONTRACT_ADDRESS),
        abi=_HEALTH_DATA_REGISTRY_ABI,
    )


def is_enabled() -> bool:
    return bool(settings.ENABLE_BLOCKCHAIN_ANCHORING and settings.HEALTHDATAREGISTRY_CONTRACT_ADDRESS)


def register_health_record(
    record_id: str,
    patient_address: str,
    file_hash_hex: str,
    uri: str,
    record_type: str,
) -> str | None:
    if not is_enabled():
        return None

    if not settings.ORACLE_PRIVATE_KEY:
        raise RuntimeError("ORACLE_PRIVATE_KEY not configured")

    w3 = _get_web3()
    contract = _get_contract(w3)

    if not Web3.is_address(patient_address):
        raise ValueError("patient_address must be a valid EVM address")

    patient_checksum = Web3.to_checksum_address(patient_address)

    normalized_hash = file_hash_hex
    if not normalized_hash.startswith("0x"):
        normalized_hash = "0x" + normalized_hash

    data_hash_bytes32 = Web3.to_bytes(hexstr=normalized_hash)
    if len(data_hash_bytes32) != 32:
        raise ValueError("file_hash_hex must be 32 bytes (sha256)")

    record_type_bytes32 = Web3.keccak(text=record_type)

    account = Account.from_key(settings.ORACLE_PRIVATE_KEY)

    nonce = w3.eth.get_transaction_count(account.address)

    tx = contract.functions.registerRecord(
        record_id,
        patient_checksum,
        data_hash_bytes32,
        uri,
        record_type_bytes32,
    ).build_transaction(
        {
            "from": account.address,
            "nonce": nonce,
            "gas": 4700000,
            "gasPrice": 0,
        }
    )

    signed = account.sign_transaction(tx)
    raw_tx = getattr(signed, "rawTransaction", None) or getattr(signed, "raw_transaction")
    tx_hash = w3.eth.send_raw_transaction(raw_tx)

    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

    logger.info(f"Anchored health record on-chain: record_id={record_id} tx={receipt.transactionHash.hex()}")
    return receipt.transactionHash.hex()


def get_record(record_id: str) -> HealthRecordOnChain:
    w3 = _get_web3()
    contract = _get_contract(w3)

    patient, issuer, data_hash, record_type, uri, timestamp = contract.functions.getRecord(record_id).call()

    return HealthRecordOnChain(
        patient=patient,
        issuer=issuer,
        data_hash=data_hash.hex() if hasattr(data_hash, "hex") else str(data_hash),
        record_type=record_type.hex() if hasattr(record_type, "hex") else str(record_type),
        uri=uri,
        timestamp=int(timestamp),
    )


def has_valid_consent(patient_address: str, insurer_address: str, record_id: str) -> bool:
    w3 = _get_web3()
    contract = _get_contract(w3)

    return bool(
        contract.functions.hasValidConsent(
            Web3.to_checksum_address(patient_address),
            Web3.to_checksum_address(insurer_address),
            record_id,
        ).call()
    )


def get_consent(patient_address: str, insurer_address: str, record_id: str) -> dict:
    w3 = _get_web3()
    contract = _get_contract(w3)

    expiry, scope, exists = contract.functions.getConsent(
        Web3.to_checksum_address(patient_address),
        Web3.to_checksum_address(insurer_address),
        record_id,
    ).call()

    scope_hex = scope.hex() if hasattr(scope, "hex") else str(scope)

    return {
        "patient": Web3.to_checksum_address(patient_address),
        "insurer": Web3.to_checksum_address(insurer_address),
        "record_id": record_id,
        "expiry": int(expiry),
        "scope": scope_hex,
        "exists": bool(exists),
    }
