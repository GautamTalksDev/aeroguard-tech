# AeroGuard Advanced Features Mapping

| Category | Feature | What It Does | Screen/UI | API Endpoint |
|----------|---------|--------------|----------|--------------|
| **D3** | Uncertainty Visualization | Confidence vs uncertainty bars with error ranges, color-coded by uncertainty | Dashboard → Uncertainty card: bar chart with confidence overlay, error bars, tooltips | `POST /api/v1/decisions/analyze` → `uncertainty`, `confidence` per decision |
| **D3** | Competing Signals Graph | Force-directed network: nodes=signals, edges=conflicts, draggable | Dashboard → Competing Signals card: network graph, colored nodes, conflict edges | `POST /api/v1/decisions/analyze` → `competing_signals[]` with `conflicts_with` |
| **D3** | What-If Reprioritization | Base vs scenario comparison with ranking changes, arrows, impact | Dashboard → What-If card: side-by-side bars, change arrows, scenario input | `POST /api/v1/whatif/analyze` → `ranking_changes`, `whatif_explanation` |
| **Gemini** | Function Calling | Structured functions for AI reasoning (analyze_signals, calc_uncertainty) | Explanation Panel: structured outputs prove function calls | `POST /api/v1/decisions/analyze` → Uses `tools` with function declarations |
| **Gemini** | Strict JSON Schema | Validates all outputs, rejects non-conforming responses | Explanation Panel: structured data. Errors show validation failures | `POST /api/v1/triage/triage/request` → Validates `TriageResponse`, HTTP 422 if invalid |
| **Gemini** | Self-Check Pass | Validates/corrects outputs: all decisions included, scores in range | Explanation Panel: complete validated data, scores 0-100/0-1 | `POST /api/v1/decisions/analyze` → All decisions present, validated scores |
| **Gemini** | Multimodal | Text + image analysis support | API ready (no UI yet) | `POST /api/v1/decisions/analyze` → `multimodal_analyze()` accepts `image_data` |
| **MongoDB** | Vector Search | Semantic similarity search via embeddings | Powers recommendations (not visible) | `POST /api/v1/signals/vector-search` → Similar signals by embedding |
| **MongoDB** | Change Streams | Real-time data change monitoring | Powers real-time updates (not visible) | `GET /api/v1/signals/recent` → Uses `watch_changes()` internally |
| **MongoDB** | TTL Indexes | Auto-expiration: decisions 90d, signals 30d | Recent endpoints show non-expired only | `POST /api/v1/triage/signal/ingest` → TTL set, `GET /api/v1/signals/recent` → filtered |
| **MongoDB** | Time-Series | Optimized time-based storage/queries | Powers metrics (not visible) | `POST /api/v1/triage/signal/ingest` → Time-series collection, range queries |
| **Solana** | Transfer Hook | Token Extensions: validates transfers pre-execution | Badge transfers validated (not visible) | `POST /api/v1/solana/transfer-hook/setup` → Configures hook |
| **Solana** | Compressed NFT Badge | Merkle tree compressed badges for achievements | Badge metadata returned (not in UI) | `POST /api/v1/solana/badges/create` → `compressed: true`, `mint`, `tx_signature` |
| **Solana** | Blink Demo Card | Shareable action cards with URL/QR | Returns Blink data (not in UI) | `POST /api/v1/solana/blinks/create` → `blink_id`, `url`, `qr_code` |

## Quick Reference

**Dashboard URL:** http://localhost:5173  
**API Base:** http://localhost:8000  
**API Docs:** http://localhost:8000/docs

**Key Endpoints:**
- Decisions: `/api/v1/decisions/analyze`
- Triage: `/api/v1/triage/triage/request`
- Signals: `/api/v1/signals/vector-search`
- What-If: `/api/v1/whatif/analyze`
- Solana: `/api/v1/solana/badges/create`

