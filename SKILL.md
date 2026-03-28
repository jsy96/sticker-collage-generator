---
name: sticker-collage
description: Create printable A4 sticker collages from user-provided keywords. This skill searches for or generates cute, lightweight 3D-style images based on hot topics/keywords, arranges them as circular stickers (65mm diameter, 300dpi) in a 4+3+4 grid on A4 paper, and outputs a print-ready PNG/JPEG file.
license: MIT
---

This skill creates printable A4 sticker collages from user-provided keywords.

## Workflow

1. **Collect Keywords**: Ask the user to provide 11 hot topics/trending keywords or phrases. These can be trending topics, popular terms, or any interesting concepts.

2. **Search/Generate Images**: For each keyword, either:
   - Search for existing cute, lightweight 3D-style images on the web
   - Generate new images using AI image generation tools

   **Style Requirements**: Images should be:
   - Cute and adorable (呆萌可爱)
   - Lightweight 3D style (轻3D风格)
   - Suitable for sticker designs

3. **Process Images**:
   - Crop/scale each image to a circle with 65mm diameter
   - Resolution: 300 DPI (print quality)
   - 11 images total

4. **Arrange on A4**:
   - Layout: 3 columns × 5 rows staggered arrangement (4+3+4 layout)
   - Left column: 4 circles
   - Middle column: 3 circles (staggered in gaps between left/right circles)
   - Right column: 4 circles
   - Staggered pattern maximizes spacing between circles
   - No overlaps between circles
   - No circles extend beyond paper edges
   - A4 size: 210mm × 297mm at 300 DPI

5. **Output**:
   - Generate a single combined image file
   - Format: PNG or JPEG
   - Print-ready quality (300 DPI)
   - Save as `sticker_collage.png` or `sticker_collage.jpg`

## Technical Implementation

### Image Specifications
- **A4 Size at 300 DPI**: 2480 × 3508 pixels
- **Circle Diameter**: 65mm ≈ 767 pixels at 300 DPI
- **Spacing**: Calculate appropriate gaps between circles

### Python Script Template

The skill should execute a Python script that:

```python
import requests
from PIL import Image, ImageDraw
import math

# A4 at 300 DPI
A4_WIDTH = 2480
A4_HEIGHT = 3508

# Circle diameter at 300 DPI (65mm)
CIRCLE_DIAMETER = 767
CIRCLE_RADIUS = CIRCLE_DIAMETER // 2

# Calculate grid positions (4+3+4 layout)
def calculate_positions():
    positions = []
    # Row 1: 4 circles
    y1 = 200
    spacing_x = (A4_WIDTH - 4 * CIRCLE_DIAMETER) // 5
    for i in range(4):
        x = spacing_x + i * (CIRCLE_DIAMETER + spacing_x) + CIRCLE_RADIUS
        positions.append((x, y1 + CIRCLE_RADIUS))

    # Row 2: 3 circles (centered)
    y2 = y1 + CIRCLE_DIAMETER + 200
    spacing_x2 = (A4_WIDTH - 3 * CIRCLE_DIAMETER) // 4
    for i in range(3):
        x = spacing_x2 + i * (CIRCLE_DIAMETER + spacing_x2) + CIRCLE_RADIUS + (CIRCLE_DIAMETER + spacing_x2) // 2
        positions.append((x, y2 + CIRCLE_RADIUS))

    # Row 3: 4 circles
    y3 = y2 + CIRCLE_DIAMETER + 200
    for i in range(4):
        x = spacing_x + i * (CIRCLE_DIAMETER + spacing_x) + CIRCLE_RADIUS
        positions.append((x, y3 + CIRCLE_RADIUS))

    return positions

# Create circular mask for images
def create_circular_image(image, diameter):
    image = image.resize((diameter, diameter), Image.Resampling.LANCZOS)
    mask = Image.new('L', (diameter, diameter), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([(0, 0), (diameter - 1, diameter - 1)], fill=255)
    result = Image.new('RGBA', (diameter, diameter), (255, 255, 255, 0))
    result.paste(image, (0, 0), mask=mask)
    return result

# Main processing function
def create_sticker_collage(keywords, output_path='sticker_collage.png'):
    # For each keyword, get or generate an image
    images = []
    for keyword in keywords[:11]:
        # TODO: Implement image search/generation
        # image = get_or_generate_image(keyword, style="cute 3D")
        # images.append(create_circular_image(image, CIRCLE_DIAMETER))
        pass

    # Create A4 canvas
    canvas = Image.new('RGB', (A4_WIDTH, A4_HEIGHT), 'white')

    # Place images in calculated positions
    positions = calculate_positions()
    for img, pos in zip(images, positions):
        x = pos[0] - CIRCLE_RADIUS
        y = pos[1] - CIRCLE_RADIUS
        canvas.paste(img, (x, y), img)

    # Save result
    canvas.save(output_path, quality=95)
    return output_path
```

## Usage Example

When user invokes this skill:
1. Ask: "请提供11个热门词汇或关键词来生成贴纸拼图："
2. Process each keyword to get/generate images
3. Create the A4 collage with proper layout
4. Return the final image path

## Dependencies
- Python 3.7+
- PIL/Pillow for image processing
- requests for web image search/download
- (Optional) Image generation API client

## Notes
- Ensure all images are properly licensed or AI-generated
- Maintain consistent style across all images
- Test output at actual print size to verify quality
