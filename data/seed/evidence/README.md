# Evidence Images

This directory contains sample evidence images for demo purposes.

## Creating a Sample Image

To create a sample evidence image:

1. Install Pillow (if not already installed):
   ```bash
   pip install Pillow
   ```

2. Run the creation script:
   ```bash
   python create_sample_image.py
   ```

This will create `sample_evidence.png` in this directory.

## Encoding an Image

To encode an existing image to base64 for use in TriageRequest:

```bash
python encode_image.py sample_evidence.png
```

This creates `encoded_image.txt` with the base64 data URI.

## Usage in TriageRequest

1. Encode the image to base64:
   ```python
   import base64
   with open("data/seed/evidence/sample_evidence.png", "rb") as f:
       image_data = base64.b64encode(f.read()).decode("utf-8")
       evidence_image_base64 = f"data:image/png;base64,{image_data}"
   ```

2. Include in TriageRequest:
   ```json
   {
     "request_id": "triage_001",
     "signals": [...],
     "context": {...},
     "evidence_image_base64": "data:image/png;base64,..."
   }
   ```

## Image Format

- Supported formats: JPEG, PNG
- Recommended size: < 5MB
- Base64 encoding with optional data URI prefix
- When provided, Gemini will analyze both signals and visual evidence

