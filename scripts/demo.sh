#!/bin/bash
# AeroGuard Demo Script (Linux/Mac)
# Automates setup and provides demo steps

set -e

echo "========================================"
echo "  AeroGuard Demo Setup"
echo "========================================"
echo ""

# Check if we're in the right directory
if [ ! -d "packages" ]; then
    echo "Error: Must run from project root directory"
    exit 1
fi

# Step 1: Check dependencies
echo "[1/6] Checking dependencies..."
if ! command -v python3 &> /dev/null; then
    echo "  ✗ Python not found"
    exit 1
fi
echo "  ✓ Python: $(python3 --version)"

if ! command -v node &> /dev/null; then
    echo "  ✗ Node.js not found"
    exit 1
fi
echo "  ✓ Node.js: $(node --version)"

# Step 2: Install dependencies (if needed)
echo ""
echo "[2/6] Checking dependencies installation..."

if [ ! -d "packages/api/venv" ]; then
    echo "  Installing Python dependencies..."
    cd packages/api
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ../..
    echo "  ✓ Python dependencies installed"
else
    echo "  ✓ Python dependencies already installed"
fi

if [ ! -d "packages/dashboard/node_modules" ]; then
    echo "  Installing Node.js dependencies..."
    cd packages/dashboard
    npm install
    cd ../..
    echo "  ✓ Node.js dependencies installed"
else
    echo "  ✓ Node.js dependencies already installed"
fi

# Step 3: Start API server
echo ""
echo "[3/6] Starting API server..."

cd packages/api
source venv/bin/activate
python -m uvicorn main:app --reload --port 8000 &
API_PID=$!
cd ../..

# Wait for API to be ready
echo "  Waiting for API to start..."
sleep 5
for i in {1..30}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "  ✓ API server running on http://localhost:8000"
        break
    fi
    sleep 1
done

# Step 4: Start Dashboard
echo ""
echo "[4/6] Starting Dashboard..."

cd packages/dashboard
npm run dev &
DASHBOARD_PID=$!
cd ../..

sleep 5
echo "  ✓ Dashboard starting on http://localhost:5173"

# Step 5: Seed data
echo ""
echo "[5/6] Seeding incidents and signals..."

sleep 3

if curl -s -X POST http://localhost:8000/api/v1/seed/incidents > /dev/null 2>&1; then
    echo "  ✓ Seeded incidents"
else
    echo "  ⚠ Seed may have failed (check API logs)"
fi

# Step 6: Open dashboard
echo ""
echo "[6/6] Opening dashboard..."

if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:5173
elif command -v open &> /dev/null; then
    open http://localhost:5173
fi

# Print demo steps
echo ""
echo "========================================"
echo "  DEMO STEPS FOR PRESENTER"
echo "========================================"
echo ""
echo "See scripts/demo.ps1 for full demo steps"
echo ""
echo "API: http://localhost:8000"
echo "Dashboard: http://localhost:5173"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo "========================================"

# Wait for interrupt
trap "kill $API_PID $DASHBOARD_PID 2>/dev/null; exit" INT TERM
wait

