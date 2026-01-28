# Troubleshooting Guide

## API Fetch Error: "Failed to fetch incidents"

### Common Causes:

1. **API Server Not Running**
   - Make sure the API server is running on port 8000
   - Check: `http://localhost:8000/api/v1/health`
   - Start server: `cd packages/api && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload`

2. **.env File Missing or Incorrect Location**
   - `.env` file must be in `packages/api/.env`
   - Copy from root: `cp .env packages/api/.env`
   - The API loads `.env` from `packages/api/.env` first

3. **MongoDB Connection Issues**
   - If `USE_MOCK_MONGODB=true`, MongoDB connection failures won't cause errors
   - If `USE_MOCK_MONGODB=false`, ensure `MONGODB_URI` is valid
   - Check backend logs for MongoDB connection errors

4. **CORS Issues**
   - Ensure `CORS_ORIGINS` includes your frontend URL (e.g., `http://localhost:5173`)
   - Default includes: `http://localhost:5173,http://localhost:3000`

### Quick Fixes:

1. **Restart API Server** (picks up new .env):
   ```bash
   cd packages/api
   python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Verify .env File**:
   ```bash
   # Check if .env exists
   ls packages/api/.env
   
   # Verify key settings
   grep MODE packages/api/.env
   grep USE_MOCK_MONGODB packages/api/.env
   ```

3. **Test API Endpoint Directly**:
   ```bash
   curl http://localhost:8000/api/v1/health
   curl http://localhost:8000/api/v1/incidents/?limit=10
   ```

4. **Check Backend Logs**:
   - Look for error messages in the terminal where uvicorn is running
   - Common errors:
     - `MongoDB connection failed` → Check MONGODB_URI
     - `Configuration validation failed` → Check .env file format
     - `ModuleNotFoundError` → Run `pip install -r requirements.txt`

### Expected Behavior:

- **DEMO Mode** (`MODE=DEMO`): 
  - Uses mock services if API keys missing
  - Returns empty incidents list if no data seeded
  - Click "Seed Incidents" to populate

- **PROD_REALTIME Mode** (`MODE=PROD_REALTIME`):
  - Requires all API keys
  - Fails fast if keys missing
  - Uses real MongoDB, Gemini, etc.

### Debug Steps:

1. Check API health: `curl http://localhost:8000/api/v1/health`
2. Check API ready: `curl http://localhost:8000/ready`
3. Check incidents endpoint: `curl http://localhost:8000/api/v1/incidents/?limit=1`
4. Check browser console for detailed error messages
5. Check backend terminal for Python tracebacks
