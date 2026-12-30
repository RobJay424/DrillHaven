"""Slice 3x2 DrillHaven UI icon sheets into crisp 256x256 transparent RGBA PNGs."""
import os
from collections import deque
from PIL import Image

OUT_DIR = r"C:\Dev\DrillHaven\Art\UI\Icons"
SCRATCH_CHECK = r"C:\Users\User\.gemini\antigravity\brain\361c1932-58cb-4ada-8055-310b9277c977\scratch\icons_alpha_check.png"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(SCRATCH_CHECK), exist_ok=True)

SHEETS = [
    (
        r"C:\Users\User\.gemini\antigravity\brain\361c1932-58cb-4ada-8055-310b9277c977\icons_sheet_1_gear_1798541514329.jpg",
        [
            "T_Icon_WrenchScrap",
            "T_Icon_HandDrill",
            "T_Icon_CoilHammer",
            "T_Icon_GogglesScout",
            "T_Icon_MiningHelmet",
            "T_Icon_BackpackField",
        ],
    ),
    (
        r"C:\Users\User\.gemini\antigravity\brain\361c1932-58cb-4ada-8055-310b9277c977\icons_sheet_2_loot_1798541512733.jpg",
        [
            "T_Icon_HaulerRig",
            "T_Icon_ScrapAlloy",
            "T_Icon_SpiralCrystal",
            "T_Icon_BulkheadPlating",
            "T_Icon_AncientCore",
            "T_Icon_HavenLantern",
        ],
    ),
]


def remove_white_bg_floodfill(img: Image.Image) -> Image.Image:
    """Flood-fill near-white exterior pixels to transparent, with anti-aliased fringe cleanup."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    visited = [[False] * w for _ in range(h)]
    bg = [[False] * w for _ in range(h)]
    q = deque()

    def is_bg_candidate(r, g, b):
        # Near-white (handles slight JPEG compression noise)
        return r >= 232 and g >= 232 and b >= 232 and (max(r, g, b) - min(r, g, b)) <= 22

    # Seed all 4 border edges
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_bg_candidate(r, g, b):
                visited[y][x] = True
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x]:
                r, g, b, _ = px[x, y]
                if is_bg_candidate(r, g, b):
                    visited[y][x] = True
                    bg[y][x] = True
                    q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                visited[ny][nx] = True
                r, g, b, _ = px[nx, ny]
                if is_bg_candidate(r, g, b):
                    bg[ny][nx] = True
                    q.append((nx, ny))

    # Clear exterior background pixels
    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                px[x, y] = (0, 0, 0, 0)

    # Also clear enclosed pure-white holes (gear centers, lantern guard gaps, ring gaps)
    # Only target very flat neutral pure-white components (>= 24 px) so tinted specular highlights stay intact.
    vis2 = [[False] * w for _ in range(h)]
    def is_pure_white_hole(r, g, b, a):
        return a > 0 and r >= 244 and g >= 244 and b >= 244 and (max(r, g, b) - min(r, g, b)) <= 10

    for y in range(h):
        for x in range(w):
            if not vis2[y][x] and is_pure_white_hole(*px[x, y]):
                comp = []
                q2 = deque([(x, y)])
                vis2[y][x] = True
                while q2:
                    cx, cy = q2.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h and not vis2[ny][nx] and is_pure_white_hole(*px[nx, ny]):
                            vis2[ny][nx] = True
                            q2.append((nx, ny))
                if len(comp) >= 20:
                    for cx, cy in comp:
                        px[cx, cy] = (0, 0, 0, 0)

    # Anti-alias 2-pixel fringe bordering transparent background to eliminate white JPEG halos
    for _pass in range(2):
        updates = []
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                # Check if touching transparent pixel
                touches_bg = (
                    px[x - 1, y][3] == 0
                    or px[x + 1, y][3] == 0
                    or px[x, y - 1][3] == 0
                    or px[x, y + 1][3] == 0
                )
                if touches_bg:
                    lum = (r + g + b) / 3.0
                    sat = max(r, g, b) - min(r, g, b)
                    # Light neutral fringe -> soften alpha & de-matte against white
                    if lum > 175 and sat < 45:
                        new_a = int(max(0, min(255, (245 - lum) * 3.0)))
                        if new_a < 25:
                            updates.append((x, y, (0, 0, 0, 0)))
                        else:
                            # Darken slightly toward dark outline color (#1A2130)
                            t = new_a / 255.0
                            nr = int(r * t + 26 * (1 - t))
                            ng = int(g * t + 33 * (1 - t))
                            nb = int(b * t + 48 * (1 - t))
                            updates.append((x, y, (nr, ng, nb, new_a)))
        for x, y, val in updates:
            px[x, y] = val

    return rgba


def trim_and_pad_square(rgba: Image.Image, target_size: int = 256, pad_ratio: float = 0.08) -> Image.Image:
    bbox = rgba.getbbox()
    if not bbox:
        return Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    cropped = rgba.crop(bbox)
    cw, ch = cropped.size
    inner = int(target_size * (1.0 - 2 * pad_ratio))
    scale = min(inner / cw, inner / ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    canvas.paste(resized, ((target_size - nw) // 2, (target_size - nh) // 2), resized)
    return canvas


saved_icons = []
for sheet_path, names in SHEETS:
    im = Image.open(sheet_path)
    W, H = im.size
    cw = W / 3.0
    ch = H / 2.0
    for idx, name in enumerate(names):
        col = idx % 3
        row = idx // 3
        cell = im.crop((int(col * cw), int(row * ch), int((col + 1) * cw), int((row + 1) * ch)))
        cleaned = remove_white_bg_floodfill(cell)
        final_icon = trim_and_pad_square(cleaned, 256, pad_ratio=0.07)
        out_path = os.path.join(OUT_DIR, f"{name}.png")
        final_icon.save(out_path, "PNG")
        saved_icons.append((name, final_icon))
        print(f"Saved {out_path}")

# Generate verification contact sheet on Concept C tile color (#263145)
cols, rows = 4, 3
pad = 24
tile = 200
sheet_w = cols * tile + (cols + 1) * pad
sheet_h = rows * tile + (rows + 1) * pad
check = Image.new("RGBA", (sheet_w, sheet_h), (26, 33, 48, 255))
for idx, (name, icon) in enumerate(saved_icons):
    c = idx % cols
    r = idx // cols
    x = pad + c * (tile + pad)
    y = pad + r * (tile + pad)
    tile_bg = Image.new("RGBA", (tile, tile), (38, 49, 69, 255))
    check.paste(tile_bg, (x, y))
    scaled = icon.resize((176, 176), Image.Resampling.LANCZOS)
    check.paste(scaled, (x + 12, y + 12), scaled)

check.save(SCRATCH_CHECK, "PNG")
print(f"Contact sheet saved to {SCRATCH_CHECK}")
