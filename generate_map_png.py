"""
generate_map_png.py — Downloads CartoDB Positron tiles and stitches them
into a static campus map image for the Pygame center panel.
Run once: python generate_map_png.py
"""

import math
import urllib.request
import os
from PIL import Image, ImageDraw, ImageFont

TILE_SIZE = 256
ZOOM = 16

# NTU campus bounds — expanded to cover North Hill, Graduate Halls, Pioneer
LAT_MIN, LAT_MAX = 1.3390, 1.3570
LON_MIN, LON_MAX = 103.6760, 103.6920


def lat_lon_to_tile(lat, lon, zoom):
    """Convert lat/lon to tile x, y at given zoom level."""
    n = 2 ** zoom
    x = int((lon + 180.0) / 360.0 * n)
    lat_rad = math.radians(lat)
    y = int((1.0 - math.log(math.tan(lat_rad) + 1.0 / math.cos(lat_rad)) / math.pi) / 2.0 * n)
    return x, y


def lat_lon_to_pixel(lat, lon, zoom, origin_tile_x, origin_tile_y):
    """Convert lat/lon to pixel position relative to the stitched image."""
    n = 2 ** zoom
    px = (lon + 180.0) / 360.0 * n * TILE_SIZE - origin_tile_x * TILE_SIZE
    lat_rad = math.radians(lat)
    py = (1.0 - math.log(math.tan(lat_rad) + 1.0 / math.cos(lat_rad)) / math.pi) / 2.0 * n * TILE_SIZE - origin_tile_y * TILE_SIZE
    return int(px), int(py)


def download_tile(x, y, zoom):
    """Download a single tile from CartoDB Positron."""
    # Use multiple subdomains for reliability
    subdomain = ["a", "b", "c", "d"][(x + y) % 4]
    url = f"https://{subdomain}.basemaps.cartocdn.com/light_all/{zoom}/{x}/{y}.png"
    req = urllib.request.Request(url, headers={"User-Agent": "NTU-LostFound-Project/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.read()
    except Exception as e:
        print(f"  Failed to download tile {x},{y}: {e}")
        return None


def main():
    print("Generating NTU campus map PNG...")

    # Calculate tile range
    tx_min, ty_max = lat_lon_to_tile(LAT_MIN, LON_MIN, ZOOM)
    tx_max, ty_min = lat_lon_to_tile(LAT_MAX, LON_MAX, ZOOM)

    # Add 1 tile padding
    tx_min -= 1
    ty_min -= 1
    tx_max += 1
    ty_max += 1

    cols = tx_max - tx_min + 1
    rows = ty_max - ty_min + 1
    print(f"  Downloading {cols}x{rows} = {cols * rows} tiles at zoom {ZOOM}...")

    # Create blank image
    img = Image.new("RGB", (cols * TILE_SIZE, rows * TILE_SIZE), (235, 238, 240))

    # Download and paste tiles
    for ty in range(ty_min, ty_max + 1):
        for tx in range(tx_min, tx_max + 1):
            tile_data = download_tile(tx, ty, ZOOM)
            if tile_data:
                from io import BytesIO
                tile_img = Image.open(BytesIO(tile_data))
                px = (tx - tx_min) * TILE_SIZE
                py = (ty - ty_min) * TILE_SIZE
                img.paste(tile_img, (px, py))

    # Crop to campus bounds
    x1, y1 = lat_lon_to_pixel(LAT_MAX, LON_MIN, ZOOM, tx_min, ty_min)
    x2, y2 = lat_lon_to_pixel(LAT_MIN, LON_MAX, ZOOM, tx_min, ty_min)

    # Add some pixel padding
    pad = 20
    x1 = max(0, x1 - pad)
    y1 = max(0, y1 - pad)
    x2 = min(img.width, x2 + pad)
    y2 = min(img.height, y2 + pad)

    campus = img.crop((x1, y1, x2, y2))

    # Clean map — no building markers (those are overlaid live by Pygame)

    # Save
    os.makedirs("assets", exist_ok=True)
    campus.save("assets/map.png", "PNG", optimize=True)
    print(f"  Saved: assets/map.png ({campus.width}x{campus.height}px)")
    print("Done!")


if __name__ == "__main__":
    main()
