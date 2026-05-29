import requests
from PIL import Image, ImageDraw
import io

print("1. Creating simulated road image...")
# Create a gray pavement image (size 400x400)
road_img = Image.new("RGB", (400, 400), color=(128, 128, 128))
draw = ImageDraw.Draw(road_img)

# Draw simulated cracks (black lines)
for i in range(10, 390, 30):
    draw.line([(i, 10), (i + 15, 200), (i - 10, 390)], fill=(40, 40, 40), width=3)
    draw.line([(10, i), (200, i + 15), (390, i - 10)], fill=(30, 30, 30), width=3)
# Draw simulated potholes (multiple dark circles)
draw.ellipse([(150, 150), (210, 210)], fill=(20, 20, 20))
draw.ellipse([(50, 80), (90, 120)], fill=(15, 15, 15))
draw.ellipse([(280, 250), (330, 300)], fill=(25, 25, 25))

# Save to byte stream
road_io = io.BytesIO()
road_img.save(road_io, format="JPEG")
road_io.seek(0)

print("2. Uploading simulated road image to /analyze...")
try:
    response = requests.post(
        "http://127.0.0.1:8001/analyze",
        files={"file": ("simulated_road.jpg", road_io, "image/jpeg")}
    )
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    print(response.json())
except Exception as e:
    print(f"Failed to call API: {e}")

print("\n3. Creating simulated non-road image (green grass)...")
green_img = Image.new("RGB", (400, 400), color=(34, 139, 34)) # forest green
green_io = io.BytesIO()
green_img.save(green_io, format="JPEG")
green_io.seek(0)

print("4. Uploading non-road image to /analyze...")
try:
    response = requests.post(
        "http://127.0.0.1:8001/analyze",
        files={"file": ("grass.jpg", green_io, "image/jpeg")}
    )
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    print(response.json())
except Exception as e:
    print(f"Failed to call API: {e}")

print("\n5. Creating simulated flat white wall image...")
flat_img = Image.new("RGB", (400, 400), color=(245, 245, 245))
flat_io = io.BytesIO()
flat_img.save(flat_io, format="JPEG")
flat_io.seek(0)

print("6. Uploading flat white wall image to /analyze...")
try:
    response = requests.post(
        "http://127.0.0.1:8001/analyze",
        files={"file": ("white_wall.jpg", flat_io, "image/jpeg")}
    )
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    print(response.json())
except Exception as e:
    print(f"Failed to call API: {e}")

