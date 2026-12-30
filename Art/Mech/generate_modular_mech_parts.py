"""DRILLHAVEN Phase C — Modular Pocket-Mech Swappable Parts Library (15 Hardpoint-Aligned GLBs).
Matches Approved Visual Board 1: Tunnel Borer, Agile Hopper, Heavy Hauler, Scrap Brawler.
Strict Universal Hardpoint Contract (+X forward, +Z up, cm units):
  - Legs: Feet at Z=0, Waist Turntable Socket at (0, 0, 108)
  - Core: Mounts at Waist Socket (0, 0, 108); Shoulders at (0, +-96, 84); Back at (-72, 0, 82); Canopy at (0, 0, 136)
  - Canopies: Mounts at Canopy Socket (0, 0, 136)
  - Arms: Mounts at Shoulder Socket (0, +-96, 84) (mirror Y scale -1 for opposite arm!)
  - Back Pods: Mounts at Back Socket (-72, 0, 82)
4 Unified Paint Channels: PrimaryArmor, SecondaryTrim, InnerFrame, SpiralGlow (+ CanopyGlass).
"""
import math
import os
import sys

sys.path.insert(0, r"C:\Dev\DrillHaven\Art\Pilot")
import generate_pilot_and_loot_meshes as base

OUT_DIR = r"C:\Dev\DrillHaven\Art\Mech\ModularExports"
os.makedirs(OUT_DIR, exist_ok=True)

base.MAT_PALETTE.update({
    "PrimaryArmor":  ([0.78, 0.34, 0.16, 1.0], 0.22, 0.52, [0.0, 0.0, 0.0]),
    "SecondaryTrim": ([0.89, 0.82, 0.68, 1.0], 0.18, 0.58, [0.0, 0.0, 0.0]),
    "InnerFrame":    ([0.22, 0.25, 0.31, 1.0], 0.72, 0.40, [0.0, 0.0, 0.0]),
    "SpiralGlow":    ([0.22, 0.91, 0.95, 1.0], 0.05, 0.18, [0.60, 1.90, 2.00]),
    "CanopyGlass":   ([0.14, 0.22, 0.32, 1.0], 0.15, 0.14, [0.04, 0.10, 0.16]),
})
MATS = ["PrimaryArmor", "SecondaryTrim", "InnerFrame", "SpiralGlow", "CanopyGlass"]


def save(mb, name):
    p = os.path.join(OUT_DIR, f"{name}.glb")
    mb.export_glb(p)
    print(f"Exported {p}")


# =========================================================================
# 1. ANCHOR CORE CHASSIS (Mounts on Waist Z=0 -> Canopy Z=136)
# =========================================================================
def build_core_standard():
    mb = base.MeshBuilder(MATS)
    # Waist swivel ring (Z=0..24)
    mb.add_cylinder("InnerFrame", 46, 52, 24, sides=10, pos=(0, 0, 0))
    # Rounded chunky Sand-Land x Gurren-Lagann egg-boiler hull (centered Z=76)
    mb.add_octa_sphere("PrimaryArmor", 76, 82, 72, pos=(0, 0, 78))
    # Armored chest bumper & secondary cowl collar
    mb.add_box("SecondaryTrim", 34, 96, 36, pos=(64, 0, 56), rot=(0, 12, 0), bevel=6.0)
    mb.add_box("PrimaryArmor", 24, 118, 22, pos=(54, 0, 108), rot=(0, -18, 0), bevel=4.0)
    # Glowing chest Spiral Core emblem
    mb.add_cylinder("InnerFrame", 22, 22, 10, sides=10, pos=(70, 0, 56), rot=(0, 90, 0))
    mb.add_cylinder("SpiralGlow", 16, 16, 14, sides=10, pos=(72, 0, 56), rot=(0, 90, 0))
    # Recessed viewport glass frame on upper front chest
    mb.add_octa_sphere("CanopyGlass", 34, 48, 38, pos=(46, 0, 102))
    # Left & Right universal shoulder hardpoint drums at (0, +-88, 84)
    for s in (-1, 1):
        mb.add_cylinder("InnerFrame", 26, 26, 24, sides=10, pos=(0, s * 76, 84), rot=(s * -90, 0, 0))
        mb.add_box("SecondaryTrim", 56, 28, 44, pos=(0, s * 84, 104), rot=(s * -16, 0, 0), bevel=5.0)
    # Dorsal collar ring (Canopy & Act 2 Mega-Mech Head-Dock alignment ring!)
    mb.add_cylinder("InnerFrame", 56, 52, 16, sides=12, pos=(0, 0, 128))
    # Rear backpack hardpoint plate at (-72, 0, 82)
    mb.add_box("InnerFrame", 22, 74, 62, pos=(-68, 0, 82), bevel=4.0)
    save(mb, "SM_MechPart_Core_Standard")


# =========================================================================
# 2. THREE SWAPPABLE CANOPIES (Origin at Core Canopy Ring)
# =========================================================================
def build_canopies():
    # A. Cozy Open-View Glass Dome
    mb = base.MeshBuilder(MATS)
    mb.add_cylinder("SecondaryTrim", 54, 52, 12, sides=12, pos=(0, 0, 0))
    mb.add_octa_sphere("CanopyGlass", 48, 48, 44, pos=(4, 0, 18))
    mb.add_box("PrimaryArmor", 56, 14, 44, pos=(-12, 0, 26), bevel=3.0)
    mb.add_cylinder("SpiralGlow", 10, 10, 8, sides=8, pos=(44, 0, 32), rot=(0, 90, 0))
    save(mb, "SM_MechPart_Canopy_GlassDome")

    # B. Gurren-Style Armored Battle Visor + V-Crest
    mb = base.MeshBuilder(MATS)
    mb.add_cylinder("PrimaryArmor", 54, 48, 38, sides=8, pos=(0, 0, 0))
    mb.add_box("SpiralGlow", 18, 72, 14, pos=(42, 0, 22), bevel=2.0)
    # Bold anime V-fin crest horns
    for s in (-1, 1):
        mb.add_box("SecondaryTrim", 16, 58, 12, pos=(42, s * 34, 44), rot=(s * 28, -14, s * -16), bevel=2.0)
    mb.add_box("SecondaryTrim", 34, 24, 18, pos=(0, 0, 40), bevel=3.0)
    save(mb, "SM_MechPart_Canopy_BattleVisor")

    # C. Industrial Twin-Lens Scout Hood + Roof Headlamp
    mb = base.MeshBuilder(MATS)
    mb.add_box("PrimaryArmor", 78, 86, 44, pos=(0, 0, 22), bevel=8.0)
    for s in (-1, 1):
        mb.add_cylinder("InnerFrame", 18, 18, 14, sides=10, pos=(36, s * 22, 22), rot=(0, 90, 0))
        mb.add_cylinder("SpiralGlow", 13, 13, 16, sides=10, pos=(38, s * 22, 22), rot=(0, 90, 0))
    mb.add_cylinder("SecondaryTrim", 14, 14, 22, sides=8, pos=(18, 0, 50), rot=(0, 90, 0))
    mb.add_cylinder("SpiralGlow", 10, 10, 10, sides=8, pos=(36, 0, 50), rot=(0, 90, 0))
    save(mb, "SM_MechPart_Canopy_ScoutHood")


# =========================================================================
# 3. FOUR SWAPPABLE LEG RIGS (Feet Z=0, Waist Socket at Z=108!)
# =========================================================================
def build_legs():
    # A. Bipedal Muscular Hydraulic Brawler Legs
    mb = base.MeshBuilder(MATS)
    mb.add_box("InnerFrame", 64, 98, 26, pos=(0, 0, 96), bevel=4.0)
    for s in (-1, 1):
        mb.add_box("PrimaryArmor", 44, 42, 48, pos=(6, s * 46, 68), rot=(0, -8, 0), bevel=6.0)
        mb.add_cylinder("SecondaryTrim", 18, 18, 44, sides=8, pos=(20, s * 46, 52), rot=(90, 0, 0))
        mb.add_box("PrimaryArmor", 48, 44, 46, pos=(-2, s * 48, 30), bevel=6.0)
        mb.add_box("SecondaryTrim", 74, 50, 22, pos=(10, s * 48, 11), bevel=5.0)
    save(mb, "SM_MechPart_Legs_Biped")

    # B. Reverse-Joint Agile Hopper Legs (Sleek Spring Bird-Joints!)
    mb = base.MeshBuilder(MATS)
    mb.add_box("InnerFrame", 56, 86, 22, pos=(0, 0, 98), bevel=4.0)
    for s in (-1, 1):
        # Forward-angled thigh
        mb.add_box("PrimaryArmor", 52, 28, 34, pos=(18, s * 48, 82), rot=(0, 28, 0), bevel=4.0)
        # Backward-bent spring knee
        mb.add_cylinder("SecondaryTrim", 16, 16, 34, sides=8, pos=(-10, s * 48, 56), rot=(90, 0, 0))
        mb.add_box("InnerFrame", 22, 20, 56, pos=(4, s * 48, 66), rot=(0, -34, 0), bevel=2.0)
        # Long agile shin + hydraulic talon toes
        mb.add_box("PrimaryArmor", 24, 24, 58, pos=(6, s * 48, 30), rot=(0, 18, 0), bevel=4.0)
        mb.add_box("SecondaryTrim", 62, 34, 14, pos=(18, s * 48, 7), bevel=3.0)
        mb.add_box("InnerFrame", 32, 18, 12, pos=(-16, s * 48, 6), bevel=2.0)
    save(mb, "SM_MechPart_Legs_ReverseJoint")

    # C. Heavy Hauler Wide Tank Treads!
    mb = base.MeshBuilder(MATS)
    mb.add_box("PrimaryArmor", 118, 110, 42, pos=(0, 0, 86), bevel=8.0)
    mb.add_box("SecondaryTrim", 124, 44, 24, pos=(0, 0, 88), bevel=4.0)
    for s in (-1, 1):
        # Wide armored tread housing
        mb.add_box("InnerFrame", 184, 54, 56, pos=(0, s * 78, 30), bevel=10.0)
        mb.add_box("PrimaryArmor", 148, 58, 22, pos=(0, s * 78, 56), bevel=4.0)
        # Road wheels + drive sprockets
        for wx in (-68, -22, 22, 68):
            mb.add_cylinder("SecondaryTrim", 20, 20, 58, sides=10, pos=(wx, s * 78, 24), rot=(90, 0, 0))
    save(mb, "SM_MechPart_Legs_TankTreads")

    # D. Tunnel Borer 4-Legged Spider Quad Anchors!
    mb = base.MeshBuilder(MATS)
    mb.add_cylinder("PrimaryArmor", 62, 54, 34, sides=8, pos=(0, 0, 76))
    mb.add_cylinder("InnerFrame", 44, 48, 14, sides=8, pos=(0, 0, 96))
    for deg in (40, 140, 220, 320):
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        # Upper splayed spider femur
        mb.add_box("InnerFrame", 74, 22, 22, pos=(ux * 66, uy * 66, 86), rot=(0, -14, deg), bevel=3.0)
        # Armored knee cap
        mb.add_box("PrimaryArmor", 32, 32, 32, pos=(ux * 98, uy * 98, 92), rot=(0, 0, deg), bevel=5.0)
        # Anchoring lower leg piston down to Z=0
        mb.add_box("PrimaryArmor", 24, 24, 86, pos=(ux * 114, uy * 114, 48), rot=(0, 14, deg), bevel=4.0)
        # Wide ground-spike foot pad
        mb.add_cylinder("SecondaryTrim", 26, 16, 14, sides=6, pos=(ux * 124, uy * 124, 0))
    save(mb, "SM_MechPart_Legs_SpiderQuad")


# =========================================================================
# 4. FOUR SWAPPABLE ARM WEAPONS (Origin at Shoulder Joint, extends +X / -Z)
# =========================================================================
def build_arms():
    # A. 5-Finger Brawler Gauntlet
    mb = base.MeshBuilder(MATS)
    mb.add_box("PrimaryArmor", 58, 52, 46, pos=(0, 16, 8), bevel=7.0)  # Pauldron
    mb.add_cylinder("InnerFrame", 18, 18, 56, sides=8, pos=(6, 22, -46), rot=(0, 10, 0))
    mb.add_box("PrimaryArmor", 68, 48, 48, pos=(36, 24, -56), bevel=7.0)  # Heavy forearm
    mb.add_box("SecondaryTrim", 36, 52, 46, pos=(78, 24, -56), bevel=5.0)  # Big knuckles
    for fz in (-70, -56, -42):
        mb.add_box("InnerFrame", 22, 16, 11, pos=(98, 24, fz), bevel=2.0)
    save(mb, "SM_MechPart_Arm_BrawlerFist")

    # B. Pioneer Spiral Auger Drill (Chunky Multi-Stage Fluted Cone!)
    mb = base.MeshBuilder(MATS)
    mb.add_box("PrimaryArmor", 58, 52, 46, pos=(0, 16, 8), bevel=7.0)
    mb.add_cylinder("InnerFrame", 22, 22, 48, sides=8, pos=(8, 22, -42), rot=(0, 14, 0))
    mb.add_box("PrimaryArmor", 54, 50, 50, pos=(32, 24, -46), bevel=6.0)
    # Glowing cyan drill drive collar
    mb.add_cylinder("SpiralGlow", 30, 30, 16, sides=10, pos=(58, 24, -46), rot=(0, 90, 0))
    # Stepped multi-ring spiral auger cone (+X)
    for idx, (xo, r0, r1, h) in enumerate([(72, 34, 26, 30), (100, 28, 20, 30), (128, 22, 12, 30), (156, 14, 2, 32)]):
        mb.add_cylinder("InnerFrame" if idx % 2 == 0 else "SecondaryTrim", r0, r1, h, sides=8, pos=(xo, 24, -46), rot=(0, 90, 0))
    save(mb, "SM_MechPart_Arm_AugerDrill")

    # C. Heavy Pneumatic Pile-Bunker Slam Hammer!
    mb = base.MeshBuilder(MATS)
    mb.add_box("PrimaryArmor", 64, 56, 50, pos=(0, 18, 10), bevel=7.0)
    mb.add_box("InnerFrame", 32, 32, 62, pos=(6, 24, -36), bevel=4.0)
    # Massive pneumatic housing + hydraulic piston rod
    mb.add_box("PrimaryArmor", 84, 52, 54, pos=(44, 24, -52), bevel=7.0)
    mb.add_cylinder("InnerFrame", 14, 14, 48, sides=8, pos=(82, 24, -52), rot=(0, 90, 0))
    # Huge flat impact ram head with glowing core strip
    mb.add_box("SecondaryTrim", 36, 72, 72, pos=(130, 24, -52), bevel=6.0)
    mb.add_box("SpiralGlow", 10, 56, 14, pos=(114, 24, -52), bevel=2.0)
    save(mb, "SM_MechPart_Arm_PileBunker")

    # D. Precision Plasma Cutter Blade Arm!
    mb = base.MeshBuilder(MATS)
    mb.add_box("PrimaryArmor", 52, 44, 38, pos=(0, 14, 8), bevel=6.0)
    mb.add_cylinder("InnerFrame", 15, 15, 48, sides=8, pos=(8, 20, -40), rot=(0, 12, 0))
    mb.add_box("SecondaryTrim", 56, 36, 36, pos=(36, 22, -46), bevel=5.0)
    # Glowing plasma emitter prongs + long sleek energy blade
    mb.add_box("InnerFrame", 28, 18, 30, pos=(70, 22, -46), bevel=3.0)
    mb.add_box("SpiralGlow", 96, 8, 24, pos=(128, 22, -46), rot=(0, -6, 0), bevel=3.0)
    save(mb, "SM_MechPart_Arm_PlasmaCutter")


# =========================================================================
# 5. THREE SWAPPABLE BACK PODS (Origin at Core Back Mount Plate)
# =========================================================================
def build_back_pods():
    # A. Heavy Hauler Flatbed Cargo Rack (Diegetic Crates + Glowing Crystals!)
    mb = base.MeshBuilder(MATS)
    mb.add_box("InnerFrame", 86, 134, 16, pos=(-46, 0, 18), bevel=3.0)
    # Side cage rails
    for s in (-1, 1):
        mb.add_box("InnerFrame", 82, 10, 54, pos=(-46, s * 62, 48), bevel=2.0)
    mb.add_box("InnerFrame", 10, 130, 54, pos=(-84, 0, 48), bevel=2.0)
    # Physical stacked cargo crates & glowing Spiral Crystal cluster!
    mb.add_box("SecondaryTrim", 52, 52, 48, pos=(-44, 28, 50), rot=(0, 0, 6), bevel=4.0)
    mb.add_box("PrimaryArmor", 44, 44, 34, pos=(-46, 26, 88), rot=(0, 0, -8), bevel=3.0)
    for ox, oy, oz, h, tilt in [(-46, -28, 26, 72, 12), (-32, -40, 26, 54, -18), (-58, -18, 26, 58, 22)]:
        mb.add_cylinder("SpiralGlow", 14, 2, h, sides=5, pos=(ox, oy, oz), rot=(tilt, -10, 0))
    save(mb, "SM_MechPart_Back_CargoRack")

    # B. Agile Hopper Twin Jet Boosters!
    mb = base.MeshBuilder(MATS)
    mb.add_box("InnerFrame", 32, 82, 48, pos=(-18, 0, 4), bevel=4.0)
    for s in (-1, 1):
        # Swept-back winglet pod
        mb.add_box("PrimaryArmor", 68, 28, 34, pos=(-42, s * 46, 24), rot=(s * -18, -28, s * 12), bevel=5.0)
        mb.add_box("SecondaryTrim", 56, 12, 18, pos=(-46, s * 54, 34), rot=(s * -18, -28, s * 12), bevel=2.0)
        # Thruster bell + glowing plasma nozzle
        mb.add_cylinder("InnerFrame", 22, 16, 28, sides=10, pos=(-74, s * 46, 8), rot=(0, -118, 0))
        mb.add_cylinder("SpiralGlow", 15, 8, 18, sides=10, pos=(-84, s * 46, 2), rot=(0, -118, 0))
    save(mb, "SM_MechPart_Back_JumpBoosters")

    # C. Tunnel Borer Auxiliary Triple Spiral Battery Bank!
    mb = base.MeshBuilder(MATS)
    mb.add_box("InnerFrame", 38, 108, 64, pos=(-22, 0, 0), bevel=4.0)
    for idx, oy in enumerate([-36, 0, 36]):
        oz = 18 if idx == 1 else 6
        mb.add_cylinder("SecondaryTrim", 18, 18, 14, sides=10, pos=(-44, oy, oz - 28), rot=(0, -18, 0))
        mb.add_cylinder("SpiralGlow", 15, 15, 58, sides=10, pos=(-48, oy, oz - 16), rot=(0, -18, 0))
        mb.add_cylinder("PrimaryArmor", 19, 16, 18, sides=10, pos=(-64, oy, oz + 36), rot=(0, -18, 0))
    save(mb, "SM_MechPart_Back_BatteryBank")


if __name__ == "__main__":
    build_core_standard()
    build_canopies()
    build_legs()
    build_arms()
    build_back_pods()
    print("All 15 Phase C modular Pocket-Mech GLB parts generated cleanly!")
