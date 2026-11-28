"""
Pure-stdlib script to generate minimal valid Tauri icon assets.
No Pillow required — uses only struct, zlib, io, os.
"""
import struct, zlib, os

NOIR_COLOR = (10, 9, 15, 255)   # near-black with full alpha

# ---------------------------------------------------------------------------
# PNG helpers
# ---------------------------------------------------------------------------

def _chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
    return struct.pack('>I', len(data)) + ctype + data + struct.pack('>I', crc)

def make_png(width: int, height: int, color=NOIR_COLOR) -> bytes:
    """Return bytes for a minimal valid RGBA PNG filled with *color*."""
    # Build raw image data: filter byte 0x00 (None) + RGBA per pixel
    row = b'\x00' + bytes([color[i % 4] for i in range(width * 4)])
    raw = row * height
    compressed = zlib.compress(raw, 9)
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    return (
        b'\x89PNG\r\n\x1a\n'
        + _chunk(b'IHDR', ihdr_data)
        + _chunk(b'IDAT', compressed)
        + _chunk(b'IEND', b'')
    )

# ---------------------------------------------------------------------------
# ICO helpers — embed PNG directly (Vista+ ICO-PNG format)
# ---------------------------------------------------------------------------

def make_ico(*png_entries) -> bytes:
    """
    Build a Windows ICO file embedding PNG images.
    *png_entries* is a list of (size_px, png_bytes) tuples.
    """
    num = len(png_entries)
    header = struct.pack('<HHH', 0, 1, num)   # reserved=0, type=1 (ICO), count
    offset = 6 + num * 16
    directory = b''
    data = b''
    for size_px, png_bytes in png_entries:
        # Width/height fields: 0 means 256 for sizes >= 256
        w = size_px if size_px < 256 else 0
        h = size_px if size_px < 256 else 0
        entry = struct.pack('<BBBBHHII',
                            w, h,
                            0,       # color count (0 for PNG)
                            0,       # reserved
                            1,       # color planes
                            32,      # bits per pixel
                            len(png_bytes),
                            offset)
        directory += entry
        offset += len(png_bytes)
        data += png_bytes
    return header + directory + data

# ---------------------------------------------------------------------------
# ICNS helpers — minimal placeholder for macOS (not needed on Windows CI)
# ---------------------------------------------------------------------------

def make_icns(png_128: bytes) -> bytes:
    """Return a minimal ICNS file wrapping a 128×128 PNG as 'ic08'."""
    icon_type = b'ic08'
    chunk_len = 8 + len(png_128)
    total_len = 8 + chunk_len
    return (
        b'icns'
        + struct.pack('>I', total_len)
        + icon_type
        + struct.pack('>I', chunk_len)
        + png_128
    )

# ---------------------------------------------------------------------------
# Main — generate all required Tauri icon assets
# ---------------------------------------------------------------------------

out_dir = os.path.join(os.path.dirname(__file__), '..', 'apps', 'desktop', 'src-tauri', 'icons')
out_dir = os.path.normpath(out_dir)
os.makedirs(out_dir, exist_ok=True)

print(f"Output directory: {out_dir}")

# Generate PNGs at all required sizes
sizes = [32, 128]
pngs = {}
for sz in sizes:
    data = make_png(sz, sz, NOIR_COLOR)
    path = os.path.join(out_dir, f'{sz}x{sz}.png')
    with open(path, 'wb') as f:
        f.write(data)
    pngs[sz] = data
    print(f"  Written {path} ({len(data)} bytes)")

# Generate ICO embedding 32x32 and 128x128
ico_data = make_ico((32, pngs[32]), (128, pngs[128]))
ico_path = os.path.join(out_dir, 'icon.ico')
with open(ico_path, 'wb') as f:
    f.write(ico_data)
print(f"  Written {ico_path} ({len(ico_data)} bytes)")

# Generate ICNS placeholder (macOS, referenced by tauri.conf.json)
icns_data = make_icns(pngs[128])
icns_path = os.path.join(out_dir, 'icon.icns')
with open(icns_path, 'wb') as f:
    f.write(icns_data)
print(f"  Written {icns_path} ({len(icns_data)} bytes)")

print("\nAll icon assets generated successfully.")
