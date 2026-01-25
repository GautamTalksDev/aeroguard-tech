# Badge Authentication System

## Overview

Compressed NFT badge system for access control. Badges are required for certain actions like `freeze_flow` and `escalate_to_human`.

## Badge Types

1. **Verified Analyst** - Required for:
   - `freeze_flow` - Pause signal processing
   - `escalate_to_human` - Escalate to human analyst
   - `analyze` - Perform analysis

2. **Verified Responder** - Required for:
   - `respond` - Respond to incidents

## API Endpoints

### Verify Badge

**POST** `/api/v1/auth/verify-badge`

```json
{
  "wallet_address": "WalletAddress...",
  "badge_type": "Verified Analyst"  // Optional
}
```

**Response:**
```json
{
  "wallet_address": "WalletAddress...",
  "has_badge": true,
  "badge_type_required": "Verified Analyst",
  "badge_types_owned": ["Verified Analyst"],
  "badges": [...],
  "verified": true,
  "mock": true,
  "timestamp": "2024-01-24T10:00:00Z"
}
```

### Check Action Authorization

**POST** `/api/v1/auth/check-action-auth`

```json
{
  "wallet_address": "WalletAddress...",
  "action": "freeze",
  "badge_type": "Verified Analyst"  // Optional
}
```

**Response:**
```json
{
  "authorized": true,
  "action": "freeze",
  "wallet": "WalletAddress...",
  "required_badge": "Verified Analyst",
  "has_badge": true,
  "badge_types_owned": ["Verified Analyst"],
  "reason": "Badge verified",
  "timestamp": "2024-01-24T10:00:00Z"
}
```

### Mint Badge

**POST** `/api/v1/auth/mint-badge`

```json
{
  "recipient_address": "WalletAddress...",
  "badge_type": "Verified Analyst",
  "metadata": {}  // Optional
}
```

**Response:**
```json
{
  "badge": {
    "badge_id": "badge_verified_analyst_1234567890",
    "badge_type": "Verified Analyst",
    "recipient": "WalletAddress...",
    "mint": "MockMint_badge_...",
    "compressed": true,
    "status": "minted",
    "transaction_signature": "mock_tx_...",
    "mock": true
  },
  "status": "minted"
}
```

### Get Wallet Badges

**GET** `/api/v1/auth/badges/{wallet_address}`

**Response:**
```json
{
  "wallet_address": "WalletAddress...",
  "badge_count": 1,
  "badges": [...]
}
```

## Integration with Function Calls

The `/api/v1/triage/function-call` endpoint now requires badge verification for `freeze_flow` and `escalate_to_human`:

```json
{
  "function_call": {
    "function_name": "freeze_flow",
    "parameters": {...}
  },
  "wallet_address": "WalletAddress..."
}
```

If badge is missing, returns HTTP 403:
```json
{
  "error": "Badge required",
  "action": "freeze_flow",
  "required_badge": "Verified Analyst",
  "reason": "Missing required badge: Verified Analyst",
  "wallet": "WalletAddress..."
}
```

## Mock Mode

When `SOLANA_MOCK=true` or `USE_MOCK_SOLANA=true`:
- Badge ownership is simulated
- No real Solana network calls
- Badges stored in memory
- Perfect for demos and testing

## Demo Badges

The system initializes with demo badges:
- `DemoAnalyst1111111111111111111111111` - Has "Verified Analyst" badge
- `DemoResponder1111111111111111111111111` - Has "Verified Responder" badge

## Usage Example

1. **Mint a badge:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/mint-badge \
  -H "Content-Type: application/json" \
  -d '{
    "recipient_address": "MyWalletAddress",
    "badge_type": "Verified Analyst"
  }'
```

2. **Verify badge:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/verify-badge \
  -H "Content-Type: application/json" \
  -d '{
    "wallet_address": "MyWalletAddress",
    "badge_type": "Verified Analyst"
  }'
```

3. **Call freeze with badge:**
```bash
curl -X POST http://localhost:8000/api/v1/triage/function-call \
  -H "Content-Type: application/json" \
  -d '{
    "function_call": {
      "function_name": "freeze_flow",
      "parameters": {
        "duration_seconds": 300,
        "reason": "High conflict detected"
      }
    },
    "wallet_address": "MyWalletAddress"
  }'
```

## Action-Badge Mapping

| Action | Required Badge |
|--------|---------------|
| `freeze` | Verified Analyst |
| `escalate` | Verified Analyst |
| `analyze` | Verified Analyst |
| `respond` | Verified Responder |

Actions not in the mapping don't require badges.

