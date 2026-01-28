#!/usr/bin/env python
"""
Script to create a sample evidence image for demo purposes.
Requires Pillow: pip install Pillow
"""
try:
    from PIL import Image, ImageDraw, ImageFont
    
    # Create image
    img = Image.new('RGB', (800, 600), color='white')
    d = ImageDraw.Draw(img)
    
    # Draw border
    d.rectangle([50, 50, 750, 550], outline='blue', width=3)
    
    # Add title
    d.text((100, 100), 'Evidence Sample', fill='black')
    d.text((100, 150), 'Signal Analysis Chart', fill='blue')
    
    # Draw sample lines (simulating signal patterns)
    d.line([100, 200, 700, 200], fill='red', width=2)
    d.line([100, 250, 700, 250], fill='green', width=2)
    d.line([100, 300, 700, 300], fill='blue', width=2)
    
    # Add key indicators
    d.text((100, 350), 'Key Indicators:', fill='black')
    d.text((120, 380), '- Pattern detected', fill='blue')
    d.text((120, 410), '- Anomaly identified', fill='red')
    d.text((120, 440), '- Correlation found', fill='green')
    d.text((120, 470), '- Trend analysis complete', fill='purple')
    
    # Save image
    img.save('sample_evidence.png')
    print('Sample image created: sample_evidence.png')
    
except ImportError:
    print("Pillow not installed. Install with: pip install Pillow")
    print("Or use an existing image file.")

