# How to Generate Incidents from CSV Files

## The Problem
You're seeing only 3 incidents because those are the **seeded demo incidents**. To see incidents from your CSV files, you need to run the ingestion script.

## Quick Fix - Run This Command

**Make sure your API server is running first** (in one terminal):
```bash
cd packages/api
python -m uvicorn main:app --reload --port 8000
```

**Then in a NEW terminal, run:**
```bash
cd packages/api
python ingest_csv_datasets.py
```

This will:
1. ✅ Load your CSV files (`SOC_challenge_datasheet_1.csv` and `SOC_challenge_datasheet_2.csv`)
2. ✅ Ingest ~900 signals
3. ✅ Group them into ~63 time windows
4. ✅ Create ~63 incidents from triage analysis

## What You'll See

After running the script, refresh your dashboard and you should see:
- **Many incidents** (not just 3!)
- Each incident will have:
  - `source_dataset`: "Dataset 1" or "Dataset 2"
  - `key_signals`: List of signal IDs from CSV
  - Real triage analysis data

## Troubleshooting

**Still only seeing 3 incidents?**
1. Check the terminal output - did triage complete successfully?
2. Look for "Triage runs completed: X" where X > 0
3. Check for errors in the script output
4. Make sure the CSV files are in the repo root directory

**Triage failing?**
- The script now uses the correct context format (fixed!)
- Check API server logs for errors
- Make sure the API is running on port 8000

## Files Created

- `packages/api/ingest_csv_datasets.py` - Main ingestion script
- `packages/api/ingest_csv.bat` - Windows batch file (double-click to run)

## Next Steps

1. Run `python ingest_csv_datasets.py`
2. Wait for it to complete (will show progress)
3. Refresh your dashboard at http://localhost:5173
4. You should now see many incidents from your CSV data!
