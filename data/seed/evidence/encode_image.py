#!/usr/bin/env python
"""
Utility script to encode an image to base64 for use in TriageRequest.
Usage: python encode_image.py <image_file>
"""
import sys
import base64

if len(sys.argv) < 2:
    print("Usage: python encode_image.py <image_file>")
    sys.exit(1)

image_file = sys.argv[1]

try:
    with open(image_file, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")
        
        # Determine MIME type from extension
        if image_file.lower().endswith('.png'):
            mime_type = "image/png"
        elif image_file.lower().endswith(('.jpg', '.jpeg')):
            mime_type = "image/jpeg"
        else:
            mime_type = "image/png"  # default
        
        data_uri = f"data:{mime_type};base64,{image_data}"
        
        print("Base64 encoded image (first 100 chars):")
        print(data_uri[:100] + "...")
        print("\nFull data URI saved to encoded_image.txt")
        
        with open("encoded_image.txt", "w") as out:
            out.write(data_uri)
        
except FileNotFoundError:
    print(f"Error: File '{image_file}' not found")
    sys.exit(1)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)

