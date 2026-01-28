# Demo Scripts

Automated scripts to set up and run the AeroGuard demo.

## Windows PowerShell

```powershell
.\scripts\demo.ps1
```

## Linux/Mac Bash

```bash
chmod +x scripts/demo.sh
./scripts/demo.sh
```

## What It Does

1. **Checks Dependencies**
   - Python 3.x
   - Node.js 18+

2. **Installs Dependencies** (if needed)
   - Python packages from `packages/api/requirements.txt`
   - Node.js packages from `packages/dashboard/package.json`

3. **Starts Services**
   - API server on http://localhost:8000
   - Dashboard on http://localhost:5173

4. **Seeds Data**
   - 3 incidents with 8+ signals each
   - Mixed sources with trust scores
   - Missing evidence recommendations

5. **Runs Triage Analysis**
   - Processes each incident through triage agent
   - Shows confidence and conflict scores

6. **Opens Dashboard**
   - Automatically opens browser

7. **Prints Demo Steps**
   - Complete presenter guide

## Options

### Skip Seed
```powershell
.\scripts\demo.ps1 -SkipSeed
```

### Skip Triage
```powershell
.\scripts\demo.ps1 -SkipTriage
```

### Both
```powershell
.\scripts\demo.ps1 -SkipSeed -SkipTriage
```

## Manual Steps

If you prefer to run manually:

```powershell
# Terminal 1: API
cd packages/api
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000

# Terminal 2: Dashboard
cd packages/dashboard
npm install
npm run dev

# Terminal 3: Seed data
curl -X POST http://localhost:8000/api/v1/seed/incidents
```

## Troubleshooting

### Port Already in Use
- Kill processes on ports 8000 or 5173
- Or change ports in the script

### Python Not Found
- Install Python 3.8+ from python.org
- Ensure it's in PATH

### Node Not Found
- Install Node.js 18+ from nodejs.org
- Ensure it's in PATH

### API Not Starting
- Check Python dependencies: `pip install -r packages/api/requirements.txt`
- Check MongoDB connection (or use mock mode)

### Dashboard Not Starting
- Check Node dependencies: `cd packages/dashboard && npm install`
- Check for port conflicts

## Demo Steps

The script prints a complete demo guide covering:

1. Dashboard Overview
2. Seeded Incidents
3. Triage Analysis
4. D3 Visualizations
5. Uncertainty Panel
6. What-If Weight Control
7. Analyst Actions
8. Audit Trail
9. MongoDB Features
10. Change Streams
11. Solana Features
12. API Endpoints

See the script output for full details.

