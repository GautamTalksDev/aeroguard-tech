# Multimodal Image Support

## Overview

TriageRequest supports optional evidence images for multimodal analysis with Gemini. When an image is provided, Gemini analyzes both the signals and the visual evidence.

## Schema

The `TriageRequest` schema includes an optional field:

```json
{
  "evidence_image_base64": "data:image/png;base64,iVBORw0KGgoAAAANS..."
}
```

### Field Details

- **Type**: `string` (optional)
- **Format**: Base64-encoded image with optional data URI prefix
- **Supported formats**: JPEG, PNG
- **Pattern**: `^(data:image/(jpeg|jpg|png);base64,)?[A-Za-z0-9+/=]+$`

## Usage

### Encoding an Image

```python
import base64

# Read image file
with open("evidence.png", "rb") as f:
    image_data = base64.b64encode(f.read()).decode("utf-8")
    evidence_image_base64 = f"data:image/png;base64,{image_data}"
```

Or use the provided utility script:
```bash
cd data/seed/evidence
python encode_image.py sample_evidence.png
```

### Including in TriageRequest

```json
{
  "request_id": "triage_001",
  "signals": [...],
  "context": {...},
  "evidence_image_base64": "data:image/png;base64,..."
}
```

### Example Request

```python
import requests
import base64

# Load and encode image
with open("data/seed/evidence/sample_evidence.png", "rb") as f:
    image_b64 = base64.b64encode(f.read()).decode("utf-8")

# Create request
triage_request = {
    "request_id": "triage_with_image_001",
    "signals": [
        {
            "signal_id": "sig_001",
            "signal_type": "market",
            "timestamp": "2024-01-24T10:00:00Z",
            "value": 0.8
        }
    ],
    "context": {
        "timeframe": "intraday",
        "domain": "trading"
    },
    "evidence_image_base64": f"data:image/png;base64,{image_b64}"
}

# Send request
response = requests.post(
    "http://localhost:8000/api/v1/triage/triage/request",
    json=triage_request
)
```

## How It Works

1. **Image Processing**: The image is decoded from base64 and added to Gemini's content parts
2. **Multimodal Analysis**: Gemini analyzes both text (signals) and image (evidence)
3. **Image References**: When an image is present, Gemini is instructed to:
   - Reference visual elements in explanations
   - Note patterns, anomalies, or details visible in the image
   - Incorporate image-based insights into hypotheses
   - Mention the image in reasoning when relevant

## Prompt Enhancement

When an image is provided, the prompt includes:

```
EVIDENCE IMAGE:
An evidence image has been provided with this request. Analyze the image carefully and:
- Reference visual elements that support or contradict the signals
- Note any patterns, anomalies, or important details visible in the image
- Incorporate image-based insights into your hypotheses and confidence assessment
- Mention the image in your reasoning when relevant
```

## Fallback Behavior

- If image processing fails, analysis continues with text-only
- If multimodal API call fails, falls back to text-only
- System works normally when no image is provided

## Sample Image

A sample evidence image is provided in `data/seed/evidence/`:
- `sample_evidence.png` - Demo image showing signal analysis chart
- `create_sample_image.py` - Script to generate sample image (requires Pillow)
- `encode_image.py` - Utility to encode any image to base64

## Limitations

- Maximum image size: Recommended < 5MB
- Supported formats: JPEG, PNG only
- Base64 encoding increases payload size (~33% overhead)
- Multimodal requires Gemini API with vision support

## Testing

### Test with Image

```bash
# Encode sample image
cd data/seed/evidence
python encode_image.py sample_evidence.png

# Use the encoded string in your TriageRequest
```

### Test without Image

Simply omit the `evidence_image_base64` field - the system works normally.

## Response

The TriageResponse will include image-based insights in:
- **hypotheses[]**: May reference visual patterns from the image
- **reasoning**: May mention image analysis
- **confidence**: May be adjusted based on image evidence

Example hypothesis with image reference:
```json
{
  "hypothesis_id": "hyp_1",
  "description": "Market volatility pattern detected in both signals and visual evidence",
  "reasoning": "The evidence image shows a clear trend pattern that correlates with signal sig_001, supporting this hypothesis..."
}
```

