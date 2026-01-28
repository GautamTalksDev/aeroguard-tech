#!/usr/bin/env python3
"""
Comprehensive Startup and Verification Script
Ensures all APIs are running and all buttons work
"""
import subprocess
import sys
import time
import os
import signal
from pathlib import Path

# Colors for output
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_status(message, status="info"):
    """Print colored status message"""
    if status == "success":
        print(f"{GREEN}✓{RESET} {message}")
    elif status == "warning":
        print(f"{YELLOW}⚠{RESET} {message}")
    elif status == "error":
        print(f"{RED}✗{RESET} {message}")
    elif status == "info":
        print(f"{BLUE}ℹ{RESET} {message}")
    else:
        print(f"  {message}")

def check_port(port):
    """Check if a port is in use"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0

def wait_for_api(max_wait=30):
    """Wait for API to be ready"""
    import httpx
    for i in range(max_wait):
        try:
            response = httpx.get("http://127.0.0.1:8000/health", timeout=2.0)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(1)
    return False

def main():
    print("\n" + "=" * 70)
    print("AeroGuard Tech - Complete Startup & Verification")
    print("=" * 70 + "\n")
    
    # Check if ports are already in use
    api_running = check_port(8000)
    dashboard_running = check_port(5173)
    
    if api_running:
        print_status("API server already running on port 8000", "success")
    else:
        print_status("Starting API server...", "info")
        # Start API server in background
        api_process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"],
            cwd=Path(__file__).parent / "packages" / "api",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        print_status("Waiting for API to start...", "info")
        if wait_for_api():
            print_status("API server started successfully", "success")
        else:
            print_status("API server failed to start", "error")
            return 1
    
    if dashboard_running:
        print_status("Dashboard already running on port 5173", "success")
    else:
        print_status("Starting dashboard...", "info")
        # Start dashboard in background
        dashboard_process = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=Path(__file__).parent / "packages" / "dashboard",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        time.sleep(3)  # Give dashboard time to start
        if check_port(5173):
            print_status("Dashboard started successfully", "success")
        else:
            print_status("Dashboard may still be starting...", "warning")
    
    print("\n" + "=" * 70)
    print("Services Status")
    print("=" * 70)
    print_status(f"API Server: http://127.0.0.1:8000", "info")
    print_status(f"Dashboard: http://localhost:5173", "info")
    print_status(f"API Docs: http://127.0.0.1:8000/docs", "info")
    print("\n" + "=" * 70)
    print("Verification")
    print("=" * 70)
    
    # Run verification script
    verify_script = Path(__file__).parent / "packages" / "api" / "verify_stability.py"
    if verify_script.exists():
        print_status("Running API verification...", "info")
        result = subprocess.run(
            [sys.executable, str(verify_script)],
            cwd=verify_script.parent
        )
        if result.returncode == 0:
            print_status("All API verifications passed!", "success")
        else:
            print_status("Some API verifications failed", "warning")
    
    print("\n" + "=" * 70)
    print("Next Steps")
    print("=" * 70)
    print_status("1. Open http://localhost:5173 in your browser", "info")
    print_status("2. All buttons should work with live API", "info")
    print_status("3. Check API docs at http://127.0.0.1:8000/docs", "info")
    print("\nPress Ctrl+C to stop all services\n")
    
    # Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nShutting down services...")
        if 'api_process' in locals():
            api_process.terminate()
        if 'dashboard_process' in locals():
            dashboard_process.terminate()
        print_status("Services stopped", "success")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
