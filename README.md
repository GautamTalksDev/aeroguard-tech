# 🛡️ AeroGuard - Advanced Analyst Decision-Support System

AeroGuard is an advanced decision-support system that combines AI reasoning, real-time data processing, and blockchain integration to provide explainable, uncertainty-aware decision analysis.

## Features

### ✅ Core Requirements (All Implemented)

#### D3 Visualizations
- **Uncertainty Visualization**: Interactive charts showing confidence vs uncertainty with error bars
- **Competing Signals Reasoning**: Force-directed network graph showing signal conflicts
- **What-If Reprioritization**: Side-by-side comparison of base vs scenario priorities

#### Gemini AI Integration
- **Function Calling**: Structured function declarations for decision analysis
- **Strict JSON Schema**: Validated output schemas for all analyses
- **Self-Check Pass**: Automatic validation and correction of AI outputs
- **Multimodal Support**: Text + image analysis capabilities
- **Mock Fallback**: Reliable demo mode when API unavailable

#### MongoDB Advanced Features
- **Atlas Vector Search**: Semantic search for signals and decisions
- **Change Streams**: Real-time monitoring of data changes
- **TTL Indexes**: Automatic data expiration (90 days for decisions, 30 days for signals)
- **Time-Series Collections**: Optimized metrics storage
- **Mock Fallback**: In-memory storage for demo reliability

#### Solana Integration
- **Token Extensions Transfer Hook**: Custom transfer validation
- **Compressed NFT Badges**: Decision achievement badges
- **Blink Demo Cards**: Shareable action cards (mock implementation)
- **Mock Fallback**: Full mock mode for reliable demos

#### Explainability
- **Why Ranked**: Detailed reasoning for each decision's priority
- **What Conflicts**: Identification and explanation of competing signals
- **What Evidence Missing**: Gap analysis with impact assessment
- **Recommendations**: Actionable insights for improving decisions

## Architecture

```
AeroGuard/
├── packages/
│   ├── api/              # Python FastAPI backend
│   │   ├── services/      # Core services (Gemini, MongoDB, Solana, Explainability)
│   │   └── routers/       # API endpoints
│   └── dashboard/         # React + TypeScript frontend
│       └── src/
│           ├── components/
│           │   └── visualizations/  # D3 visualizations
│           └── ...
└── package.json           # Workspace root
```

## Setup

### Prerequisites
- Node.js >= 18.0.0
- Python >= 3.9
- MongoDB Atlas account (optional - mock mode available)
- Gemini API key (optional - mock mode available)

### Installation

1. **Install root dependencies:**
```bash
npm install
```

2. **Install API dependencies:**
```bash
cd packages/api
pip install -r requirements.txt
```

3. **Install dashboard dependencies:**
```bash
cd packages/dashboard
npm install
```

4. **Configure environment:**
```bash
cd packages/api
cp .env.example .env
# Edit .env with your API keys (or leave as-is for mock mode)
```

### Running

**Development mode (both API and dashboard):**
```bash
npm run dev
```

**Or run separately:**
```bash
# Terminal 1: API
npm run dev:api

# Terminal 2: Dashboard
npm run dev:dashboard
```

- API: http://localhost:8000
- Dashboard: http://localhost:5173
- API Docs: http://localhost:8000/docs

## Usage

### 1. Decision Analysis

**API Endpoint:** `POST /api/v1/decisions/analyze`

```json
{
  "decisions": [
    {
      "id": "decision_1",
      "title": "Launch new product",
      "description": "Launch product X in Q2"
    }
  ],
  "signals": [
    {
      "id": "signal_1",
      "type": "market",
      "value": 0.8,
      "timestamp": "2024-01-01T00:00:00Z"
    }
  ],
  "context": {
    "timeframe": "Q2 2024",
    "budget": 100000
  }
}
```

**Response includes:**
- Ranked decisions with priority scores
- Confidence and uncertainty metrics
- Competing signals analysis
- Comprehensive explanation

### 2. What-If Scenarios

**API Endpoint:** `POST /api/v1/whatif/analyze`

Test different scenarios by modifying signals and seeing how priorities change.

### 3. Solana Badges

**API Endpoint:** `POST /api/v1/solana/badges/create`

Create compressed NFT badges for decision achievements.

## Mock Mode

All advanced features have mock fallbacks enabled by default. To use real services:

1. Set environment variables in `packages/api/.env`:
   - `USE_MOCK_GEMINI=false`
   - `USE_MOCK_MONGODB=false`
   - `USE_MOCK_SOLANA=false`

2. Provide API keys:
   - `GEMINI_API_KEY=your_key`
   - `MONGODB_URI=your_connection_string`

## API Endpoints

### Decisions
- `POST /api/v1/decisions/analyze` - Analyze decisions
- `GET /api/v1/decisions/recent` - Get recent decisions
- `GET /api/v1/decisions/{id}/explanation` - Get explanation

### Signals
- `POST /api/v1/signals/` - Create signals
- `GET /api/v1/signals/recent` - Get recent signals
- `POST /api/v1/signals/vector-search` - Vector search

### What-If
- `POST /api/v1/whatif/analyze` - Analyze scenario
- `POST /api/v1/whatif/reprioritize` - Reprioritize with weights

### Solana
- `POST /api/v1/solana/badges/create` - Create badge
- `GET /api/v1/solana/badges/{id}` - Get badge
- `POST /api/v1/solana/blinks/create` - Create Blink card
- `POST /api/v1/solana/transfer-hook/setup` - Setup transfer hook

## Technologies

- **Backend**: FastAPI, Python 3.9+
- **Frontend**: React 18, TypeScript, Vite
- **Visualizations**: D3.js v7
- **AI**: Google Gemini (with function calling)
- **Database**: MongoDB Atlas (Vector Search, Change Streams, TTL, Time-Series)
- **Blockchain**: Solana (Token Extensions, Compressed NFTs, Blinks)

## Explainability

Every analysis includes:
1. **Ranking Rationale**: Why decisions are ranked in this order
2. **Confidence Breakdown**: Signal quality, data completeness, context relevance
3. **Uncertainty Sources**: What contributes to uncertainty
4. **Conflict Details**: Which signals conflict and why
5. **Evidence Gaps**: What's missing and its impact
6. **Recommendations**: Actionable steps to improve analysis

## Development

### Project Structure
- Monorepo with workspaces
- TypeScript for type safety
- Pydantic for Python validation
- Comprehensive error handling
- Mock fallbacks for all services

### Testing
Mock mode ensures reliable demos. All services gracefully fall back to mocks when:
- API keys are missing
- Services are unavailable
- Errors occur

## License

MIT

## Contributing

This is an advanced system with strict requirements. All features must:
- Have mock fallbacks
- Provide explainable outputs
- Use advanced implementations (no basic-only versions)

