# Solana Control Layer

## Overview

This module provides on-chain operations for controlling the donation flow on Solana. It's structured for easy replacement with real Transfer Hook / program calls.

## Features

✅ **Freeze Donation Flow**: Freeze donation flow on-chain (or mock)
✅ **Deterministic Mock TX IDs**: Generate consistent transaction IDs for testing
✅ **Decision Log Integration**: Automatically writes decision log entries
✅ **Production-Ready Structure**: Easy to replace with real Solana program calls
✅ **Mock Mode Support**: Works without Solana connection

## Files

### `solana_control.py`
Main control module with:
- `SolanaControl`: Control class
- `SolanaControlError`: Custom exception
- `freeze_donation_flow()`: Convenience function

## Usage

### Freeze Donation Flow

```python
from src.chain import freeze_donation_flow

# Freeze donation flow
result = await freeze_donation_flow(
    incident_id="inc_001",
    reason="Consensus verified freeze",
    actor="system"
)

print(f"Transaction ID: {result['tx_id']}")
print(f"Status: {result['status']}")  # "mocked" or "confirmed"
```

### Using Control Directly

```python
from src.chain import SolanaControl

control = SolanaControl()
result = await control.freeze_donation_flow(
    incident_id="inc_001",
    reason="High risk incident",
    actor="analyst_123"
)
```

## API Reference

### `freeze_donation_flow(incident_id, reason, actor)`

Freezes donation flow and writes decision log entry.

**Parameters:**
- `incident_id` (str): Incident identifier
- `reason` (str): Reason for freeze
- `actor` (str): Actor identifier (default: "system")

**Returns:**
```python
{
    "tx_id": "mock_abc123...",
    "status": "mocked",  # or "confirmed" in real mode
    "incident_id": "inc_001",
    "reason": "...",
    "actor": "system",
    "timestamp": "2024-01-24T10:30:00Z",
    "program_id": "FreezeDonationFlow...",
    "network": "mainnet-beta",
    "mock": True
}
```

## Mock Mode

In mock mode:
- Generates deterministic transaction IDs
- Status is set to `"mocked"`
- No actual Solana transaction is sent
- Decision log entry includes `status="mocked"`

### Deterministic Transaction IDs

Mock transaction IDs are generated deterministically from:
- `incident_id`
- `reason`
- `actor`
- `timestamp`

Same inputs = same transaction ID (useful for testing).

## Decision Log Integration

When `freeze_donation_flow()` is called, it automatically writes a decision log entry with:
- `actionType`: "freeze"
- `modelMeta`: Service metadata (tx_id, status, program_id)
- `details.solana_transaction`: Full transaction details including:
  - `tx_signature`: Transaction ID
  - `status`: "mocked" or "confirmed"
  - `block_time`: Unix timestamp
  - `program_id`: Program ID
  - `network`: Network name

## Production Implementation

The code is structured for easy replacement with real Solana program calls:

### Current Structure

```python
async def _call_real_solana_program(...):
    # TODO: Implement real Solana program call
    # Placeholder with example structure
```

### Real Implementation Example

```python
from solders.keypair import Keypair
from solana.rpc.async_api import AsyncClient
from solana.transaction import Transaction

async def _call_real_solana_program(self, incident_id, reason, actor):
    # Load wallet
    wallet = Keypair.from_base58_string(config.SOLANA_WALLET_SECRET)
    
    # Build freeze instruction
    instruction = build_freeze_instruction(
        program_id=self.FREEZE_PROGRAM_ID,
        incident_id=incident_id,
        reason=reason,
        actor=actor
    )
    
    # Create and sign transaction
    transaction = Transaction()
    transaction.add(instruction)
    transaction.sign(wallet)
    
    # Send and confirm
    client = AsyncClient(self.rpc_url)
    signature = await client.send_transaction(transaction)
    confirmation = await client.confirm_transaction(signature)
    
    return {
        "tx_id": str(signature),
        "status": "confirmed" if confirmation else "pending",
        "slot": confirmation.slot if confirmation else None
    }
```

## Transfer Hook Integration

For Transfer Hook integration:

1. **Replace `_call_real_solana_program()`** with Transfer Hook call
2. **Update `FREEZE_PROGRAM_ID`** with real program ID
3. **Implement hook instruction building**
4. **Handle hook validation responses**

## Configuration

Uses configuration from `config.py`:
- `SOLANA_RPC_URL`: Solana RPC endpoint
- `SOLANA_NETWORK`: Network name (mainnet-beta, devnet, etc.)
- `USE_MOCK_SOLANA`: Enable mock mode (default: true)
- `SOLANA_WALLET_SECRET`: Wallet private key (for real mode)

## Testing

Run the test script:

```bash
cd packages/api
python src/chain/_test_solana_control.py
```

## Endpoint Integration

The `/incidents/:id/actions/freeze` endpoint uses this module:

```python
from src.chain import freeze_donation_flow

# In freeze endpoint:
freeze_result = await freeze_donation_flow(
    incident_id=incident_id,
    reason=freeze_reason,
    actor="system"
)
```

The decision log is automatically written by `freeze_donation_flow()`, so no additional logging is needed in the endpoint.

