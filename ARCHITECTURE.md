# AeroGuard Architecture

## System Overview

AeroGuard is a monorepo with two main packages:
1. **API** (Python FastAPI) - Backend services and endpoints
2. **Dashboard** (React + TypeScript) - Frontend with D3 visualizations

## Component Details

### Backend Services

#### 1. GeminiService (`services/gemini_service.py`)
- **Function Calling**: Declares functions for signal analysis and uncertainty calculation
- **Strict JSON Schema**: Validates all outputs against predefined schemas
- **Self-Check Pass**: Validates and corrects AI outputs before returning
- **Multimodal**: Supports text + image analysis
- **Mock Fallback**: Generates realistic mock data when API unavailable

#### 2. MongoDBService (`services/mongodb_service.py`)
- **Atlas Vector Search**: Semantic similarity search (with mock fallback)
- **Change Streams**: Real-time data change monitoring
- **TTL Indexes**: Automatic data expiration (decisions: 90 days, signals: 30 days)
- **Time-Series Collections**: Optimized for time-based metrics
- **Mock Storage**: In-memory storage for demo reliability

#### 3. SolanaService (`services/solana_service.py`)
- **Token Extensions Transfer Hook**: Custom transfer validation
- **Compressed NFT Badges**: Decision achievement badges
- **Blink Demo Cards**: Shareable action cards
- **Full Mock**: All features work in mock mode

#### 4. ExplainabilityService (`services/explainability_service.py`)
- **Ranking Rationale**: Explains why decisions are ranked
- **Conflict Analysis**: Identifies and explains competing signals
- **Evidence Gap Analysis**: Lists missing evidence with impact assessment
- **What-If Explanations**: Compares base vs scenario results
- **Recommendations**: Actionable insights

### API Endpoints

#### Decisions Router (`routers/decisions.py`)
- `POST /api/v1/decisions/analyze` - Main analysis endpoint
- `GET /api/v1/decisions/recent` - Recent decisions
- `GET /api/v1/decisions/{id}/explanation` - Decision explanation

#### Signals Router (`routers/signals.py`)
- `POST /api/v1/signals/` - Create signals
- `GET /api/v1/signals/recent` - Recent signals
- `POST /api/v1/signals/vector-search` - Vector search

#### What-If Router (`routers/whatif.py`)
- `POST /api/v1/whatif/analyze` - Analyze scenario
- `POST /api/v1/whatif/reprioritize` - Reprioritize with weights

#### Solana Router (`routers/solana_badges.py`)
- `POST /api/v1/solana/badges/create` - Create badge
- `GET /api/v1/solana/badges/{id}` - Get badge
- `POST /api/v1/solana/blinks/create` - Create Blink
- `POST /api/v1/solana/transfer-hook/setup` - Setup hook

### Frontend Components

#### Dashboard (`components/Dashboard.tsx`)
- Main application component
- Manages state and API calls
- Coordinates visualizations

#### Visualizations

1. **UncertaintyVisualization** (`components/visualizations/UncertaintyVisualization.tsx`)
   - Bar chart with uncertainty and confidence
   - Error bars showing range
   - Color-coded by uncertainty level
   - Interactive tooltips

2. **CompetingSignalsVisualization** (`components/visualizations/CompetingSignalsVisualization.tsx`)
   - Force-directed network graph
   - Nodes sized by signal strength
   - Color-coded by direction (positive/negative/neutral)
   - Links show conflicts
   - Draggable nodes

3. **WhatIfVisualization** (`components/visualizations/WhatIfVisualization.tsx`)
   - Side-by-side bar comparison
   - Arrows showing priority changes
   - Scenario input interface
   - Impact summary

#### ExplanationPanel (`components/ExplanationPanel.tsx`)
- Displays ranking rationale
- Shows conflict details
- Lists evidence gaps
- Provides recommendations

## Data Flow

1. **User Input** → Dashboard receives decisions and signals
2. **API Call** → POST to `/api/v1/decisions/analyze`
3. **Gemini Analysis** → AI analyzes with function calling
4. **MongoDB Storage** → Signals and decisions stored
5. **Explainability** → Explanation service generates rationale
6. **Response** → Ranked decisions + explanation returned
7. **Visualization** → D3 renders charts and networks
8. **Display** → User sees results with full explainability

## Mock Fallback Strategy

All services check for:
1. Environment variable (`USE_MOCK_*`)
2. API key availability
3. Service connectivity

If any check fails, service automatically uses mock implementation.

## Key Design Decisions

1. **Mock-First**: All features work without external dependencies
2. **Explainability-First**: Every output includes reasoning
3. **Schema Validation**: Strict JSON schemas for all AI outputs
4. **Error Handling**: Graceful degradation to mocks
5. **Type Safety**: TypeScript + Pydantic for validation

## Technology Stack

- **Backend**: Python 3.9+, FastAPI, Motor (async MongoDB), Solana SDK
- **Frontend**: React 18, TypeScript, D3.js v7, Vite
- **AI**: Google Gemini (with function calling)
- **Database**: MongoDB Atlas (Vector Search, Change Streams)
- **Blockchain**: Solana (Token Extensions, Compressed NFTs)

