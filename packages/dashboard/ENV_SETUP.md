# Environment Setup

## Quick Start

1. **Copy the example env file:**
   ```powershell
   cd packages/dashboard
   Copy-Item .env.example .env
   ```

2. **Edit `.env` if needed:**
   - Default backend port is `8000`
   - If your backend runs on a different port, update `VITE_API_BASE_URL`

3. **Restart Vite dev server:**
   ```powershell
   # Stop the current server (Ctrl+C)
   npm run dev
   ```

## Configuration

The `.env` file should contain:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000/ws
```

**Important:** After changing `.env`, you MUST restart the Vite dev server for changes to take effect.

## Troubleshooting

### API calls going to wrong port
- Check that `VITE_API_BASE_URL` is set correctly
- Verify the backend is running on that port
- Restart Vite after changing `.env`

### WebSocket connection errors
- Check that `VITE_WS_URL` is set correctly
- Verify the backend WebSocket endpoint is running
- The frontend will retry with exponential backoff (max 5 attempts)

