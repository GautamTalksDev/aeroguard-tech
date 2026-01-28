# Solana Token Extensions Transfer Hook Demo

Advanced demo of Solana Token Extensions with Transfer Hook enforcement for whitelist/deny list.

## Features

- **Transfer Hook**: Enforces whitelist or deny list on token transfers
- **Whitelist Mode**: Only whitelisted addresses can receive funds
- **Deny List Mode**: Blocked addresses cannot receive funds
- **Mock Mode**: Simulates behavior without real Solana network
- **JSON Output**: Results in JSON format for backend consumption

## Setup

```bash
cd packages/solana-demo
npm install
```

## Environment Variables

- `SOLANA_MOCK=true` - Enable mock mode (default: false)
- `SOLANA_RPC_URL` - Solana RPC endpoint (default: devnet)
- `OUTPUT_FILE` - Output JSON file path (default: result.json)

## Usage

### 1. Setup Whitelist/Deny List

**Whitelist Mode:**
```bash
npm run setup-whitelist -- \
  --mode=whitelist \
  --addresses="Address1,Address2,Address3" \
  --token-mint=EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
```

**Deny List Mode:**
```bash
npm run setup-whitelist -- \
  --mode=deny_list \
  --addresses="SuspiciousAddress1,SuspiciousAddress2" \
  --token-mint=EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
```

**Mock Mode:**
```bash
SOLANA_MOCK=true npm run setup-whitelist -- \
  --mode=whitelist \
  --addresses="Address1,Address2"
```

### 2. Attempt Transfer

```bash
npm run attempt-transfer -- \
  --from=YourAddress \
  --to=RecipientAddress \
  --amount=100.0 \
  --token-mint=EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v
```

**Mock Mode:**
```bash
SOLANA_MOCK=true npm run attempt-transfer -- \
  --from=Address1 \
  --to=Address2 \
  --amount=50.0
```

## Output Format

### Setup Result (`whitelist_setup_result.json`)

```json
{
  "success": true,
  "mode": "whitelist",
  "addresses": ["Address1", "Address2"],
  "token_mint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
  "transfer_hook_program": "ProgramId...",
  "whitelist_account": "AccountId...",
  "transaction_signature": "tx_signature...",
  "mock": false,
  "timestamp": "2024-01-24T10:00:00Z"
}
```

### Transfer Result (`transfer_result.json`)

**Allowed Transfer:**
```json
{
  "success": true,
  "allowed": true,
  "reason": "Address is whitelisted",
  "from": "FromAddress",
  "to": "ToAddress",
  "amount": 100.0,
  "token_mint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
  "transaction_signature": "tx_signature...",
  "transfer_hook_validation": {
    "mode": "whitelist",
    "address_checked": "ToAddress",
    "result": "allowed",
    "reason": "Address is whitelisted"
  },
  "mock": false,
  "timestamp": "2024-01-24T10:00:00Z"
}
```

**Denied Transfer:**
```json
{
  "success": false,
  "allowed": false,
  "reason": "Address ToAddress is not in whitelist",
  "from": "FromAddress",
  "to": "ToAddress",
  "amount": 100.0,
  "token_mint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
  "transfer_hook_validation": {
    "mode": "whitelist",
    "address_checked": "ToAddress",
    "result": "denied",
    "reason": "Address ToAddress is not in whitelist"
  },
  "mock": false,
  "timestamp": "2024-01-24T10:00:00Z"
}
```

## Transfer Hook Logic

### Whitelist Mode
- Only addresses in the whitelist can receive transfers
- All other addresses are denied
- Use case: Vendor-only payments, authorized recipients

### Deny List Mode
- Addresses in the deny list cannot receive transfers
- All other addresses are allowed
- Use case: Blocking suspicious addresses, known bad actors

## Mock Mode

When `SOLANA_MOCK=true`:
- No real Solana network calls
- Simulates transfer hook validation
- Saves state to `mock_whitelist_state.json`
- Returns mock transaction signatures
- Perfect for testing and demos

## Integration with Backend

The JSON output can be consumed by the backend API:

```python
import json

# Read transfer result
with open('transfer_result.json') as f:
    result = json.load(f)

if result['allowed'] and result['success']:
    # Process successful transfer
    tx_sig = result['transaction_signature']
    # Store in database, update balances, etc.
else:
    # Handle denied transfer
    reason = result['reason']
    # Log denial, notify user, etc.
```

## Example Workflow

1. **Setup whitelist:**
   ```bash
   SOLANA_MOCK=true npm run setup-whitelist -- \
     --mode=whitelist \
     --addresses="Vendor1,Vendor2,Vendor3"
   ```

2. **Attempt transfer to whitelisted address:**
   ```bash
   SOLANA_MOCK=true npm run attempt-transfer -- \
     --from=User1 \
     --to=Vendor1 \
     --amount=100.0
   ```
   ✅ Should succeed

3. **Attempt transfer to non-whitelisted address:**
   ```bash
   SOLANA_MOCK=true npm run attempt-transfer -- \
     --from=User1 \
     --to=UnknownAddress \
     --amount=100.0
   ```
   ❌ Should be denied

## Notes

- Mock mode is perfect for demos and testing
- Real mode requires proper Solana setup (keypairs, RPC, etc.)
- Transfer hook program must be deployed for real usage
- State is persisted in JSON files for mock mode

