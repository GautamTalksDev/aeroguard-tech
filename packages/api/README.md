# AeroGuard API

FastAPI backend for AeroGuard decision-support system.

## Services

### GeminiService
- Function calling for structured analysis
- Strict JSON schema validation
- Self-check pass for output validation
- Multimodal support (text + image)
- Mock fallback enabled by default

### MongoDBService
- Atlas Vector Search for semantic similarity
- Change Streams for real-time updates
- TTL indexes for automatic cleanup
- Time-series collections for metrics
- Mock in-memory storage fallback

### SolanaService
- Token Extensions Transfer Hook
- Compressed NFT badge creation
- Blink demo card generation
- Full mock implementation

### ExplainabilityService
- Ranking rationale generation
- Conflict identification and explanation
- Evidence gap analysis
- What-if scenario comparison
- Actionable recommendations

## Running

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (optional)
cp .env.example .env
# Edit .env

# Run server
python -m uvicorn main:app --reload --port 8000
```

## API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

