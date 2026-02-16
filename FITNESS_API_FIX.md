# Fitness API 500 Error Fix

## Problem
The fitness endpoint was returning a 500 Internal Server Error with the message:
```
Transaction.__init__() missing 1 required positional argument: 'nonce'
```

## Root Cause
The `Transaction` class requires a `nonce` parameter for replay protection, but the fitness endpoint was not providing it when creating transactions. The nonce must be:
1. Unique per sender
2. Sequentially incremented for each transaction from that sender
3. Validated by the blockchain to prevent replay attacks

## Solution
Updated `/private-blockchain/app/api/fitness.py` to:

1. **Get the next nonce for the sender** from the blockchain's account_nonces tracking:
   ```python
   current_nonce = blockchain.account_nonces.get(request.sender, -1)
   next_nonce = current_nonce + 1
   ```

2. **Pass the nonce when creating the Transaction**:
   ```python
   tx = Transaction(
       sender=request.sender,
       nonce=next_nonce,  # ← Added this
       action=TransactionAction.UPDATE_FITNESS_DATA,
       data={...}
   )
   ```

3. **Use fresh database sessions** for each request to avoid stale connections:
   ```python
   db = SessionLocal()
   try:
       state_manager = StateManager(db)
       # ... process request ...
   finally:
       db.close()
   ```

## Changes Made

### File: `/private-blockchain/app/api/fitness.py`

**Endpoints Updated:**
- `POST /api/v1/fitness` - submit_fitness_data
- `GET /api/v1/fitness/{user_id}` - get_fitness_data
- `GET /api/v1/fitness/{user_id}/recent` - get_recent_fitness_data
- `GET /api/v1/fitness/{user_id}/metrics` - get_wellness_metrics
- `GET /api/v1/fitness/{user_id}/discount` - get_discount

**Key Changes:**
1. Added nonce calculation before creating Transaction
2. Removed dependency injection of StateManager (now created fresh per request)
3. Added proper database session management with try/finally blocks
4. Added `pointsAwarded` to response for frontend feedback

## Testing
To test the fix:

1. Connect wallet in frontend
2. Click "Award Points" button
3. Should see success message: "✓ Wellness points awarded!"
4. Premium adjustment section should appear
5. Can now submit claims

## Related Files
- Frontend: `healthchain-frontend/src/pages/PatientDashboard.jsx`
- Frontend: `healthchain-frontend/src/contexts/ContractsContext.jsx`
- Backend: `private-blockchain/core/transaction.py`
- Backend: `private-blockchain/core/blockchain.py`
