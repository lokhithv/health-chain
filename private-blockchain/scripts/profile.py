#!/usr/bin/env python
"""Performance profiling script for HealthChain Private Blockchain"""

import sys
import time
import cProfile
import pstats
from io import StringIO
from decimal import Decimal

# Add parent directory to path
sys.path.insert(0, '/'.join(__file__.split('/')[:-2]))

from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.crypto import CryptoManager
from core.transaction import Transaction
from database.db import SessionLocal, init_db, drop_db
from services.policy_manager import PolicyManager
from services.claim_manager import ClaimManager
from services.fitness_tracker import FitnessTracker
from services.discount_calculator import DiscountCalculator
from services.fraud_detector import FraudDetector


def profile_transaction_submission(blockchain: Blockchain, count: int = 100):
    """Profile transaction submission performance"""
    print(f"\n{'='*60}")
    print(f"Profiling Transaction Submission ({count} transactions)")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    for i in range(count):
        tx = Transaction(
            sender=f"0x{'0' * 39}{i % 10}",
            action="CREATE_POLICY",
            data={
                "holder_id": f"holder_{i}",
                "coverage_amount": 100000,
                "premium": 500,
            },
            nonce=i,
        )
        blockchain.add_transaction(tx)
    
    elapsed_time = time.time() - start_time
    avg_time = (elapsed_time / count) * 1000  # Convert to ms
    
    print(f"Total time: {elapsed_time:.2f}s")
    print(f"Average time per transaction: {avg_time:.2f}ms")
    print(f"Transactions per second: {count / elapsed_time:.2f}")


def profile_block_creation(blockchain: Blockchain, count: int = 10):
    """Profile block creation performance"""
    print(f"\n{'='*60}")
    print(f"Profiling Block Creation ({count} blocks)")
    print(f"{'='*60}")
    
    # Add transactions to pool
    for i in range(count * 10):
        tx = Transaction(
            sender=f"0x{'0' * 39}{i % 10}",
            action="CREATE_POLICY",
            data={
                "holder_id": f"holder_{i}",
                "coverage_amount": 100000,
                "premium": 500,
            },
            nonce=i,
        )
        blockchain.add_transaction(tx)
    
    start_time = time.time()
    
    for i in range(count):
        success, block, message = blockchain.create_block()
        if not success:
            print(f"Failed to create block {i}: {message}")
    
    elapsed_time = time.time() - start_time
    avg_time = (elapsed_time / count) * 1000  # Convert to ms
    
    print(f"Total time: {elapsed_time:.2f}s")
    print(f"Average time per block: {avg_time:.2f}ms")
    print(f"Blocks per second: {count / elapsed_time:.2f}")


def profile_state_queries(state_manager: StateManager, count: int = 1000):
    """Profile state query performance"""
    print(f"\n{'='*60}")
    print(f"Profiling State Queries ({count} queries)")
    print(f"{'='*60}")
    
    # Create some test data
    for i in range(10):
        state_manager.create_policy(
            policy_id=f"policy_{i}",
            holder_id=f"holder_{i}",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
    
    start_time = time.time()
    
    for i in range(count):
        policy_id = f"policy_{i % 10}"
        policy = state_manager.get_policy(policy_id)
    
    elapsed_time = time.time() - start_time
    avg_time = (elapsed_time / count) * 1000  # Convert to ms
    
    print(f"Total time: {elapsed_time:.2f}s")
    print(f"Average time per query: {avg_time:.2f}ms")
    print(f"Queries per second: {count / elapsed_time:.2f}")


def profile_cryptographic_operations(count: int = 100):
    """Profile cryptographic operations"""
    print(f"\n{'='*60}")
    print(f"Profiling Cryptographic Operations ({count} operations)")
    print(f"{'='*60}")
    
    # Profile key generation
    start_time = time.time()
    for i in range(count):
        private_key, public_key = CryptoManager.generate_keypair()
    elapsed_time = time.time() - start_time
    print(f"Key generation: {elapsed_time:.2f}s ({count / elapsed_time:.2f} ops/sec)")
    
    # Profile signing
    private_key, public_key = CryptoManager.generate_keypair()
    data = b"test data"
    
    start_time = time.time()
    for i in range(count):
        signature = CryptoManager.sign(data, private_key)
    elapsed_time = time.time() - start_time
    print(f"Signing: {elapsed_time:.2f}s ({count / elapsed_time:.2f} ops/sec)")
    
    # Profile verification
    signature = CryptoManager.sign(data, private_key)
    
    start_time = time.time()
    for i in range(count):
        is_valid = CryptoManager.verify(data, signature, public_key)
    elapsed_time = time.time() - start_time
    print(f"Verification: {elapsed_time:.2f}s ({count / elapsed_time:.2f} ops/sec)")


def profile_business_logic(state_manager: StateManager, count: int = 100):
    """Profile business logic operations"""
    print(f"\n{'='*60}")
    print(f"Profiling Business Logic ({count} operations)")
    print(f"{'='*60}")
    
    policy_manager = PolicyManager(state_manager)
    claim_manager = ClaimManager(state_manager)
    fitness_tracker = FitnessTracker(state_manager)
    discount_calculator = DiscountCalculator(state_manager)
    fraud_detector = FraudDetector(state_manager)
    
    # Profile policy creation
    start_time = time.time()
    for i in range(count):
        policy_manager.handle_create_policy(
            policy_id=f"policy_{i}",
            holder_id=f"holder_{i}",
            coverage_amount=Decimal("100000"),
            premium=Decimal("500"),
        )
    elapsed_time = time.time() - start_time
    print(f"Policy creation: {elapsed_time:.2f}s ({count / elapsed_time:.2f} ops/sec)")
    
    # Profile claim submission
    start_time = time.time()
    for i in range(count):
        claim_manager.handle_submit_claim(
            claim_id=f"claim_{i}",
            policy_id=f"policy_{i % 10}",
            amount=Decimal("5000"),
            description="Test claim",
        )
    elapsed_time = time.time() - start_time
    print(f"Claim submission: {elapsed_time:.2f}s ({count / elapsed_time:.2f} ops/sec)")
    
    # Profile fitness data update
    start_time = time.time()
    for i in range(count):
        fitness_tracker.handle_update_fitness_data(
            user_id=f"user_{i}",
            steps=10000,
            heart_rate=70,
            sleep_hours=8.0,
        )
    elapsed_time = time.time() - start_time
    print(f"Fitness data update: {elapsed_time:.2f}s ({count / elapsed_time:.2f} ops/sec)")
    
    # Profile discount calculation
    start_time = time.time()
    for i in range(count):
        discount_calculator.calculate_discount(f"user_{i % 10}")
    elapsed_time = time.time() - start_time
    print(f"Discount calculation: {elapsed_time:.2f}s ({count / elapsed_time:.2f} ops/sec)")


def profile_with_cprofile(func, *args, **kwargs):
    """Profile a function using cProfile"""
    profiler = cProfile.Profile()
    profiler.enable()
    
    func(*args, **kwargs)
    
    profiler.disable()
    
    # Print stats
    s = StringIO()
    ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
    ps.print_stats(10)  # Print top 10 functions
    print(s.getvalue())


def main():
    """Run performance profiling"""
    print("HealthChain Private Blockchain - Performance Profiling")
    print("=" * 60)
    
    # Initialize database
    drop_db()
    init_db()
    
    # Generate validator keypair
    private_key, public_key = CryptoManager.generate_keypair()
    validator_address = CryptoManager.get_address_from_public_key(public_key)
    
    # Create blockchain and state manager
    state_manager = StateManager(SessionLocal())
    blockchain = Blockchain(
        validator_address=validator_address,
        validator_private_key=private_key,
    )
    
    # Run profiling
    profile_transaction_submission(blockchain, count=100)
    profile_block_creation(blockchain, count=10)
    profile_state_queries(state_manager, count=1000)
    profile_cryptographic_operations(count=100)
    profile_business_logic(state_manager, count=100)
    
    # Print summary
    print(f"\n{'='*60}")
    print("Performance Profiling Complete")
    print(f"{'='*60}")
    
    # Cleanup
    drop_db()


if __name__ == "__main__":
    main()
