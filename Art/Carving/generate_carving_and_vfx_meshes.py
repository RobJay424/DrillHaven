"""DRILLHAVEN Phase B — Tool-Reactive Carving Reliefs, Stylized Debris Chunks & Anime VFX Meshes.
Pure-Python GLB generator (UE 5.9 verified axis mapping: +X forward, +Z up, cm units).
"""
import math
import os
import sys

sys.path.insert(0, r"C:\Dev\DrillHaven\Art\Pilot")
import generate_pilot_and_loot_meshes as base

OUT_DIR = r"C:\Dev\DrillHaven\Art\Carving\Exports"
os.makedirs(OUT_DIR, exist_ok=True)

base.MAT_PALETTE.update({
    "RockStrata":     ([0.68, 0.30, 0.16, 1.0], 0.05, 0.86, [0.0, 0.0, 0.0]),
    "RockCarved":     ([0.28, 0.20, 0.22, 1.0], 0.08, 0.78, [0.0, 0.0, 0.0]),
    "CrackInk":       ([0.08, 0.10, 0.16, 1.0], 0.00, 0.95, [0.0, 0.0, 0.0]),
    "DustCream":      ([0.94, 0.88, 0.76, 1.0], 0.00, 0.92, [0.08, 0.06, 0.04]),
    "SpiralVortex":   ([0.28, 0.92, 0.98, 1.0], 0.00, 0.18, [0.55, 1.85, 2.10]),
    "ImpactFlash":    ([0.85, 0.98, 1.00, 1.0], 0.00, 0.10, [1.50, 2.40, 2.60]),
})
ALL_MATS = list(base.MAT_PALETTE.keys())


def build_rock_bay_borehole():
    """Panel 1: Layered rock slab with a neat narrow Pilot Hand-Drill cylindrical borehole (r=32cm) + outer bevel."""
    mb = base.MeshBuilder(ALL_MATS)
    # Build rock wall around a clean circular borehole centered at (0, 0, 130) along X axis!
    # 12 radial wedge sectors forming a 320cm wide x 320cm tall x 140cm deep rock wall with a clean r=32cm hole
    cx, cz = 0.0, 130.0
    r_in = 32.0
    r_out_y = 155.0
    r_out_z_top = 310.0
    r_out_z_bot = 0.0
    x_front = -70.0
    x_back = 70.0
    n = 12
    for i in range(n):
        a0 = 2.0 * math.pi * i / n
        a1 = 2.0 * math.pi * (i + 1) / n
        # Inner hole ring
        y0i, z0i = math.cos(a0) * r_in, cz + math.sin(a0) * r_in
        y1i, z1i = math.cos(a1) * r_in, cz + math.sin(a1) * r_in
        # Outer square-ish rock boundary clamped to wall box
        def clamp_out(ang):
            dy, dz = math.cos(ang), math.sin(ang)
            t = 9999.0
            if abs(dy) > 1e-5:
                t = min(t, (r_out_y if dy > 0 else -r_out_y) / dy)
            if abs(dz) > 1e-5:
                t = min(t, ((r_out_z_top - cz) if dz > 0 else (r_out_z_bot - cz)) / dz)
            return dy * t, cz + dz * t
        y0o, z0o = clamp_out(a0)
        y1o, z1o = clamp_out(a1)
        ref = (0.0, (y0i + y1i + y0o + y1o) * 0.25, (z0i + z1i + z0o + z1o) * 0.25)
        # Front face
        mb.add_quad_outward("RockStrata", (x_front, y0i, z0i), (x_front, y0o, z0o), (x_front, y1o, z1o), (x_front, y1i, z1i), (x_front + 40, ref[1], ref[2]))
        # Back face
        mb.add_quad_outward("RockStrata", (x_back, y0i, z0i), (x_back, y1i, z1i), (x_back, y1o, z1o), (x_back, y0o, z0o), (x_back - 40, ref[1], ref[2]))
        # Outer wall rim
        mb.add_quad_outward("RockStrata", (x_front, y0o, z0o), (x_back, y0o, z0o), (x_back, y1o, z1o), (x_front, y1o, z1o), (0, 0, cz))
        # Inner carved borehole barrel (RockCarved!)
        mb.add_quad_outward("RockCarved", (x_front, y0i, z0i), (x_front, y1i, z1i), (x_back, y1i, z1i), (x_back, y0i, z0i), (0, y0i * 2.0, z0i + (z0i - cz)))
    # Back cap inside borehole so it's a neat drilled pocket
    mb.add_box("CrackInk", 14, 72, 72, pos=(56, 0, cz))
    out = os.path.join(OUT_DIR, "SM_Carve_BoreholeWall.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


def build_rock_bay_hammer_crater():
    """Panel 2: Layered rock wall with a jagged concave Coil Hammer crater (r=95cm) & inked radial cracks!"""
    mb = base.MeshBuilder(ALL_MATS)
    cz = 145.0
    r_mid = 88.0
    r_out_y = 155.0
    r_out_z_top = 310.0
    r_out_z_bot = 0.0
    x_front = -70.0
    x_back = 70.0
    x_crater = 12.0
    n = 10
    for i in range(n):
        a0 = 2.0 * math.pi * i / n
        a1 = 2.0 * math.pi * (i + 1) / n
        j0 = 1.0 + 0.16 * math.sin(i * 2.7)
        j1 = 1.0 + 0.16 * math.sin((i + 1) * 2.7)
        y0i, z0i = math.cos(a0) * r_mid * j0, cz + math.sin(a0) * r_mid * j0
        y1i, z1i = math.cos(a1) * r_mid * j1, cz + math.sin(a1) * r_mid * j1
        def clamp_out(ang):
            dy, dz = math.cos(ang), math.sin(ang)
            t = 9999.0
            if abs(dy) > 1e-5:
                t = min(t, (r_out_y if dy > 0 else -r_out_y) / dy)
            if abs(dz) > 1e-5:
                t = min(t, ((r_out_z_top - cz) if dz > 0 else (r_out_z_bot - cz)) / dz)
            return dy * t, cz + dz * t
        y0o, z0o = clamp_out(a0)
        y1o, z1o = clamp_out(a1)
        mb.add_quad_outward("RockStrata", (x_front, y0i, z0i), (x_front, y0o, z0o), (x_front, y1o, z1o), (x_front, y1i, z1i), (x_front + 40, (y0o + y1o) * 0.5, (z0o + z1o) * 0.5))
        mb.add_quad_outward("RockStrata", (x_back, y0i, z0i), (x_back, y1i, z1i), (x_back, y1o, z1o), (x_back, y0o, z0o), (x_back - 40, (y0o + y1o) * 0.5, (z0o + z1o) * 0.5))
        mb.add_quad_outward("RockStrata", (x_front, y0o, z0o), (x_back, y0o, z0o), (x_back, y1o, z1o), (x_front, y1o, z1o), (0, 0, cz))
        # Concave fractured crater bowl faces pointing back toward center
        mb.add_tri_outward("RockCarved", (x_front, y0i, z0i), (x_front, y1i, z1i), (x_crater, 0, cz), (x_crater + 60, 0, cz))
        # Radial inked crack lines radiating outward from crater rim
        if i % 2 == 0:
            ym, zm = (y0i * 0.55 + y0o * 0.45), (z0i * 0.55 + z0o * 0.45)
            mb.add_box("CrackInk", 8, 52, 7, pos=(x_front - 2, ym, zm), rot=(math.degrees(a0), 0, 0))
    out = os.path.join(OUT_DIR, "SM_Carve_HammerCraterWall.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


def build_rock_bay_auger_tunnel():
    """Panel 3: Massive walkable circular Mech Auger Drill tunnel (250cm dia) with spiral-grooved barrel!"""
    mb = base.MeshBuilder(ALL_MATS)
    cz = 140.0
    r_in = 122.0
    r_out_y = 210.0
    r_out_z_top = 340.0
    r_out_z_bot = 0.0
    x_front = -130.0
    x_back = 130.0
    n = 16
    for i in range(n):
        a0 = 2.0 * math.pi * i / n
        a1 = 2.0 * math.pi * (i + 1) / n
        y0i, z0i = math.cos(a0) * r_in, max(2.0, cz + math.sin(a0) * r_in)
        y1i, z1i = math.cos(a1) * r_in, max(2.0, cz + math.sin(a1) * r_in)
        def clamp_out(ang):
            dy, dz = math.cos(ang), math.sin(ang)
            t = 9999.0
            if abs(dy) > 1e-5:
                t = min(t, (r_out_y if dy > 0 else -r_out_y) / dy)
            if abs(dz) > 1e-5:
                t = min(t, ((r_out_z_top - cz) if dz > 0 else (r_out_z_bot - cz)) / dz)
            return dy * t, cz + dz * t
        y0o, z0o = clamp_out(a0)
        y1o, z1o = clamp_out(a1)
        mb.add_quad_outward("RockStrata", (x_front, y0i, z0i), (x_front, y0o, z0o), (x_front, y1o, z1o), (x_front, y1i, z1i), (x_front + 50, (y0o + y1o) * 0.5, (z0o + z1o) * 0.5))
        mb.add_quad_outward("RockStrata", (x_back, y0i, z0i), (x_back, y1i, z1i), (x_back, y1o, z1o), (x_back, y0o, z0o), (x_back - 50, (y0o + y1o) * 0.5, (z0o + z1o) * 0.5))
        mb.add_quad_outward("RockStrata", (x_front, y0o, z0o), (x_back, y0o, z0o), (x_back, y1o, z1o), (x_front, y1o, z1o), (0, 0, cz))
        # Walkable tunnel inner barrel using RockCarved (mapped to M_DH_CarvedSpiralGroove!)
        mb.add_quad_outward("RockCarved", (x_front, y0i, z0i), (x_front, y1i, z1i), (x_back, y1i, z1i), (x_back, y0i, z0i), (0, y0i * 2.0, z0i + (z0i - cz)))
    out = os.path.join(OUT_DIR, "SM_Carve_AugerTunnel.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


def build_floor_fault_slam():
    """Panel 4: Pile-Bunker Ground Slam — jagged upturned geometric fault slabs bursting from the floor!"""
    mb = base.MeshBuilder(ALL_MATS)
    # Dark impact epicenter crack plate
    mb.add_cylinder("CrackInk", 92, 86, 6, sides=10, pos=(0, 0, 0))
    # 7 tilted angular rock fault wedges radiating outward
    for i in range(7):
        ang = 2.0 * math.pi * i / 7.0
        deg = math.degrees(ang)
        r = 105.0 + (i % 2) * 18.0
        px = math.cos(ang) * r
        py = math.sin(ang) * r
        tilt = 26.0 + (i % 3) * 8.0
        mb.add_box("RockStrata", 92, 76, 32, pos=(px, py, 24), rot=(0, -tilt, deg), bevel=6.0)
        # Inner exposed fractured rock edge
        mb.add_box("RockCarved", 26, 62, 24, pos=(math.cos(ang) * 68, math.sin(ang) * 68, 18), rot=(0, -tilt, deg), bevel=3.0)
    out = os.path.join(OUT_DIR, "SM_Carve_FaultSlamFloor.glb")
    mb.export_glb(out)
    print(f"Exported {out}")


def build_debris_and_vfx_meshes():
    """Stylized grabbable chunks + 3D cel-shaded anime VFX props (Dust Puff, Spiral Vortex Cone, Impact Burst)."""
    # 1. Grabbable Stylized Boulder / Chunk (Z=0 ground)
    mb = base.MeshBuilder(ALL_MATS)
    mb.add_octa_sphere("RockStrata", 42, 38, 34, pos=(0, 0, 34))
    mb.add_box("RockCarved", 36, 32, 26, pos=(12, -10, 26), rot=(18, -22, 35), bevel=4.0)
    mb.export_glb(os.path.join(OUT_DIR, "SM_Debris_GrabBoulder.glb"))

    # 2. Cel-Shaded Billowing Anime Dust Cloud Cluster
    mb = base.MeshBuilder(ALL_MATS)
    puffs = [
        (0, 0, 36, 38), (34, 18, 28, 28), (-32, 22, 30, 30),
        (16, -32, 26, 26), (-22, -26, 44, 24), (20, 8, 56, 22),
    ]
    for px, py, pz, r in puffs:
        mb.add_octa_sphere("DustCream", r, r * 0.95, r * 0.88, pos=(px, py, pz))
    mb.export_glb(os.path.join(OUT_DIR, "SM_VFX_DustCloudPuff.glb"))

    # 3. Glowing Spiral Drill Wind Vortex Rings (around +X drill axis)
    mb = base.MeshBuilder(ALL_MATS)
    for idx, (xoff, rad, thick) in enumerate([(0, 128, 10), (55, 102, 9), (110, 74, 8), (160, 44, 7)]):
        segs = 14
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            y = math.cos(a) * rad
            z = math.sin(a) * rad
            mb.add_box("SpiralVortex", thick * 1.4, (2 * math.pi * rad / segs) * 1.05, thick, pos=(xoff + math.sin(a) * 12, y, z), rot=(math.degrees(a) + 90, 12, 0))
    mb.export_glb(os.path.join(OUT_DIR, "SM_VFX_SpiralVortexCone.glb"))

    # 4. Graphic Anime Impact Starburst Spikes
    mb = base.MeshBuilder(ALL_MATS)
    for i in range(10):
        ang = 2.0 * math.pi * i / 10.0
        length = 68.0 if i % 2 == 0 else 44.0
        mb.add_cylinder("ImpactFlash", 9, 1, length, sides=4, pos=(0, 0, 0), rot=(math.degrees(ang), 90, 0))
    mb.add_octa_sphere("ImpactFlash", 20, 20, 20, pos=(0, 0, 0))
    mb.export_glb(os.path.join(OUT_DIR, "SM_VFX_ImpactBurst.glb"))
    print("Exported all Phase B carving, debris, and anime VFX meshes!")


if __name__ == "__main__":
    build_rock_bay_borehole()
    build_rock_bay_hammer_crater()
    build_rock_bay_auger_tunnel()
    build_floor_fault_slam()
    build_debris_and_vfx_meshes()
