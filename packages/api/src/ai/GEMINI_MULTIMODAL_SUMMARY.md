# Gemini Multimodal Triage Client - Implementation Summary

## Files Created

### 1. `gemini_client.py`
Main Gemini multimodal triage client module with:
- `GeminiMultimodalClient` class
- `GeminiMultimodalError` custom exception
- `analyze_multimodal()` convenience function

### 2. `_test_gemini_multimodal.py`
Manual test script with 6 test cases:
- Basic multimodal analysis
- Using client directly
- Schema validation
- Minimal input (image only)
- Error handling
- Metadata extraction

## Features Implemented

✅ **Function signature**: `analyzeMultimodal({imageBase64, sensor, location, timestamp}) -> incidentAnalysis`
✅ **Strict JSON output**: Forces Gemini to output only JSON matching IncidentAnalysis schema
✅ **Repair prompt**: If parsing fails, re-asks once with repair prompt
✅ **Returns {analysis, meta}**: 
   - `analysis`: IncidentAnalysis dict (incident_type, severity, confidence, explanation, supporting_factors)
   - `meta`: Metadata dict (model, prompt_version, latency_ms)
✅ **Never throws raw errors**: All errors wrapped in GeminiMultimodalError

## IncidentAnalysis Schema

The output strictly matches this schema:
```python
{
    "incident_type": str,  # Required, min 1 char
    "severity": "low" | "medium" | "high" | "critical",  # Required, enum
    "confidence": float,  # Required, 0-1
    "explanation": str,  # Required, min 10 chars
    "supporting_factors": [str, ...]  # Required, min 1 item
}
```

## Usage

### Basic Usage

```python
from src.ai.gemini_client import analyze_multimodal, GeminiMultimodalError

async def example():
    try:
        result = await analyze_multimodal(
            image_base64="data:image/png;base64,iVBORw0KG...",
            sensor={"temperature": 25.5, "pressure": 1013.25},
            location={"lat": 37.7749, "lng": -122.4194, "label": "San Francisco"},
            timestamp="2024-01-24T10:30:00Z"
        )
        
        analysis = result['analysis']
        meta = result['meta']
        
        print(f"Incident Type: {analysis['incident_type']}")
        print(f"Severity: {analysis['severity']}")
        print(f"Confidence: {analysis['confidence']}")
        print(f"Model: {meta['model']}")
        print(f"Latency: {meta['latency_ms']}ms")
        
    except GeminiMultimodalError as e:
        print(f"Error: {e}")
```

### Using Client Directly

```python
from src.ai.gemini_client import GeminiMultimodalClient

async def example():
    client = GeminiMultimodalClient()
    result = await client.analyze_multimodal(
        image_base64="...",
        sensor={"value": 0.8},
        location={"lat": 0, "lng": 0}
    )
    return result
```

## Error Handling

All errors are wrapped in `GeminiMultimodalError`:
- Image parsing errors
- JSON parsing errors
- Schema validation errors
- Gemini API errors

## Retry Logic

1. **Initial attempt**: Send prompt with image
2. **If JSON parse fails**: Retry once with repair prompt
3. **If validation fails**: Retry once with repair prompt listing validation errors
4. **After retry**: Raise `GeminiMultimodalError` if still invalid

## Running Tests

```bash
cd packages/api
python src/ai/_test_gemini_multimodal.py
```

Or:

```bash
cd packages/api
python -m src.ai._test_gemini_multimodal
```

## Dependencies

- `google-generativeai` or `google.genai` (already in requirements.txt)
- `Pillow>=10.0.0` (added to requirements.txt for image processing)

## Configuration

Uses configuration from `config.py`:
- `GEMINI_API_KEY`: Your Gemini API key
- `GEMINI_MODEL`: Model name (defaults to "gemini-pro-vision" for vision support)
- `USE_MOCK_GEMINI`: Enable mock mode for testing

## Mock Mode

If `USE_MOCK_GEMINI=true` or API key is not set, returns deterministic mock responses based on input hash. Useful for development and testing.

