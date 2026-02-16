# Performance Optimization Guide

## Overview

This guide describes the performance optimization features implemented in the HealthChain Private Blockchain system.

## Performance Optimization Features

### 1. Caching System

The system implements a multi-level caching strategy to improve performance:

#### Global Cache
- In-memory cache with TTL (Time-To-Live) support
- Configurable cache entry expiration
- Cache statistics tracking (hits, misses, hit rate)

#### Specialized Caches
- **Policy Cache**: Caches policy lookups by ID and holder
- **Claim Cache**: Caches claim lookups by ID and policy
- **Fitness Data Cache**: Caches fitness data and discount calculations

#### Configuration
```python
# In .env or config.py
CACHE_ENABLED=True
CACHE_TTL_SECONDS=300  # 5 minutes
```

#### Usage
```python
from app.cache import get_policy_cache

policy_cache = get_policy_cache()
policy = policy_cache.get_policy("policy_123")
if policy is None:
    # Fetch from database
    policy = state_manager.get_policy("policy_123")
    policy_cache.set_policy("policy_123", policy)
```

### 2. Database Query Optimization

#### Indexes
The database includes indexes on frequently queried columns:
- `idx_policy_holder`: Policies by holder_id
- `idx_policy_status`: Policies by status
- `idx_policy_id`: Policies by ID
- `idx_claim_policy`: Claims by policy_id
- `idx_claim_status`: Claims by status
- `idx_fitness_user`: Fitness data by user_id
- `idx_transaction_sender`: Transactions by sender
- `idx_transaction_status`: Transactions by status

#### Query Patterns
- Use indexed columns in WHERE clauses
- Batch queries when possible
- Use connection pooling for database connections

#### Configuration
```python
# In .env or config.py
ENABLE_QUERY_OPTIMIZATION=True
CONNECTION_POOL_SIZE=10
```

### 3. Cryptographic Operations Optimization

#### Key Caching
- Public keys are cached after derivation
- Reduces repeated key generation overhead

#### Batch Verification
- Multiple signatures can be verified in batch operations
- Reduces context switching overhead

#### Efficient Algorithms
- Uses secp256k1 curve (same as Ethereum)
- SHA-256 for hashing
- ECDSA for signing/verification

### 4. Performance Monitoring

#### Profiling Script
Run the performance profiling script to measure system performance:

```bash
python scripts/profile.py
```

This script measures:
- Transaction submission performance
- Block creation performance
- State query performance
- Cryptographic operations performance
- Business logic performance

#### Cache Statistics
Monitor cache performance:

```python
from app.cache import get_cache

cache = get_cache()
stats = cache.get_stats()
print(f"Cache hits: {stats['hits']}")
print(f"Cache misses: {stats['misses']}")
print(f"Hit rate: {stats['hit_rate']:.2f}%")
```

## Performance Targets

The system is designed to meet these performance targets:

| Operation | Target | Notes |
|-----------|--------|-------|
| Transaction submission | <100ms | Includes validation and pool addition |
| Block creation | <1s | For 100 transactions |
| State query | <50ms | With caching enabled |
| API response | <200ms (p95) | End-to-end response time |
| Policy lookup | <10ms | With cache hit |
| Claim lookup | <10ms | With cache hit |
| Fitness data lookup | <10ms | With cache hit |

## Optimization Best Practices

### 1. Enable Caching
Always enable caching in production:
```python
CACHE_ENABLED=True
CACHE_TTL_SECONDS=300
```

### 2. Use Appropriate TTL
- Short-lived data (fitness data): 5-10 minutes
- Medium-lived data (claims): 15-30 minutes
- Long-lived data (policies): 30-60 minutes

### 3. Invalidate Cache Appropriately
When data changes, invalidate the cache:
```python
policy_cache = get_policy_cache()
policy_cache.invalidate_policy("policy_123")
policy_cache.invalidate_holder_policies("holder_456")
```

### 4. Monitor Performance
Regularly run the profiling script to identify bottlenecks:
```bash
python scripts/profile.py
```

### 5. Database Connection Pooling
Configure appropriate connection pool size:
```python
CONNECTION_POOL_SIZE=10  # Adjust based on concurrency
```

### 6. Query Optimization
- Use indexed columns in WHERE clauses
- Avoid N+1 query problems
- Batch related queries

## Performance Tuning

### Increasing Cache TTL
For less frequently changing data, increase TTL:
```python
CACHE_TTL_SECONDS=600  # 10 minutes
```

### Increasing Connection Pool
For higher concurrency, increase pool size:
```python
CONNECTION_POOL_SIZE=20
```

### Disabling Caching
For development/testing, disable caching:
```python
CACHE_ENABLED=False
```

## Monitoring and Metrics

### Key Metrics to Monitor
1. **Cache Hit Rate**: Should be >80% in production
2. **Query Response Time**: Should be <50ms for cached queries
3. **Transaction Throughput**: Should be >100 transactions/second
4. **Block Creation Time**: Should be <1 second

### Logging Performance Data
The system logs performance metrics:
```
INFO - Cache statistics: {'hits': 1000, 'misses': 200, 'hit_rate': 83.33, 'cached_items': 50}
```

## Troubleshooting Performance Issues

### High Cache Miss Rate
- Increase cache TTL
- Check if cache is being invalidated too frequently
- Verify cache is enabled

### Slow Queries
- Check if indexes are being used
- Run EXPLAIN PLAN on slow queries
- Consider adding new indexes

### High Memory Usage
- Reduce cache TTL
- Reduce connection pool size
- Monitor cache size

### High CPU Usage
- Profile cryptographic operations
- Check for inefficient algorithms
- Consider batch operations

## Future Optimization Opportunities

1. **Redis Integration**: Replace in-memory cache with Redis for distributed caching
2. **Query Result Caching**: Cache frequently used query results
3. **Batch Processing**: Implement batch transaction processing
4. **Async Operations**: Use async/await for I/O operations
5. **Database Replication**: Implement read replicas for scaling
6. **Compression**: Compress large data structures
7. **Lazy Loading**: Load data on-demand instead of eagerly

## References

- [SQLAlchemy Performance](https://docs.sqlalchemy.org/en/14/faq/performance.html)
- [Python Profiling](https://docs.python.org/3/library/profile.html)
- [Caching Strategies](https://en.wikipedia.org/wiki/Cache_replacement_policies)
