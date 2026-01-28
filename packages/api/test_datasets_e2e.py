"""
End-to-End Test Script for SOC Challenge Datasets
Loads datasets, ingests signals, triggers triage, and tests all endpoints
"""
import asyncio
import csv
import json
import httpx
from datetime import datetime, timezone
from typing import List, Dict, Any
from pathlib import Path

API_BASE = "http://localhost:8000/api/v1"

# Severity mapping
SEVERITY_MAP = {
    "Critical": "critical",
    "High": "high",
    "Medium": "medium",
    "Low": "low",
    "Informational": "low"
}

async def load_csv_dataset(file_path: str) -> List[Dict[str, Any]]:
    """Load CSV dataset and convert to list of dictionaries"""
    records = []
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)
    return records

def convert_event_to_signal(event: Dict[str, Any], dataset_name: str) -> Dict[str, Any]:
    """Convert CSV event to signal format for ingestion"""
    # Map event_type to signal_type enum
    event_type = event.get("event_type", "").lower()
    signal_type = "security"  # Default to security
    if "market" in event_type or "financial" in event_type:
        signal_type = "financial"
    elif "regulatory" in event_type or "compliance" in event_type:
        signal_type = "regulatory"
    elif "operational" in event_type or "system" in event_type:
        signal_type = "operational"
    elif "sentiment" in event_type:
        signal_type = "sentiment"
    elif "technical" in event_type:
        signal_type = "technical"
    
    # Normalize value to -1.0 to 1.0 range
    # Use confidence as base, map severity to value range
    confidence = float(event.get("confidence", 0.5))
    severity = event.get("severity", "Informational")
    
    # Map severity to value range
    severity_map = {
        "Critical": 1.0,
        "High": 0.75,
        "Medium": 0.5,
        "Low": 0.25,
        "Informational": 0.1
    }
    base_value = severity_map.get(severity, 0.5)
    # Combine with confidence
    normalized_value = min(1.0, max(-1.0, base_value * confidence))
    
    # Clean signal_id (remove dots, ensure valid pattern)
    signal_id = event.get("event_id", f"sig_{event.get('timestamp_utc', 'unknown')}")
    signal_id = signal_id.replace(".", "_").replace(" ", "_")
    if len(signal_id) > 100:
        signal_id = signal_id[:100]
    
    # Build signal
    signal = {
        "signal_id": signal_id,
        "signal_type": signal_type,
        "timestamp": event.get("timestamp_utc", datetime.now(timezone.utc).isoformat()),
        "value": normalized_value,
        "source": event.get("source", "unknown")[:200],  # Max 200 chars
        "metadata": {
            "confidence": confidence,
            "severity": SEVERITY_MAP.get(severity, "low"),
            "user": event.get("user", ""),
            "host_or_asset": event.get("host_or_asset", ""),
            "src_ip": event.get("src_ip", ""),
            "dest_ip": event.get("dest_ip", ""),
            "dest_domain": event.get("dest_domain", ""),
            "action": event.get("action", ""),
            "outcome": event.get("outcome", ""),
            "message": event.get("message", ""),
            "entity": event.get("entity", ""),
            "is_external_src_ip": event.get("is_external_src_ip", "0") == "1",
            "dataset": dataset_name,
            "raw_data": {
                "event_type": event.get("event_type", ""),
                "original_confidence": confidence,
                "original_severity": severity
            }
        }
    }
    
    # Add ground truth if available
    if "ground_truth_story" in event and event["ground_truth_story"]:
        signal["metadata"]["ground_truth_story"] = event["ground_truth_story"]
    
    return signal

async def ingest_signal(client: httpx.AsyncClient, signal: Dict[str, Any]) -> Dict[str, Any]:
    """Ingest a single signal via API"""
    try:
        response = await client.post(
            f"{API_BASE}/triage/signal/ingest",
            json=signal,
            timeout=10.0
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"   [WARN] Failed to ingest signal {signal.get('signal_id')}: {e}")
        return None

async def ingest_dataset(client: httpx.AsyncClient, dataset_path: str, dataset_name: str, batch_size: int = 50):
    """Load and ingest an entire dataset"""
    print(f"\n[INFO] Loading dataset: {dataset_name}")
    print(f"   File: {dataset_path}")
    
    if not Path(dataset_path).exists():
        print(f"   [WARN] File not found: {dataset_path}")
        return []
    
    events = await load_csv_dataset(dataset_path)
    print(f"   [OK] Loaded {len(events)} events")
    
    signals = []
    for event in events:
        signal = convert_event_to_signal(event, dataset_name)
        signals.append(signal)
    
    print(f"   [INFO] Ingesting {len(signals)} signals...")
    
    ingested = []
    for i in range(0, len(signals), batch_size):
        batch = signals[i:i+batch_size]
        print(f"   Processing batch {i//batch_size + 1}/{(len(signals)-1)//batch_size + 1} ({len(batch)} signals)")
        
        tasks = [ingest_signal(client, signal) for signal in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for j, result in enumerate(results):
            if result and isinstance(result, dict):
                # Use original signal if response doesn't have signal_id
                original_signal = batch[j]
                if "signal_id" not in result:
                    result["signal_id"] = original_signal.get("signal_id")
                # Preserve original signal data for grouping
                ingested.append(original_signal)  # Use original signal, not API response
            elif not isinstance(result, Exception):
                # If we got a response but it's not a dict, still use original signal
                ingested.append(batch[j])
        
        # Small delay between batches
        await asyncio.sleep(0.5)
    
    print(f"   [OK] Successfully ingested {len(ingested)} signals")
    return ingested

async def trigger_triage(client: httpx.AsyncClient, signals: List[Dict[str, Any]], request_id: str = None):
    """Trigger triage analysis on a group of signals"""
    if not request_id:
        request_id = f"triage_{datetime.now(timezone.utc).timestamp()}"
    
    # Format signals according to TriageRequest schema
    # Schema requires: signal_id, signal_type, timestamp, value (required)
    # Optional: source, metadata
    # additionalProperties: False (only these fields allowed)
    signals_data = []
    for signal in signals:
        # Extract required fields
        signal_id = signal.get("signal_id") or signal.get("_id") or signal.get("id")
        signal_type = signal.get("signal_type", "security")
        timestamp = signal.get("timestamp", datetime.now(timezone.utc).isoformat())
        value = signal.get("value", 0.5)
        source = signal.get("source", "test")
        metadata = signal.get("metadata", {})
        
        # Ensure signal_type is from enum
        valid_types = ["market", "technical", "sentiment", "regulatory", "operational", "security", "financial", "custom"]
        if signal_type not in valid_types:
            signal_type = "security"  # Default to security
        
        # Ensure value is between -1.0 and 1.0
        value = max(-1.0, min(1.0, float(value)))
        
        # Ensure timestamp is ISO format string
        if isinstance(timestamp, datetime):
            timestamp = timestamp.isoformat()
        elif isinstance(timestamp, str):
            # Normalize timestamp format
            timestamp = timestamp.replace("Z", "+00:00")
        
        # Build signal object with only allowed fields
        signal_obj = {
            "signal_id": str(signal_id),
            "signal_type": signal_type,
            "timestamp": timestamp,
            "value": value
        }
        
        # Add optional fields if present
        if source:
            signal_obj["source"] = str(source)
        if metadata:
            signal_obj["metadata"] = metadata
        
        signals_data.append(signal_obj)
    
    # Extract dataset name from first signal for tracking
    source_dataset = signals[0].get("metadata", {}).get("dataset", "unknown") if signals else "unknown"
    
    triage_request = {
        "request_id": request_id,
        "signals": signals_data,
        "context": {
            "timeframe": "intraday",  # Required: enum ["realtime", "intraday", "daily", "weekly", "monthly"]
            "domain": "security",  # Required: enum ["trading", "risk", "compliance", "operations", "security", "general"]
            "priority": "high",  # Optional
            "user_id": "e2e_test",  # Optional
            "session_id": f"session_{request_id}"  # Optional
        },
        "options": {
            "include_counterfactuals": True,
            "max_hypotheses": 3,
            "evidence_threshold": 0.6
        }
    }
    
    try:
        print(f"   [INFO] Triggering triage for {len(signals)} signals (from {source_dataset})...")
        response = await client.post(
            f"{API_BASE}/triage/request",
            json=triage_request,
            timeout=60.0
        )
        response.raise_for_status()
        result = response.json()
        incident_id = result.get('incident_id', 'N/A')
        print(f"   [OK] Triage completed: Created incident {incident_id}")
        return result
    except httpx.HTTPStatusError as e:
        error_detail = ""
        try:
            error_detail = e.response.json()
        except:
            error_detail = e.response.text
        print(f"   [ERROR] Triage failed: Client error '{e.response.status_code} {e.response.reason_phrase}' for url '{e.request.url}'")
        print(f"   Response: {error_detail}")
        return None
    except Exception as e:
        print(f"   [ERROR] Triage failed: {e}")
        return None

async def test_endpoints(client: httpx.AsyncClient):
    """Test all major endpoints"""
    print("\n[INFO] Testing API Endpoints...")
    
    tests = [
        ("GET /health", lambda: client.get(f"{API_BASE}/health")),
        ("GET /ready", lambda: client.get(f"{API_BASE}/ready")),
        ("GET /incidents", lambda: client.get(f"{API_BASE}/incidents/?limit=10")),
        ("GET /audit/records", lambda: client.get(f"{API_BASE}/audit/records?limit=10")),
        ("GET /settings/config", lambda: client.get(f"{API_BASE}/settings/config")),
        ("GET /metrics", lambda: client.get(f"{API_BASE}/metrics")),
    ]
    
    results = {}
    for name, test_fn in tests:
        try:
            response = await test_fn()
            response.raise_for_status()
            results[name] = {"status": "[OK]", "code": response.status_code}
            print(f"   {name}: [OK] {response.status_code}")
        except Exception as e:
            results[name] = {"status": "[ERROR]", "error": str(e)}
            print(f"   {name}: [ERROR] {str(e)[:50]}")
    
    return results

async def test_incident_actions(client: httpx.AsyncClient, incident_id: str):
    """Test incident action endpoints"""
    print(f"\n[INFO] Testing incident actions for {incident_id}...")
    
    actions = [
        ("Request Evidence", f"{API_BASE}/incidents/{incident_id}/actions/request-evidence"),
        ("Dispatch Responder", f"{API_BASE}/incidents/{incident_id}/actions/dispatch"),
    ]
    
    for action_name, url in actions:
        try:
            response = await client.post(url, timeout=10.0)
            response.raise_for_status()
            print(f"   [OK] {action_name}: Success")
        except Exception as e:
            print(f"   [WARN] {action_name}: {str(e)[:50]}")

async def group_signals_by_time_window(signals: List[Dict], window_minutes: int = 30) -> List[List[Dict[str, Any]]]:
    """Group signals by time window for triage - returns full signal objects"""
    if not signals:
        return []
    
    # Debug: Print first few signals to see their structure
    if signals:
        sample = signals[0]
        print(f"   [DEBUG] Sample signal keys: {list(sample.keys())[:10]}")
        print(f"   [DEBUG] Sample timestamp: {sample.get('timestamp', 'MISSING')}")
        print(f"   [DEBUG] Sample signal_id: {sample.get('signal_id', 'MISSING')}")
    
    # Sort by timestamp
    sorted_signals = sorted(signals, key=lambda x: x.get("timestamp", ""))
    
    groups = []
    current_group = []
    current_time = None
    
    valid_signals = 0
    skipped_no_timestamp = 0
    skipped_no_id = 0
    skipped_invalid_time = 0
    
    for signal in sorted_signals:
        signal_time_str = signal.get("timestamp", "")
        if not signal_time_str:
            skipped_no_timestamp += 1
            continue
        
        # Get signal_id - check multiple possible fields
        signal_id = signal.get("signal_id") or signal.get("_id") or signal.get("id")
        if not signal_id:
            skipped_no_id += 1
            continue
        
        try:
            # Handle different timestamp formats
            if isinstance(signal_time_str, str):
                # Remove Z and replace with +00:00 for ISO parsing
                ts_str = signal_time_str.replace("Z", "+00:00")
                signal_time = datetime.fromisoformat(ts_str)
            elif isinstance(signal_time_str, datetime):
                signal_time = signal_time_str
            else:
                skipped_invalid_time += 1
                continue
        except Exception as e:
            skipped_invalid_time += 1
            continue
        
        valid_signals += 1
        
        if current_time is None:
            current_time = signal_time
            current_group = [signal]
        elif (signal_time - current_time).total_seconds() <= window_minutes * 60:
            current_group.append(signal)
        else:
            if len(current_group) >= 3:  # Only triage groups with 3+ signals
                groups.append(current_group)
            current_group = [signal]
            current_time = signal_time
    
    if len(current_group) >= 3:
        groups.append(current_group)
    
    print(f"   [DEBUG] Valid signals: {valid_signals}, Skipped (no timestamp): {skipped_no_timestamp}, Skipped (no id): {skipped_no_id}, Skipped (invalid time): {skipped_invalid_time}")
    
    return groups

async def main():
    """Main test execution"""
    print("=" * 80)
    print("AeroGuard SOC Challenge - End-to-End Test")
    print("=" * 80)
    
    # Check if API is running
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(f"{API_BASE}/health")
            response.raise_for_status()
            print("\n[OK] API is running")
        except Exception as e:
            print(f"\n[ERROR] API is not running: {e}")
            print("   Please start the API server first:")
            print("   cd packages/api && python -m uvicorn main:app --reload --port 8000")
            return
        
        # Test endpoints first
        endpoint_results = await test_endpoints(client)
        
        # Load and ingest datasets
        datasets = [
            ("SOC_challenge_datasheet_1.csv", "Dataset 1"),
            ("SOC_challenge_datasheet_2.csv", "Dataset 2"),
        ]
        
        all_signals = []
        
        for dataset_file, dataset_name in datasets:
            # Try multiple paths
            dataset_path = Path(dataset_file)
            if not dataset_path.exists():
                # Try parent directory (root of repo)
                dataset_path = Path("..") / dataset_file
            if not dataset_path.exists():
                # Try absolute from current directory
                dataset_path = Path(__file__).parent.parent.parent / dataset_file
            if not dataset_path.exists():
                print(f"\n[WARN] Dataset not found: {dataset_file}")
                print(f"   Tried: {Path(dataset_file).absolute()}")
                print(f"   Tried: {Path('..') / dataset_file}")
                print(f"   Tried: {Path(__file__).parent.parent.parent / dataset_file}")
                continue
            
            ingested = await ingest_dataset(client, str(dataset_path.resolve()), dataset_name)
            all_signals.extend(ingested)
        
        # Group signals and trigger triage
        if all_signals:
            print(f"\n[INFO] Grouping {len(all_signals)} signals for triage...")
            signal_groups = await group_signals_by_time_window(all_signals, window_minutes=30)
            print(f"   Found {len(signal_groups)} time windows with 3+ signals")
            
            # Trigger triage on ALL groups (not just first 5)
            triage_results = []
            total_groups = len(signal_groups)
            print(f"\n[INFO] Processing {total_groups} signal groups for triage...")
            
            for i, group in enumerate(signal_groups):
                print(f"\n   [INFO] Processing group {i+1}/{total_groups} ({len(group)} signals)...")
                result = await trigger_triage(client, group, f"triage_batch_{i+1}")
                if result:
                    triage_results.append(result)
                    incident_id = result.get('incident_id', 'N/A')
                    print(f"   [OK] Group {i+1}: Created incident {incident_id}")
                else:
                    print(f"   [WARN] Group {i+1}: Triage failed, no incident created")
                
                # Small delay between triage requests to avoid overwhelming the API
                if i < total_groups - 1:
                    await asyncio.sleep(1)
            
            print(f"\n[INFO] Triage processing complete: {len(triage_results)} incidents created from {total_groups} groups")
        
        # Get incidents and test actions
        print("\n[INFO] Fetching incidents...")
        try:
            response = await client.get(f"{API_BASE}/incidents/?limit=1000")  # Get more incidents
            response.raise_for_status()
            incidents_data = response.json()
            incidents = incidents_data.get("incidents", [])
            total_count = incidents_data.get("total_count", len(incidents))
            
            print(f"   Found {len(incidents)} incidents (total: {total_count})")
            
            # Show incidents from CSV
            csv_incidents = [inc for inc in incidents if inc.get('source_dataset') or inc.get('source') == 'triage_agent']
            print(f"   CSV-generated incidents: {len(csv_incidents)}")
            
            # Test actions on first incident
            if incidents:
                first_incident = incidents[0]
                incident_id = first_incident.get("incident_id") or first_incident.get("_id")
                if incident_id:
                    await test_incident_actions(client, incident_id)
        except Exception as e:
            print(f"   [WARN] Failed to fetch incidents: {e}")
        
    print("\n" + "=" * 80)
    print("Test Summary")
    print("=" * 80)
    print(f"[OK] Signals ingested: {len(all_signals)}")
    print(f"[OK] Signal groups formed: {len(signal_groups) if 'signal_groups' in locals() else 0}")
    print(f"[OK] Triage runs completed: {len(triage_results) if 'triage_results' in locals() else 0}")
    print(f"[OK] Incidents created: {len(incidents) if 'incidents' in locals() else 0}")
    
    # Show breakdown by dataset
    if 'all_signals' in locals() and all_signals:
        dataset_counts = {}
        for signal in all_signals:
            dataset = signal.get('metadata', {}).get('dataset', 'unknown')
            dataset_counts[dataset] = dataset_counts.get(dataset, 0) + 1
        print(f"\n[INFO] Signals by dataset:")
        for dataset, count in dataset_counts.items():
            print(f"   {dataset}: {count} signals")
    
    # Show incident details
    if 'incidents' in locals() and incidents:
        print(f"\n[INFO] Sample incidents created:")
        for i, incident in enumerate(incidents[:5]):  # Show first 5
            incident_id = incident.get('incident_id') or incident.get('_id', 'N/A')
            title = incident.get('title', 'N/A')[:50]
            severity = incident.get('severity', 'N/A')
            status = incident.get('status', 'N/A')
            print(f"   {i+1}. {incident_id}: {title} ({severity}, {status})")
        if len(incidents) > 5:
            print(f"   ... and {len(incidents) - 5} more incidents")
    
    print("\n[OK] End-to-end test completed!")
    print("\nNext steps:")
    print("   1. Check the dashboard at http://localhost:5173")
    print("   2. View incidents in the SOC dashboard")
    print("   3. Review audit logs")
    print("   4. Test triage functionality")

if __name__ == "__main__":
    asyncio.run(main())
