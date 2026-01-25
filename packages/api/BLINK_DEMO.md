# Blink Demo Documentation

## Overview

Blink demo artifacts are Solana action cards that can be opened locally. They demonstrate "Approve Freeze Action" and "Donate to Mission" actions.

## Features

- **Local Display**: Blink cards can be opened in browser without posting to X
- **Two Action Types**:
  - `approve_freeze` - Approve Freeze Action
  - `donate_mission` - Donate to Mission
- **Mock Support**: Works in mock mode without real Solana network
- **UI Integration**: "Open Blink Demo" buttons in dashboard

## API Endpoints

### Generate Blink Payload

**POST** `/api/v1/blink/generate`

```json
{
  "action_type": "approve_freeze",
  "recipient": "WalletAddress...",  // Optional
  "metadata": {}  // Optional
}
```

**Response:**
```json
{
  "version": "1.0.0",
  "title": "Approve Freeze Action",
  "description": "Approve the freeze flow action for signal processing",
  "icon": "🛡️",
  "action": {
    "type": "approve_freeze",
    "label": "Approve Freeze",
    "recipient": null,
    "metadata": {}
  },
  "blink_id": "blink_approve_freeze_1234567890",
  "url": "https://blinks.solana.com/blink_approve_freeze_1234567890",
  "local_url": "/blink-demo.html?blink_id=blink_approve_freeze_1234567890",
  "created_at": "2024-01-24T10:00:00Z",
  "mock": true,
  "solana": {
    "network": "devnet",
    "transaction": {
      "type": "approve",
      "amount": 0,
      "mint": "SOL"
    }
  }
}
```

### Get Blink Demo HTML

**GET** `/api/v1/blink/demo/{action_type}`

Returns HTML page for the Blink card.

**Action Types:**
- `approve_freeze` - Approve Freeze Action card
- `donate_mission` - Donate to Mission card

### Get Blink Payload JSON

**GET** `/api/v1/blink/payload/{action_type}`

Returns JSON payload for the Blink card.

## UI Integration

The dashboard includes two buttons:
- **🛡️ Open Blink: Approve Freeze** - Opens approve freeze action card
- **💰 Open Blink: Donate Mission** - Opens donate mission action card

Buttons open Blink cards in a new window.

## Blink Card Features

- **Animated UI**: Smooth animations and transitions
- **Action Button**: Clickable action button
- **Mock Badge**: Shows "MOCK MODE" badge when in mock mode
- **Responsive**: Works on desktop and mobile
- **Local Execution**: No external dependencies

## Usage

### From Dashboard

1. Click "Open Blink: Approve Freeze" or "Open Blink: Donate Mission"
2. Blink card opens in new window
3. Click action button to execute (mock action)

### Direct API Call

```bash
# Get approve freeze demo
curl http://localhost:8000/api/v1/blink/demo/approve_freeze

# Get donate mission demo
curl http://localhost:8000/api/v1/blink/demo/donate_mission

# Get JSON payload
curl http://localhost:8000/api/v1/blink/payload/approve_freeze
```

### Programmatic Generation

```python
import requests

# Generate Blink payload
response = requests.post(
    "http://localhost:8000/api/v1/blink/generate",
    json={
        "action_type": "approve_freeze",
        "metadata": {"amount": 100}
    }
)
blink_payload = response.json()
```

## Action Types

### Approve Freeze (`approve_freeze`)

- **Title**: "Approve Freeze Action"
- **Description**: "Approve the freeze flow action for signal processing"
- **Icon**: 🛡️
- **Action**: Approves freeze_flow function call
- **Use Case**: Analyst approval for freezing signal processing

### Donate Mission (`donate_mission`)

- **Title**: "Donate to Mission"
- **Description**: "Support the AeroGuard mission with a donation"
- **Icon**: 💰
- **Action**: Processes donation transaction
- **Use Case**: Supporting the AeroGuard project

## Mock Mode

When `SOLANA_MOCK=true` or `USE_MOCK_SOLANA=true`:
- Blink cards show "MOCK MODE" badge
- Actions are simulated (alerts instead of real transactions)
- No real Solana network calls
- Perfect for demos

## Production Integration

In production, Blink cards would:
1. Connect to Solana wallet
2. Execute real transactions
3. Post to X/Twitter for sharing
4. Use real Solana network

## Styling

Blink cards feature:
- Gradient backgrounds
- Smooth animations
- Modern UI design
- Responsive layout
- Professional appearance

