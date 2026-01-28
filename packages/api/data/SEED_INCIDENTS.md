# Seed Incidents Data

## Overview

This seed script creates 3 incidents with 8+ signals each, demonstrating different scenarios:

1. **High Conflict Incident** - Conflicting login anomaly vs scheduled maintenance
2. **Low Confidence Incident** - Consistent but low confidence signals needing evidence
3. **Scam Attempt Incident** - Suspicious donation attempt with untrusted source

## Running the Seed Script

```bash
cd packages/api
python data/seed_incidents.py
```

## Incident Details

### 1. Conflicting Login Anomaly vs Scheduled Maintenance
**Incident ID:** `inc_conflict_001`

**Characteristics:**
- High conflict score: 0.85
- Low confidence: 0.45 (due to conflict)
- 8 signals total:
  - 3 security signals (high value, high trust)
  - 5 operational signals (negative value, indicating maintenance)

**Signals:**
- `sig_security_001`: Unusual login pattern (value: 0.9, trust: 0.95)
- `sig_security_002`: Multiple failed attempts (value: 0.85, trust: 0.95)
- `sig_security_003`: Suspicious activity (value: 0.8, trust: 0.9)
- `sig_ops_001`: Scheduled maintenance (value: -0.7, trust: 0.85)
- `sig_ops_002`: Maintenance notification (value: -0.6, trust: 0.85)
- `sig_ops_003`: System maintenance (value: -0.5, trust: 0.8)
- `sig_ops_004`: Maintenance activity (value: -0.4, trust: 0.8)
- `sig_ops_005`: Maintenance complete (value: -0.3, trust: 0.85)

**Missing Evidence:**
- Correlation analysis between security alerts and maintenance logs

### 2. Consistent but Low Confidence Signals
**Incident ID:** `inc_lowconf_002`

**Characteristics:**
- Low conflict score: 0.2
- Low confidence: 0.35 (needs evidence)
- 8 signals total:
  - 3 market signals (medium value, medium trust)
  - 2 technical signals (medium value, medium-high trust)
  - 2 sentiment signals (low value, low trust)
  - 1 financial signal (medium value, high trust)

**Signals:**
- `sig_market_001`: Volume spike (value: 0.4, trust: 0.7)
- `sig_market_002`: Price movement (value: 0.35, trust: 0.7)
- `sig_market_003`: Trend analysis (value: 0.38, trust: 0.65)
- `sig_technical_001`: RSI level (value: 0.42, trust: 0.75)
- `sig_technical_002`: MACD signal (value: 0.4, trust: 0.75)
- `sig_sentiment_001`: Sentiment score (value: 0.35, trust: 0.6)
- `sig_sentiment_002`: Sentiment score (value: 0.32, trust: 0.6)
- `sig_financial_001`: Liquidity ratio (value: 0.38, trust: 0.8)

**Missing Evidence:**
- Historical patterns for similar signal combinations
- External market data and news

### 3. Scam Donation Attempt
**Incident ID:** `inc_scam_003`

**Characteristics:**
- Medium conflict score: 0.3
- Medium-high confidence: 0.7 (clear scam indicators)
- 8 signals total:
  - 3 security signals (high value, high trust)
  - 2 financial signals (medium-high value, high trust)
  - 2 custom signals (high value, low trust - suspicious source)
  - 1 regulatory signal (medium-high value, high trust)

**Signals:**
- `sig_security_004`: Suspicious transaction (value: 0.85, trust: 0.9)
- `sig_security_005`: Known scam wallet (value: 0.8, trust: 0.9)
- `sig_security_006`: Wallet reputation low (value: 0.75, trust: 0.85)
- `sig_financial_002`: Donation attempt (value: 0.7, trust: 0.8)
- `sig_financial_003`: Suspicious pattern (value: 0.65, trust: 0.8)
- `sig_custom_001`: Suspicious source (value: 0.8, trust: 0.4) ⚠️ Low trust
- `sig_custom_002`: Suspicious source (value: 0.75, trust: 0.4) ⚠️ Low trust
- `sig_regulatory_001`: Sanctions list flagged (value: 0.7, trust: 0.9)

**Wallet Address:** `7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU` (suspicious)

**Missing Evidence:**
- Additional wallet verification and transaction history

## Signal Sources and Trust Scores

### High Trust Sources (0.8-0.95)
- `security_monitor`: 0.95
- `fraud_detection`: 0.9
- `intrusion_detection`: 0.9
- `compliance_monitor`: 0.9
- `ops_team`: 0.85
- `wallet_analysis`: 0.85
- `financial_data`: 0.8
- `transaction_monitor`: 0.8
- `system_logs`: 0.8

### Medium Trust Sources (0.6-0.79)
- `market_data_feed`: 0.7
- `technical_analysis`: 0.75
- `sentiment_engine`: 0.6
- `market_analytics`: 0.65

### Low Trust Sources (<0.6)
- `source_reputation_db`: 0.4 ⚠️ Suspicious source

## Usage

After seeding, you can:

1. **Query incidents:**
   ```bash
   GET /api/v1/incidents/inc_conflict_001
   ```

2. **Find similar incidents:**
   ```bash
   GET /api/v1/incidents/inc_conflict_001/similar?k=5
   ```

3. **Create triage request:**
   ```bash
   POST /api/v1/triage/triage/request
   {
     "request_id": "triage_seed_001",
     "signals": [...signals from incident...],
     "context": {...}
   }
   ```

## Data Structure

Each incident includes:
- Incident metadata (ID, title, description)
- Priority, conflict, and confidence scores
- 8+ signals with mixed sources and trust scores
- Missing evidence recommendations
- Vector embeddings for similarity search

