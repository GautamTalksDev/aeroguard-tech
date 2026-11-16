# Local development reference

Follow the [project README](../README.md) for initial installation and
configuration. This reference collects the working directories and commands
used during an ordinary development session.

## Working directories

| Directory | Purpose |
| --- | --- |
| Repository root | Workspace startup and test commands |
| `packages/api` | Python dependencies, API configuration, and backend tests |
| `packages/dashboard` | Dashboard development, build, and lint commands |
| `scripts` | Demo automation and service-check helpers |

## Start services

From the repository root:

```bash
npm run dev
```

For separate terminals, run these root commands individually:

```bash
npm run dev:api
```

```bash
npm run dev:dashboard
```

Activate the Python environment containing the API dependencies before starting
the backend. Keep the service terminals open to inspect startup errors and
request logs.

## Local addresses

| Service | Default address |
| --- | --- |
| Dashboard | <http://localhost:5173> |
| API documentation | <http://127.0.0.1:8000/docs> |
| API health | <http://127.0.0.1:8000/health> |

Check terminal output for the actual bound address if a port or host has been
changed in your environment.

## Validate a change

Run the service check from the repository root:

```bash
npm run test:check
```

With the required services available, run the end-to-end suite:

```bash
npm run test:e2e
```

The root `npm run test:all` command combines these two steps. See the
[API testing guide](../packages/api/TESTING.md) for test dependency installation
and individual test commands.

For a dashboard change, run the following from `packages/dashboard`:

```bash
npm run build
npm run lint
```

For a documentation-only change, review the rendered Markdown, verify local
links, and run `git diff --check`. Application tests are useful when executable
behavior changes; prose edits can be checked without starting external services.

## Troubleshooting sequence

1. Confirm the terminal is in the directory expected by the command.
2. Read the first startup error in the affected service terminal.
3. Confirm dependencies are installed in the active Python or Node environment.
4. Check the configured service addresses and whether the expected ports are available.
5. Check mock-service settings or external-service configuration as appropriate.
6. Use the relevant [troubleshooting guide](README.md#test-and-troubleshoot)
   for the component that failed.

When reporting a failure, include the exact command and a short, redacted error
excerpt. Record which checks passed and which could not run.
