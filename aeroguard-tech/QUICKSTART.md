# Quick Start Guide

## 1. Install Dependencies

```bash
# Root
npm install

# API
cd packages/api
pip install -r requirements.txt

# Dashboard
cd ../dashboard
npm install
```

## 2. Configure (Optional - Mock Mode Works Out of the Box)

Create `packages/api/.env`:

```env
# All features work in mock mode by default
USE_MOCK_GEMINI=true
USE_MOCK_MONGODB=true
USE_MOCK_SOLANA=true

# To use real services, set to false and provide keys:
# USE_MOCK_GEMINI=false
# GEMINI_API_KEY=your_key_here
# MONGODB_URI=mongodb+srv://...
```

## 3. Run

```bash
# From root directory
npm run dev
```

This starts:
- API on http://localhost:8000
- Dashboard on http://localhost:5173

## 4. Use the Dashboard

1. Open http://localhost:5173
2. Edit the decisions and signals JSON in the input panel
3. Click "Analyze Decisions"
4. View:
   - Uncertainty visualization
   - Competing signals network
   - What-if scenarios
   - Detailed explanations

## Example Decision Input

```json
{
  "decisions": [
    {
      "id": "1",
      "title": "Launch Product X",
      "description": "Launch new product in Q2"
    },
    {
      "id": "2",
      "title": "Expand to Region Y",
      "description": "Expand operations to new region"
    }
  ],
  "signals": [
    {
      "id": "s1",
      "type": "market",
      "value": 0.8
    },
    {
      "id": "s2",
      "type": "technical",
      "value": 0.6
    }
  ]
}
```

## API Testing

Visit http://localhost:8000/docs for interactive API documentation.

## Features Demonstrated

✅ **D3 Visualizations**
- Uncertainty charts with confidence overlays
- Force-directed network for competing signals
- What-if comparison charts

✅ **Gemini AI**
- Function calling (with fallback)
- Strict JSON schema validation
- Self-check pass
- Mock mode for reliable demos

✅ **MongoDB**
- Vector search (mock)
- Change streams (mock)
- TTL indexes
- Time-series collections

✅ **Solana**
- Compressed NFT badges (mock)
- Transfer hooks (mock)
- Blink cards (mock)

✅ **Explainability**
- Why ranked
- What conflicts
- What evidence missing
- Recommendations

