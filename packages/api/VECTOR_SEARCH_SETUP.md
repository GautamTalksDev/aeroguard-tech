# Atlas Vector Search Setup Guide

## Current Implementation

The system uses **deterministic mock embeddings** by default. This allows the API to work immediately without requiring embedding models, while maintaining the same interface for when real embeddings are enabled.

## How It Works

### Mock Embeddings (Default)
- **Deterministic:** Same text always produces the same embedding
- **Hash-based:** Uses SHA256 hash of text as seed for random vector generation
- **Normalized:** Vectors are normalized for proper cosine similarity
- **Dimension:** 384 (standard embedding dimension)

### Real Embeddings (Optional)
- Uses `sentence-transformers` library
- Default model: `all-MiniLM-L6-v2` (384 dimensions)
- Can be configured via environment variable

## API Endpoint

### GET /api/v1/incidents/{incident_id}/similar?k=5

**Description:** Find similar incidents using vector search

**Parameters:**
- `incident_id` (path): ID of the incident to find similar ones for
- `k` (query, default=5): Number of similar incidents to return (1-20)

**Response:**
```json
{
  "query_incident_id": "inc_001",
  "embedding_text": "Market volatility hypothesis signal_001 signal_002",
  "similar_incidents": [
    {
      "incident_id": "inc_002",
      "similarity_score": 0.8542,
      "explanation": "Similarity score: 85%. Both incidents share similar hypothesis patterns. Share 2 common signal(s). Similar priority levels.",
      "priority_score": 75,
      "conflict_score": 0.3,
      "hypotheses": [...],
      "key_signals": [...]
    }
  ],
  "count": 5
}
```

## Enabling Real Embeddings

### Step 1: Install Dependencies

The `sentence-transformers` package is already in `requirements.txt`. Install it:

```bash
pip install sentence-transformers
```

### Step 2: Set Environment Variable

Add to `.env` file:

```env
USE_REAL_EMBEDDINGS=true
EMBEDDING_MODEL=all-MiniLM-L6-v2  # Optional, this is the default
```

### Step 3: Set Up Atlas Vector Search Index

1. **Go to MongoDB Atlas UI**
2. **Navigate to:** Database → Collections → `incidents`
3. **Create Vector Search Index:**
   - Index Name: `incident_vector_index`
   - Database: `aeroguard`
   - Collection: `incidents`
   - Vector Field: `embedding`
   - Dimensions: `384` (or match your model)
   - Similarity Function: `cosineSimilarity`

**Index Definition (JSON):**
```json
{
  "fields": [
    {
      "type": "vector",
      "path": "embedding",
      "numDimensions": 384,
      "similarity": "cosineSimilarity"
    }
  ]
}
```

### Step 4: Restart API

```bash
npm run dev:api
```

The system will automatically:
- Use real embeddings for new incidents
- Use Atlas Vector Search when available
- Fall back to cosine similarity if vector search fails
- Fall back to mock embeddings if model unavailable

## Embedding Generation

Embeddings are generated from:
```
"hypotheses + key signals"
```

**Text Construction:**
1. Extract all hypothesis descriptions
2. Extract all signal IDs/descriptions
3. Combine into single text string
4. Generate embedding from combined text

**Example:**
- Hypotheses: `["Market volatility", "Technical reversal"]`
- Signals: `["sig_001", "sig_002"]`
- Embedding Text: `"Market volatility Technical reversal sig_001 sig_002"`

## Storage

Embeddings are stored in the `incidents` collection:

```json
{
  "incident_id": "inc_001",
  "hypotheses": [...],
  "key_signals": [...],
  "embedding": [0.123, -0.456, ...],  // 384-dimensional vector
  "embedding_text": "Market volatility sig_001 sig_002",
  "embedding_updated_at": "2024-01-24T10:00:00Z"
}
```

## Fallback Behavior

The system gracefully handles missing components:

1. **Atlas Vector Search unavailable** → Uses cosine similarity on all incidents
2. **Embedding model unavailable** → Uses deterministic mock embeddings
3. **No embedding for incident** → Generates on-the-fly and stores it

## Testing

### Test with Mock Embeddings (Default)
```bash
curl http://localhost:8000/api/v1/incidents/inc_001/similar?k=5
```

### Test with Real Embeddings
1. Set `USE_REAL_EMBEDDINGS=true`
2. Create an incident:
```bash
curl -X POST http://localhost:8000/api/v1/incidents/ \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "inc_001",
    "hypotheses": [{"description": "Market volatility"}],
    "key_signals": ["sig_001", "sig_002"]
  }'
```
3. Find similar:
```bash
curl http://localhost:8000/api/v1/incidents/inc_001/similar?k=5
```

## Performance Notes

- **Mock embeddings:** Instant (hash-based)
- **Real embeddings:** ~50-100ms per embedding (first time, then cached)
- **Vector search:** ~10-50ms with Atlas index
- **Cosine similarity fallback:** ~100-500ms depending on collection size

## Model Options

You can use different embedding models by setting `EMBEDDING_MODEL`:

- `all-MiniLM-L6-v2` (default): 384 dims, fast, good quality
- `all-mpnet-base-v2`: 768 dims, slower, better quality
- `paraphrase-MiniLM-L6-v2`: 384 dims, optimized for similarity

**Note:** If you change the model, you'll need to:
1. Update Atlas index dimensions
2. Regenerate embeddings for existing incidents

