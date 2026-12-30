"""Generate 3 distinct stylized low-poly enemy GLB meshes + projectile orb for DRILLHAVEN.
Uses the verified UE 5.9 pure-Python MeshBuilder (UE cm coordinates: +X forward, +Z up).
"""
import math
import os
import sys

sys.path.insert(0, r"C:\Dev\DrillHaven\Art\Pilot")
import generate_pilot_and_loot_meshes as base

OUT_DIR = r"C:\Dev\DrillHaven\Art\Enemies\Exports"
os.makedirs(OUT_DIR, exist_ok=True)

# Extend Lookbook material palette with enemy armor & emissive telegraph colors
base.MAT_PALETTE.update({
    "SlateArmor":   ([0.22, 0.27, 0.36, 1.0], 0.50, 0.48, [0.0, 0.0, 0.0]),
    "Obsidian":     ([0.10, 0.12, 0.18, 1.0], 0.45, 0.38, [0.0, 0.0, 0.0]),
    "CrimsonGlow":  ([1.00, 0.20, 0.26, 1.0], 0.00, 0.20, [1.80, 0.22, 0.28]),
    "AmberGlow":    ([1.00, 0.62, 0.14, 1.0], 0.00, 0.20, [1.70, 0.95, 0.18]),
    "VioletGlow":   ([0.85, 0.28, 1.00, 1.0], 0.00, 0.18, [1.55, 0.38, 1.90]),
})

ALL_MATS = list(base.MAT_PALETTE.keys())


# =========================================================================
# 1. SCRAP SKITTERER (Fast 4-Legged Burrow Beetle — 120cm wide, 85cm tall, Z=0 ground)
# =========================================================================
def build_skitterer():
    mb = base.MeshBuilder(ALL_MATS)
    # Armored beetle carapace (centered Z=46)
    mb.add_octa_sphere("RustRed", 52, 44, 28, pos=(0, 0, 46))
    # Top iron spine crest
    mb.add_box("Gunmetal", 68, 26, 16, pos=(-6, 0, 68), rot=(0, -6, 0), bevel=3.5)
    # Rear exhaust pipes
    for side in (-1, 1):
        mb.add_cylinder("Bronze", 9, 10, 32, sides=8, pos=(-46, side * 19, 46), rot=(0, -70, 0))
    # Glowing crimson eye visor (+X front)
    mb.add_box("CrimsonGlow", 16, 44, 13, pos=(48, 0, 48), bevel=2.0)
    # Twin snapping mandibles (+X front)
    for side in (-1, 1):
        mb.add_cylinder("Gunmetal", 9, 2, 44, sides=5, pos=(48, side * 20, 34), rot=(0, 88, side * -18))
    # 4 splayed arachnid legs reaching down to Z=0
    for lx, ly in [(24, 34), (24, -34), (-28, 34), (-28, -34)]:
        s = 1 if ly > 0 else -1
        mb.add_box("Gunmetal", 12, 38, 12, pos=(lx, ly + s * 14, 42), rot=(s * -24, 0, 0), bevel=2.0)
        mb.add_cylinder("Bronze", 3, 8, 44, sides=6, pos=(lx * 1.15, ly + s * 32, 0), rot=(s * 14, 0, 0))
    out = os.path.join(OUT_DIR, "SM_Enemy_Skitterer.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


# =========================================================================
# 2. BORE CRUSHER (Heavy Industrial Scrap Golem — ~250cm tall, Z=0 ground)
# =========================================================================
def build_crusher():
    mb = base.MeshBuilder(ALL_MATS)
    # Chunky Armored Feet & Legs (Z=0 -> 96)
    for s in (-1, 1):
        mb.add_box("Gunmetal", 58, 40, 24, pos=(6, s * 44, 12), bevel=4.0)
        mb.add_box("SlateArmor", 38, 36, 66, pos=(0, s * 44, 54), bevel=4.0)
        mb.add_box("Ochre", 16, 38, 18, pos=(18, s * 44, 68), bevel=3.0)

    # Heavy Pelvis & Wide Armored Boiler Torso (Z=94 -> 222)
    mb.add_box("Gunmetal", 72, 108, 32, pos=(0, 0, 96), bevel=5.0)
    mb.add_box("SlateArmor", 98, 140, 106, pos=(4, 0, 162), bevel=10.0)
    mb.add_box("Ochre", 22, 118, 30, pos=(52, 0, 194), bevel=4.0)

    # Shoulder Pauldrons
    for s in (-1, 1):
        mb.add_box("Ochre", 76, 52, 48, pos=(2, s * 86, 206), rot=(s * -12, 0, 0), bevel=6.0)

    # Glowing Amber Furnace Core on Chest (+X)
    mb.add_cylinder("Bronze", 31, 31, 12, sides=10, pos=(48, 0, 148), rot=(0, 90, 0))
    mb.add_cylinder("AmberGlow", 24, 24, 16, sides=10, pos=(50, 0, 148), rot=(0, 90, 0))

    # Squat Armored Head Dome + Crimson Slit Visor
    mb.add_cylinder("Gunmetal", 34, 30, 38, sides=8, pos=(10, 0, 214))
    mb.add_box("CrimsonGlow", 16, 44, 11, pos=(38, 0, 234), bevel=2.0)

    # Twin Exhaust Smokestacks on Back
    for s in (-1, 1):
        mb.add_cylinder("Gunmetal", 12, 10, 74, sides=8, pos=(-46, s * 36, 196), rot=(0, -14, 0))

    # Massive Pneumatic Crusher Arms & Oversized Hammer Fists
    for s in (-1, 1):
        mb.add_cylinder("Gunmetal", 18, 18, 72, sides=8, pos=(10, s * 96, 120), rot=(s * -10, 12, 0))
        mb.add_box("Gunmetal", 66, 50, 56, pos=(36, s * 104, 96), bevel=6.0)
        mb.add_box("Ochre", 16, 42, 44, pos=(68, s * 104, 96), bevel=3.0)

    out = os.path.join(OUT_DIR, "SM_Enemy_Crusher.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


# =========================================================================
# 3. SPIRAL SPITTER (Hovering Gyroscope Crystal Drone — centered Z=145cm)
# =========================================================================
def build_spitter():
    mb = base.MeshBuilder(ALL_MATS)
    cz = 145.0

    # Central Obsidian Faceted Core
    mb.add_octa_sphere("Obsidian", 46, 42, 42, pos=(0, 0, cz))

    # Glowing Violet Spiral Eye Lens (+X front)
    mb.add_cylinder("Bronze", 28, 28, 12, sides=10, pos=(38, 0, cz), rot=(0, 90, 0))
    mb.add_cylinder("VioletGlow", 22, 22, 16, sides=10, pos=(42, 0, cz), rot=(0, 90, 0))

    # Outer Tilted Brass Gyroscope Ring (12 faceted segments)
    ring_r = 72.0
    n_seg = 12
    for i in range(n_seg):
        ang = (2.0 * math.pi * i) / n_seg
        x = math.cos(ang) * ring_r
        y = math.sin(ang) * ring_r
        z_off = math.sin(ang) * 18.0
        mb.add_box("Bronze", 12, 36, 10, pos=(x, y, cz + z_off), rot=(14, 0, math.degrees(ang)), bevel=2.0)

    # 3 Floating Violet Crystal Fin Blades around rear
    for deg in (0, 120, 240):
        rad = math.radians(deg)
        fy = math.sin(rad) * 58.0
        fz = cz + math.cos(rad) * 58.0
        mb.add_cylinder("VioletGlow", 14, 2, 56, sides=5, pos=(-32, fy, fz), rot=(deg, -72, 0))

    # Bottom Hover Thruster Cone + Core Glow
    mb.add_cylinder("Gunmetal", 6, 22, 34, sides=8, pos=(0, 0, cz - 66))
    mb.add_octa_sphere("VioletGlow", 14, 14, 14, pos=(0, 0, cz - 72))

    out = os.path.join(OUT_DIR, "SM_Enemy_Spitter.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


# =========================================================================
# 4. SPIRAL SPITTER PROJECTILE ORB (Glowing Energy Bolt — 38cm dia)
# =========================================================================
def build_projectile():
    mb = base.MeshBuilder(ALL_MATS)
    mb.add_octa_sphere("VioletGlow", 24, 17, 17, pos=(0, 0, 0))
    mb.add_octa_sphere("CrimsonGlow", 12, 22, 22, pos=(-10, 0, 0))
    out = os.path.join(OUT_DIR, "SM_Enemy_ProjectileOrb.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


if __name__ == "__main__":
    build_skitterer()
    build_crusher()
    build_spitter()
    build_projectile()
    print("All 4 stylized enemy GLBs generated cleanly!")
