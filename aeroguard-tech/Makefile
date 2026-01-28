.PHONY: help dev dev-api dev-ui test-e2e test-all install clean

help:
	@echo "AeroGuard Development Commands"
	@echo "=============================="
	@echo ""
	@echo "  make dev          - Start API + UI in development mode"
	@echo "  make dev-api      - Start API server only"
	@echo "  make dev-ui       - Start UI dashboard only"
	@echo "  make test-e2e     - Run end-to-end tests"
	@echo "  make test-all     - Check services + run tests"
	@echo "  make install      - Install all dependencies"
	@echo "  make clean        - Clean build artifacts"
	@echo ""

dev:
	@echo "Starting API + UI..."
	npm run dev

dev-api:
	@echo "Starting API server..."
	cd packages/api && python -m uvicorn main:app --reload --port 8000

dev-ui:
	@echo "Starting UI dashboard..."
	cd packages/dashboard && npm run dev

test-e2e:
	@echo "Running end-to-end tests..."
	cd packages/api && pytest tests/test_e2e.py -v

test-all:
	@echo "Running full test suite..."
	npm run test:check
	npm run test:e2e

install:
	@echo "Installing dependencies..."
	npm install
	cd packages/api && pip install -r requirements.txt
	cd packages/api && pip install -r requirements-test.txt
	cd packages/dashboard && npm install

clean:
	@echo "Cleaning build artifacts..."
	rm -rf packages/api/__pycache__
	rm -rf packages/api/.pytest_cache
	rm -rf packages/dashboard/dist
	rm -rf packages/dashboard/node_modules/.vite
