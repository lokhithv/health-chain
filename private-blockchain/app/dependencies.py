"""Dependency injection for FastAPI"""

import logging
from typing import Generator

from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.access_control import AccessController, get_access_controller
from services.user_manager import UserManager
from services.fitness_api_client import FitnessAPIClient
from services.document_verification_client import DocumentVerificationClient
from database.db import SessionLocal
from app.config import settings

logger = logging.getLogger("healthchain")

# Global instances
_blockchain_instance: Blockchain = None
_state_manager_instance: StateManager = None
_user_manager_instance: UserManager = None
_access_controller_instance: AccessController = None
_fitness_api_client_instance: FitnessAPIClient = None
_document_verification_client_instance: DocumentVerificationClient = None


def set_blockchain(blockchain: Blockchain) -> None:
    """Set global blockchain instance"""
    global _blockchain_instance
    _blockchain_instance = blockchain


def set_state_manager(state_manager: StateManager) -> None:
    """Set global state manager instance"""
    global _state_manager_instance
    _state_manager_instance = state_manager


def set_user_manager(user_manager: UserManager) -> None:
    """Set global user manager instance"""
    global _user_manager_instance
    _user_manager_instance = user_manager


def set_access_controller(access_controller: AccessController) -> None:
    """Set global access controller instance"""
    global _access_controller_instance
    _access_controller_instance = access_controller


def set_fitness_api_client(client: FitnessAPIClient) -> None:
    """Set global fitness API client instance"""
    global _fitness_api_client_instance
    _fitness_api_client_instance = client


def set_document_verification_client(client: DocumentVerificationClient) -> None:
    """Set global document verification client instance"""
    global _document_verification_client_instance
    _document_verification_client_instance = client


def get_blockchain() -> Blockchain:
    """
    Get blockchain instance
    
    Returns:
        Blockchain instance
    """
    if _blockchain_instance is None:
        raise RuntimeError("Blockchain not initialized")
    return _blockchain_instance


def get_state_manager() -> StateManager:
    """
    Get state manager instance
    
    Returns:
        State manager instance
    """
    if _state_manager_instance is None:
        raise RuntimeError("State manager not initialized")
    return _state_manager_instance


def get_user_manager() -> UserManager:
    """
    Get user manager instance
    
    Returns:
        User manager instance
    """
    if _user_manager_instance is None:
        raise RuntimeError("User manager not initialized")
    return _user_manager_instance


def get_access_controller_instance() -> AccessController:
    """
    Get access controller instance
    
    Returns:
        Access controller instance
    """
    if _access_controller_instance is None:
        _access_controller_instance = get_access_controller()
    return _access_controller_instance


def get_fitness_api_client() -> FitnessAPIClient:
    """
    Get fitness API client instance
    
    Returns:
        Fitness API client instance
    """
    if _fitness_api_client_instance is None:
        raise RuntimeError("Fitness API client not initialized")
    return _fitness_api_client_instance


def get_document_verification_client() -> DocumentVerificationClient:
    """
    Get document verification client instance
    
    Returns:
        Document verification client instance
    """
    if _document_verification_client_instance is None:
        raise RuntimeError("Document verification client not initialized")
    return _document_verification_client_instance


def get_db() -> Generator:
    """
    Get database session
    
    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
