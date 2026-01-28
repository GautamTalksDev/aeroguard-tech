# Generate Incidents from CSV Datasets

## Quick Start

To generate incidents from your CSV test files (`SOC_challenge_datasheet_1.csv` and `SOC_challenge_datasheet_2.csv`):

### Step 1: Start the API Server

```bash
cd packages/api
python -m uvicorn main:app --reload --port 8000
```

### Step 2: Run the CSV Ingestion Script

In a **new terminal** (keep the API server running):

```bash
cd packages/api
python ingest_csv_datasets.py
```

This script will:
- ✅ Load both CSV files (900+ events total)
- ✅ Convert events to signals
- ✅ Ingest all signals via API
- ✅ Group signals by 30-minute time windows
- ✅ Trigger triage analysis on each group
- ✅ Create incidents from triage results

### Step 3: Check the Dashboard

Open http://localhost:5173 and you should see:
- **Many incidents** created from your CSV data (not just 3!)
- Each incident has:
  - `source_dataset`: "Dataset 1" or "Dataset 2"
  - `key_signals`: List of signal IDs from the CSV
  - All triage analysis data (hypotheses, confidence, etc.)

## What Changed

1. **Startup behavior**: The API now only seeds 3 incidents if NO incidents exist. If you've run CSV ingestion, it won't overwrite them.

2. **CSV ingestion**: The script processes ALL signal groups (not just first 5), so you'll get incidents for all time windows with 3+ signals.

3. **Incident tracking**: All incidents created from CSV have:
   - `source_dataset` field showing which CSV file they came from
   - `key_signals` field with the signal IDs that created them

## Troubleshooting

**Q: I still only see 3 incidents**
- Make sure you ran `python ingest_csv_datasets.py` after starting the API
- Check the terminal output - it should show "Triage runs completed: X" where X > 0
- The script processes all groups, so you should get many incidents

**Q: Triage is failing with 422 errors**
- This was fixed! The script now uses the correct context format
- If you still see errors, check the API server logs

**Q: How do I start fresh?**
- Stop the API server
- Restart it (mock mode will clear data)
- Run `python ingest_csv_datasets.py` again

## Files Created

- `packages/api/ingest_csv_datasets.py` - Simple script to ingest CSV data
- `packages/api/clear_incidents.py` - Helper script to check incidents

## Expected Results

After running the ingestion script, you should see:
- **Signals ingested**: ~900 (from both CSV files)
- **Signal groups formed**: ~63 (time windows with 3+ signals)
- **Triage runs completed**: ~63 (one per group)
- **Incidents created**: ~63 (one per successful triage)

All incidents will be visible in the dashboard and traceable back to your CSV files!
