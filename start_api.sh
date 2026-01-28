#!/bin/bash
# Quick start script for Linux/Mac
# Run this from the root directory: ./start_api.sh

cd packages/api
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
