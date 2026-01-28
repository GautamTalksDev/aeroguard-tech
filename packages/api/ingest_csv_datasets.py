"""
Quick script to ingest CSV datasets and create incidents
Run this to populate incidents from your CSV test files

Usage:
    python ingest_csv_datasets.py

This will:
    1. Load CSV files from the repo root (SOC_challenge_datasheet_1.csv and SOC_challenge_datasheet_2.csv)
    2. Ingest all signals from the CSV files
    3. Group signals by 30-minute time windows
    4. Trigger triage analysis on each group
    5. Create incidents from triage results

All incidents created will be traceable back to the CSV files via:
    - source_dataset field (Dataset 1 or Dataset 2)
    - key_signals field (list of signal IDs that created the incident)
"""
import asyncio
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from test_datasets_e2e import main

if __name__ == "__main__":
    print("=" * 80)
    print("CSV Dataset Ingestion Script")
    print("=" * 80)
    print("\nThis script will:")
    print("  1. Load CSV files:")
    print("     - SOC_challenge_datasheet_1.csv")
    print("     - SOC_challenge_datasheet_2.csv")
    print("  2. Convert CSV events to signals")
    print("  3. Ingest all signals via API")
    print("  4. Group signals by 30-minute time windows")
    print("  5. Trigger triage analysis on each group")
    print("  6. Create incidents from triage results")
    print("\n⚠️  Make sure the API server is running on http://localhost:8000")
    print("=" * 80)
    print()
    
    try:
        asyncio.run(main())
        print("\n" + "=" * 80)
        print("✅ CSV ingestion complete!")
        print("=" * 80)
        print("\nNext steps:")
        print("  1. Check the dashboard at http://localhost:5173")
        print("  2. You should see incidents created from your CSV data")
        print("  3. Each incident will have:")
        print("     - source_dataset: 'Dataset 1' or 'Dataset 2'")
        print("     - key_signals: List of signal IDs from the CSV")
        print("\nThe incidents are now visible in the dashboard!")
    except KeyboardInterrupt:
        print("\n\n⚠️  Ingestion interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
