"""
DRILLHAVEN — Stylized Pilot Rig, Pilot Equipment & World Loot Pickup Generator
Exports Lookbook-matched, flat-faceted glTF 2.0 (.glb) meshes using the verified
UE 5.9 Interchange axis mapping: ue(x, y, z) -> gltf(x*0.01, z*0.01, y*0.01).

Outputs to C:\Dev\DrillHaven\Art\Pilot\Exports\:
  Pilot Articulated Rig (170 cm tall, capsule half-height 88 cm):
    - SM_Pilot_TorsoPoncho.glb
    - SM_Pilot_Head.glb
    - SM_Pilot_Arm_L.glb
    - SM_Pilot_Arm_R.glb
    - SM_Pilot_Leg_L.glb
    - SM_Pilot_Leg_R.glb
  Equippable Pilot Gear:
    - SM_Gear_Goggles_Scout.glb
    - SM_Gear_Backpack_Field.glb
    - SM_Gear_Wrench_Scrap.glb
    - SM_Gear_HandDrill.glb
  World Loot Pickups:
    - SM_Loot_ScrapAlloy.glb
    - SM_Loot_SpiralCrystal.glb
    - SM_Loot_BulkheadPlating.glb
    - SM_Loot_AncientCore.glb
"""

import json
import math
import os
import struct

OUT_DIR = r"C:\Dev\DrillHaven\Art\Pilot\Exports"
os.makedirs(OUT_DIR, exist_ok=True)


def ue_to_gltf(x, y, z):
    return (x * 0.01, z * 0.01, y * 0.01)


MAT_PALETTE = {
    "Terracotta":    ([0.78, 0.34, 0.16, 1.0], 0.05, 0.78, [0.0, 0.0, 0.0]),
    "RustRed":       ([0.68, 0.18, 0.12, 1.0], 0.15, 0.62, [0.0, 0.0, 0.0]),
    "CanvasCream":   ([0.89, 0.82, 0.68, 1.0], 0.00, 0.88, [0.0, 0.0, 0.0]),
    "SkinWarm":      ([0.88, 0.67, 0.52, 1.0], 0.00, 0.76, [0.0, 0.0, 0.0]),
    "Timber":        ([0.28, 0.17, 0.11, 1.0], 0.05, 0.80, [0.0, 0.0, 0.0]),
    "Gunmetal":      ([0.20, 0.23, 0.27, 1.0], 0.75, 0.42, [0.0, 0.0, 0.0]),
    "Bronze":        ([0.72, 0.50, 0.22, 1.0], 0.82, 0.34, [0.0, 0.0, 0.0]),
    "Ochre":         ([0.92, 0.68, 0.20, 1.0], 0.20, 0.55, [0.0, 0.0, 0.0]),
    "InkFillBlack":  ([0.02, 0.02, 0.03, 1.0], 0.00, 0.95, [0.0, 0.0, 0.0]),
    "SpiralCrystal": ([0.20, 0.92, 0.86, 1.0], 0.10, 0.18, [0.16, 0.85, 0.78]),
}


class MeshBuilder:
    def __init__(self, material_names):
        self.material_names = list(material_names)
        self.tris = {m: [] for m in self.material_names}

    def _xform(self, pt, pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        x, y, z = pt[0] * scale[0], pt[1] * scale[1], pt[2] * scale[2]
        rx, ry, rz = [math.radians(a) for a in rot]
        cr, sr = math.cos(rx), math.sin(rx)
        y, z = y * cr - z * sr, y * sr + z * cr
        cp, sp = math.cos(ry), math.sin(ry)
        x, z = x * cp + z * sp, -x * sp + z * cp
        cy, sy = math.cos(rz), math.sin(rz)
        x, y = x * cy - y * sy, x * sy + y * cy
        return (x + pos[0], y + pos[1], z + pos[2])

    def add_tri_outward(self, mat, p0, p1, p2, ref_center):
        g0, g1, g2 = ue_to_gltf(*p0), ue_to_gltf(*p1), ue_to_gltf(*p2)
        gc = ue_to_gltf(*ref_center)
        ux, uy, uz = g1[0] - g0[0], g1[1] - g0[1], g1[2] - g0[2]
        vx, vy, vz = g2[0] - g0[0], g2[1] - g0[1], g2[2] - g0[2]
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        mx = (g0[0] + g1[0] + g2[0]) / 3.0 - gc[0]
        my = (g0[1] + g1[1] + g2[1]) / 3.0 - gc[1]
        mz = (g0[2] + g1[2] + g2[2]) / 3.0 - gc[2]
        if nx * mx + ny * my + nz * mz < 0.0:
            self.tris[mat].append((p0, p2, p1))
        else:
            self.tris[mat].append((p0, p1, p2))

    def add_quad_outward(self, mat, p0, p1, p2, p3, ref_center):
        self.add_tri_outward(mat, p0, p1, p2, ref_center)
        self.add_tri_outward(mat, p0, p2, p3, ref_center)

    def add_box(self, mat, sx, sy, sz, pos=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        center = self._xform((0, 0, 0), pos, rot)
        if bevel <= 0.0:
            v = [
                (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
            ]
            v = [self._xform(p, pos, rot) for p in v]
            faces = [
                (0, 1, 2, 3), (4, 7, 6, 5),
                (0, 4, 5, 1), (2, 6, 7, 3),
                (1, 5, 6, 2), (3, 7, 4, 0),
            ]
            for a, b, c, d in faces:
                self.add_quad_outward(mat, v[a], v[b], v[c], v[d], center)
        else:
            b = min(bevel, hx * 0.35, hy * 0.35, hz * 0.35)
            rings = [
                (-hz, hx - b, hy - b),
                (-hz + b, hx, hy),
                (hz - b, hx, hy),
                (hz, hx - b, hy - b),
            ]
            pts = []
            for z, rx, ry in rings:
                pts.append([
                    self._xform((-rx, -ry, z), pos, rot),
                    self._xform((rx, -ry, z), pos, rot),
                    self._xform((rx, ry, z), pos, rot),
                    self._xform((-rx, ry, z), pos, rot),
                ])
            for r in range(len(rings) - 1):
                for i in range(4):
                    j = (i + 1) % 4
                    self.add_quad_outward(mat, pts[r][i], pts[r][j], pts[r + 1][j], pts[r + 1][i], center)
            self.add_quad_outward(mat, pts[0][0], pts[0][3], pts[0][2], pts[0][1], center)
            self.add_quad_outward(mat, pts[-1][0], pts[-1][1], pts[-1][2], pts[-1][3], center)

    def add_cylinder(self, mat, r_bot, r_top, height, sides=10, pos=(0, 0, 0), rot=(0, 0, 0), ellip_y=1.0):
        bot_r, top_r = [], []
        for i in range(sides):
            ang = 2.0 * math.pi * i / sides
            c, s = math.cos(ang), math.sin(ang)
            bot_r.append(self._xform((c * r_bot, s * r_bot * ellip_y, 0.0), pos, rot))
            top_r.append(self._xform((c * r_top, s * r_top * ellip_y, height), pos, rot))
        bot_c = self._xform((0, 0, 0), pos, rot)
        top_c = self._xform((0, 0, height), pos, rot)
        mid_c = self._xform((0, 0, height * 0.5), pos, rot)
        for i in range(sides):
            j = (i + 1) % sides
            self.add_quad_outward(mat, bot_r[i], bot_r[j], top_r[j], top_r[i], mid_c)
            if r_bot > 0.01:
                self.add_tri_outward(mat, bot_c, bot_r[j], bot_r[i], mid_c)
            if r_top > 0.01:
                self.add_tri_outward(mat, top_c, top_r[i], top_r[j], mid_c)

    def add_octa_sphere(self, mat, rx, ry, rz, pos=(0, 0, 0), rot=(0, 0, 0)):
        """Clean low-poly 20-face faceted sphere (icosahedron)."""
        phi = (1.0 + math.sqrt(5.0)) / 2.0
        raw = [
            (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
            (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
            (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
        ]
        faces = [
            (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
            (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
            (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
            (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
        ]
        verts = []
        for vx, vy, vz in raw:
            ln = math.sqrt(vx * vx + vy * vy + vz * vz)
            verts.append(self._xform((vx / ln * rx, vy / ln * ry, vz / ln * rz), pos, rot))
        center = self._xform((0, 0, 0), pos, rot)
        for a, b, c in faces:
            self.add_tri_outward(mat, verts[a], verts[b], verts[c], center)

    def export_glb(self, filepath):
        bin_chunks = bytearray()
        buffer_views = []
        accessors = []
        primitives = []
        used_mats = []

        def align4():
            while len(bin_chunks) % 4 != 0:
                bin_chunks.append(0)

        for mat_name in self.material_names:
            tri_list = self.tris[mat_name]
            if not tri_list:
                continue
            mat_idx = len(used_mats)
            used_mats.append(mat_name)
            pos_data = bytearray()
            norm_data = bytearray()
            min_p = [1e9, 1e9, 1e9]
            max_p = [-1e9, -1e9, -1e9]
            vert_count = 0

            for p0, p1, p2 in tri_list:
                g0, g1, g2 = ue_to_gltf(*p0), ue_to_gltf(*p1), ue_to_gltf(*p2)
                ux, uy, uz = g1[0] - g0[0], g1[1] - g0[1], g1[2] - g0[2]
                vx, vy, vz = g2[0] - g0[0], g2[1] - g0[1], g2[2] - g0[2]
                nx = uy * vz - uz * vy
                ny = uz * vx - ux * vz
                nz = ux * vy - uy * vx
                ln = math.sqrt(nx * nx + ny * ny + nz * nz)
                if ln < 1e-9:
                    continue
                nx, ny, nz = nx / ln, ny / ln, nz / ln
                for gp in (g0, g1, g2):
                    pos_data += struct.pack("<3f", *gp)
                    norm_data += struct.pack("<3f", nx, ny, nz)
                    for k in range(3):
                        if gp[k] < min_p[k]:
                            min_p[k] = gp[k]
                        if gp[k] > max_p[k]:
                            max_p[k] = gp[k]
                    vert_count += 1

            align4()
            pos_off = len(bin_chunks)
            bin_chunks += pos_data
            pos_bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": pos_off, "byteLength": len(pos_data), "target": 34962})
            pos_acc = len(accessors)
            accessors.append({
                "bufferView": pos_bv, "componentType": 5126, "count": vert_count,
                "type": "VEC3", "min": min_p, "max": max_p,
            })

            align4()
            norm_off = len(bin_chunks)
            bin_chunks += norm_data
            norm_bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": norm_off, "byteLength": len(norm_data), "target": 34962})
            norm_acc = len(accessors)
            accessors.append({
                "bufferView": norm_bv, "componentType": 5126, "count": vert_count,
                "type": "VEC3",
            })

            primitives.append({
                "attributes": {"POSITION": pos_acc, "NORMAL": norm_acc},
                "material": mat_idx,
                "mode": 4,
            })

        materials = []
        for m in used_mats:
            base, met, rough, em = MAT_PALETTE[m]
            entry = {
                "name": m,
                "pbrMetallicRoughness": {
                    "baseColorFactor": base,
                    "metallicFactor": met,
                    "roughnessFactor": rough,
                },
            }
            if any(e > 0.0 for e in em):
                entry["emissiveFactor"] = em
            materials.append(entry)

        align4()
        gltf = {
            "asset": {"version": "2.0", "generator": "DrillHaven Pilot & Loot Kit"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": os.path.splitext(os.path.basename(filepath))[0]}],
            "meshes": [{"name": os.path.splitext(os.path.basename(filepath))[0], "primitives": primitives}],
            "materials": materials,
            "buffers": [{"byteLength": len(bin_chunks)}],
            "bufferViews": buffer_views,
            "accessors": accessors,
        }
        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        while len(json_bytes) % 4 != 0:
            json_bytes += b" "

        total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunks)
        with open(filepath, "wb") as f:
            f.write(struct.pack("<3I", 0x46546C67, 2, total_len))
            f.write(struct.pack("<2I", len(json_bytes), 0x4E4F534A))
            f.write(json_bytes)
            f.write(struct.pack("<2I", len(bin_chunks), 0x004E4942))
            f.write(bin_chunks)
        print(f"Exported {os.path.basename(filepath)} ({total_len} bytes, mats={used_mats})")


# ---------------------------------------------------------------------------
# 1. PILOT RIG PARTS (170 cm total height, capsule half-height = 88 cm)
# ---------------------------------------------------------------------------

def build_pilot_torso():
    mb = MeshBuilder(["Terracotta", "CanvasCream", "RustRed", "Timber", "Gunmetal", "Bronze", "Ochre"])
    # Pelvis / waist block under poncho
    mb.add_box("Gunmetal", 22, 30, 14, pos=(0, 0, -4), bevel=3.0)
    # Utility belt + side pouches + bronze buckle
    mb.add_box("Timber", 25, 33, 6, pos=(0, 0, 2), bevel=1.5)
    mb.add_box("Bronze", 4, 8, 7, pos=(13, 0, 2), bevel=1.0)
    mb.add_box("Timber", 9, 7, 10, pos=(2, 18, 0), bevel=1.5)
    mb.add_box("Timber", 9, 7, 10, pos=(2, -18, 0), bevel=1.5)
    # Cozy flared desert Poncho (wide triangular cape silhouette!)
    mb.add_cylinder("Terracotta", r_bot=24, r_top=17, height=34, sides=10, pos=(0, 0, 6), ellip_y=1.22)
    # Woven cream lower trim band on poncho
    mb.add_cylinder("CanvasCream", r_bot=25.5, r_top=23.5, height=7, sides=10, pos=(0, 0, 1), ellip_y=1.22)
    # Ochre decorative diamond stripe accent on front/back of poncho
    mb.add_box("Ochre", 3, 12, 12, pos=(20.5, 0, 21), rot=(45, 0, 0), bevel=0.5)
    mb.add_box("Ochre", 3, 12, 12, pos=(-20.5, 0, 21), rot=(45, 0, 0), bevel=0.5)
    # Chunky rolled Rust-Red neck scarf + trailing scarf tail behind shoulder!
    mb.add_cylinder("RustRed", r_bot=16, r_top=14, height=9, sides=10, pos=(0, 0, 38), ellip_y=1.10)
    mb.add_box("RustRed", 10, 9, 26, pos=(-18, -8, 28), rot=(0, 22, -10), bevel=2.0)
    # Leather cross-body chest strap
    mb.add_box("Timber", 23, 5, 34, pos=(2, 0, 22), rot=(28, 0, 0), bevel=1.0)
    mb.export_glb(os.path.join(OUT_DIR, "SM_Pilot_TorsoPoncho.glb"))


def build_pilot_head():
    mb = MeshBuilder(["SkinWarm", "Timber", "InkFillBlack", "CanvasCream"])
    # Neck cylinder
    mb.add_cylinder("SkinWarm", r_bot=6.5, r_top=6.0, height=8, sides=8, pos=(0, 0, 0))
    # Stylized faceted head
    mb.add_octa_sphere("SkinWarm", 12.5, 11.5, 13.5, pos=(1, 0, 18))
    # Nose bridge accent
    mb.add_box("SkinWarm", 4, 3, 4.5, pos=(13, 0, 17), bevel=1.0)
    # Expressive dark stylized eyes / brow line
    mb.add_box("InkFillBlack", 2.5, 3.8, 3.0, pos=(11.8, 4.5, 19.5), bevel=0.4)
    mb.add_box("InkFillBlack", 2.5, 3.8, 3.0, pos=(11.8, -4.5, 19.5), bevel=0.4)
    # Spiky Gurren-inspired scavenger hair crown + bangs + back tufts
    mb.add_octa_sphere("Timber", 14.2, 13.2, 11.0, pos=(-1.5, 0, 24.5))
    # Dynamic hair spikes
    spikes = [
        ((8, 0, 32), (0, 38, 0), (5, 6, 12)),
        ((4, 8, 31), (18, 26, 15), (4.5, 5, 11)),
        ((4, -8, 31), (-18, 26, -15), (4.5, 5, 11)),
        ((-10, 0, 28), (0, -45, 0), (5, 7, 13)),
        ((-9, 7, 24), (25, -38, 12), (4.5, 5, 11)),
        ((-9, -7, 24), (-25, -38, -12), (4.5, 5, 11)),
        ((10, 6, 23), (12, 55, 18), (3.5, 3.5, 8)),
        ((10, -6, 23), (-12, 55, -18), (3.5, 3.5, 8)),
    ]
    for pos, rot, sz in spikes:
        mb.add_cylinder("Timber", r_bot=sz[0], r_top=0.8, height=sz[2], sides=5, pos=pos, rot=rot)
    mb.export_glb(os.path.join(OUT_DIR, "SM_Pilot_Head.glb"))


def build_pilot_arm(side_name, sign_y):
    mb = MeshBuilder(["Terracotta", "CanvasCream", "Timber", "Gunmetal", "Ochre"])
    # Poncho shoulder cap
    mb.add_octa_sphere("Terracotta", 8.0, 7.5, 8.0, pos=(0, 0, -2))
    # Upper sleeve
    mb.add_cylinder("Terracotta", r_bot=5.5, r_top=6.8, height=18, sides=8, pos=(0, 0, -19))
    # Rolled cream cuff
    mb.add_cylinder("CanvasCream", r_bot=6.2, r_top=6.2, height=4.5, sides=8, pos=(0, 0, -22))
    # Forearm bracer
    mb.add_cylinder("Timber", r_bot=4.4, r_top=5.2, height=15, sides=8, pos=(0, 0, -36))
    # Gloved chunky hand (pivoted at z=-41)
    mb.add_box("Gunmetal", 8.5, 6.5, 9.5, pos=(1.0, 0, -41.0), bevel=2.0)
    mb.add_box("Ochre", 3.0, 5.5, 4.5, pos=(4.2, sign_y * 0.5, -40.5), bevel=0.8)
    mb.export_glb(os.path.join(OUT_DIR, f"SM_Pilot_Arm_{side_name}.glb"))


def build_pilot_leg(side_name):
    mb = MeshBuilder(["Gunmetal", "CanvasCream", "Timber", "RustRed", "Bronze"])
    # Baggy shorts thigh
    mb.add_cylinder("Gunmetal", r_bot=7.5, r_top=9.2, height=28, sides=8, pos=(0, 0, -28))
    # Knee wrap
    mb.add_cylinder("CanvasCream", r_bot=6.4, r_top=6.8, height=10, sides=8, pos=(0, 0, -37))
    # Shin / tall boot shaft
    mb.add_cylinder("Timber", r_bot=7.2, r_top=7.6, height=29, sides=8, pos=(0, 0, -65))
    # Boot cuff & brass buckle
    mb.add_cylinder("Bronze", r_bot=7.8, r_top=7.8, height=3.5, sides=8, pos=(0, 0, -42))
    # Chunky grounded desert boot sole (bottom at Z = -78)
    mb.add_box("Timber", 22.0, 12.5, 13.0, pos=(4.5, 0, -71.5), bevel=2.2)
    mb.add_box("RustRed", 9.0, 11.5, 9.0, pos=(12.0, 0, -71.5), bevel=2.0)
    mb.add_box("Gunmetal", 23.0, 13.2, 4.0, pos=(4.5, 0, -76.0), bevel=0.8)
    mb.export_glb(os.path.join(OUT_DIR, f"SM_Pilot_Leg_{side_name}.glb"))


# ---------------------------------------------------------------------------
# 2. EQUIPPABLE PILOT GEAR
# ---------------------------------------------------------------------------

def build_gear_goggles():
    mb = MeshBuilder(["Bronze", "Timber", "Gunmetal", "SpiralCrystal"])
    # Strap wrapping around head
    mb.add_cylinder("Timber", r_bot=13.4, r_top=13.4, height=4.2, sides=14, pos=(-13.0, 0, -2.1), ellip_y=0.95)
    # Bridge between lenses
    mb.add_box("Bronze", 3.5, 6.0, 3.0, pos=(1.0, 0, 0), bevel=0.6)
    # Twin binocular lens housings (+X forward)
    for sy in (-5.6, 5.6):
        mb.add_cylinder("Bronze", r_bot=4.4, r_top=4.8, height=6.5, sides=10, pos=(-1.0, sy, 0), rot=(0, 90, 0))
        mb.add_cylinder("Gunmetal", r_bot=3.6, r_top=3.8, height=7.2, sides=10, pos=(-0.6, sy, 0), rot=(0, 90, 0))
        mb.add_cylinder("SpiralCrystal", r_bot=3.1, r_top=3.1, height=1.8, sides=10, pos=(5.3, sy, 0), rot=(0, 90, 0))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Gear_Goggles_Scout.glb"))


def build_gear_backpack():
    mb = MeshBuilder(["CanvasCream", "Timber", "RustRed", "Bronze", "SpiralCrystal"])
    # Main canvas pack body (behind back, -X)
    mb.add_box("CanvasCream", 16, 26, 30, pos=(-8, 0, 0), bevel=3.0)
    # Top flap & leather straps
    mb.add_box("Timber", 17.5, 27, 8, pos=(-8, 0, 12), bevel=2.0)
    mb.add_box("Timber", 18, 4, 28, pos=(-8, 8, 0), bevel=0.8)
    mb.add_box("Timber", 18, 4, 28, pos=(-8, -8, 0), bevel=0.8)
    mb.add_box("Bronze", 2.5, 4.5, 4.5, pos=(-17, 8, 2), bevel=0.5)
    mb.add_box("Bronze", 2.5, 4.5, 4.5, pos=(-17, -8, 2), bevel=0.5)
    # Rolled cozy Rust-Red bedroll strapped on top!
    mb.add_cylinder("RustRed", r_bot=5.5, r_top=5.5, height=30, sides=10, pos=(-8, -15, 19), rot=(-90, 0, 0))
    # Brass canteen on left side & mini Spiral Crystal charm on right side
    mb.add_cylinder("Bronze", r_bot=4.2, r_top=4.2, height=10, sides=8, pos=(-8, -15.5, -5))
    mb.add_cylinder("SpiralCrystal", r_bot=2.8, r_top=0.4, height=9, sides=6, pos=(-10, 15.0, -8))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Gear_Backpack_Field.glb"))


def build_gear_wrench():
    mb = MeshBuilder(["Gunmetal", "RustRed", "Bronze", "Ochre"])
    # Origin at hand grip, extending forward (+X) and slightly up (+Z)
    # Taped rust-red grip handle
    mb.add_cylinder("RustRed", r_bot=2.4, r_top=2.4, height=18, sides=8, pos=(-6, 0, 0), rot=(0, 90, 0))
    # Heavy steel wrench shaft
    mb.add_box("Gunmetal", 40, 4.2, 6.2, pos=(26, 0, 0), bevel=1.0)
    # Massive industrial wrench head & open C-jaw
    mb.add_box("Bronze", 14, 7.5, 18.0, pos=(50, 0, 2), bevel=1.8)
    mb.add_box("Gunmetal", 14, 6.8, 5.0, pos=(60, 0, 9.0), bevel=1.0)
    mb.add_box("Gunmetal", 13, 6.8, 5.0, pos=(59, 0, -5.0), bevel=1.0)
    mb.add_box("Ochre", 6, 8.2, 5.0, pos=(48, 0, -9.5), bevel=1.0)
    mb.export_glb(os.path.join(OUT_DIR, "SM_Gear_Wrench_Scrap.glb"))


def build_gear_handdrill():
    mb = MeshBuilder(["RustRed", "Gunmetal", "Bronze", "Ochre", "SpiralCrystal"])
    # Pistol/drill grip at origin
    mb.add_box("Gunmetal", 7, 5, 14, pos=(0, 0, -5), rot=(0, 15, 0), bevel=1.2)
    # Compact motor housing
    mb.add_cylinder("RustRed", r_bot=7.2, r_top=6.5, height=22, sides=10, pos=(-4, 0, 5), rot=(0, 90, 0))
    mb.add_cylinder("Bronze", r_bot=7.6, r_top=7.6, height=4, sides=10, pos=(14, 0, 5), rot=(0, 90, 0))
    # Glowing cyan Spiral energy battery pack on top
    mb.add_box("SpiralCrystal", 11, 5.5, 5.0, pos=(4, 0, 13.5), bevel=1.0)
    # Chunky spiraling auger cone
    mb.add_cylinder("Ochre", r_bot=6.2, r_top=0.8, height=28, sides=8, pos=(18, 0, 5), rot=(0, 90, 0))
    for k in range(3):
        x0 = 21 + k * 7.5
        r0 = 6.5 - k * 1.5
        mb.add_cylinder("Gunmetal", r_bot=r0, r_top=r0 - 0.8, height=2.2, sides=8, pos=(x0, 0, 5), rot=(0, 90, 0))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Gear_HandDrill.glb"))


def build_gear_coil_hammer():
    mb = MeshBuilder(["Gunmetal", "RustRed", "Bronze", "Ochre", "SpiralCrystal"])
    # Heavy industrial two-tone handle extending forward (+X) from hand grip
    mb.add_cylinder("Timber" if False else "RustRed", r_bot=2.5, r_top=2.5, height=20, sides=8, pos=(-8, 0, 0), rot=(0, 90, 0))
    mb.add_cylinder("Gunmetal", r_bot=2.2, r_top=2.4, height=42, sides=8, pos=(12, 0, 0), rot=(0, 90, 0))
    # Brass shock-coil collar
    mb.add_cylinder("Bronze", r_bot=4.4, r_top=4.4, height=6, sides=8, pos=(44, 0, 0), rot=(0, 90, 0))
    # Massive kinetic hammer head (vertical Z block + front/back strike faces)
    mb.add_box("Gunmetal", 16, 14, 30, pos=(54, 0, 0), bevel=2.2)
    mb.add_box("Ochre", 17.5, 11, 8, pos=(54, 0, 12), bevel=1.5)
    mb.add_box("Ochre", 17.5, 11, 8, pos=(54, 0, -12), bevel=1.5)
    # Glowing Spiral impact core in center of hammer head
    mb.add_cylinder("SpiralCrystal", r_bot=4.5, r_top=4.5, height=16.5, sides=8, pos=(54, -8.25, 0), rot=(-90, 0, 0))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Gear_CoilHammer.glb"))


def build_gear_mining_helmet():
    mb = MeshBuilder(["Ochre", "RustRed", "Gunmetal", "Bronze", "SpiralCrystal"])
    # Origin matches Equip_GogglesMesh (13, 0, 24) on HeadPivot -> helmet sits centered over head (-13, 0, 3)
    # Dome shell
    mb.add_octa_sphere("Ochre", 15.8, 15.0, 12.0, pos=(-13.5, 0, 4.0))
    # Brim & reinforcing crown ridge
    mb.add_cylinder("RustRed", r_bot=16.8, r_top=16.2, height=3.2, sides=12, pos=(-13.0, 0, -1.5), ellip_y=0.96)
    mb.add_box("RustRed", 26, 4.5, 6.0, pos=(-13.5, 0, 13.5), bevel=1.2)
    # Front visor lip (+X)
    mb.add_box("Gunmetal", 8.0, 16.0, 2.4, pos=(2.0, 0, -0.5), rot=(0, 12, 0), bevel=0.8)
    # Brass headlamp barrel & glowing cyan-warm lens on front forehead!
    mb.add_cylinder("Bronze", r_bot=4.6, r_top=5.2, height=7.0, sides=10, pos=(-1.5, 0, 5.5), rot=(0, 90, 0))
    mb.add_cylinder("SpiralCrystal", r_bot=3.9, r_top=3.9, height=2.0, sides=10, pos=(4.8, 0, 5.5), rot=(0, 90, 0))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Gear_MiningHelmet.glb"))


def build_gear_hauler_rig():
    mb = MeshBuilder(["Gunmetal", "Ochre", "RustRed", "Bronze", "SpiralCrystal"])
    # Heavy exo-frame steel cargo rack behind Pilot back (-X)
    mb.add_box("Gunmetal", 18, 32, 34, pos=(-10, 0, 2), bevel=2.5)
    # Twin vertical yellow/ochre side cargo canisters
    for sy in (-14.0, 14.0):
        mb.add_cylinder("Ochre", r_bot=6.2, r_top=6.2, height=32, sides=10, pos=(-11, sy, -14))
        mb.add_cylinder("RustRed", r_bot=6.6, r_top=6.6, height=4.5, sides=10, pos=(-11, sy, 12))
        mb.add_cylinder("Gunmetal", r_bot=6.5, r_top=6.5, height=4.5, sides=10, pos=(-11, sy, -12))
    # Top roll-bar + antenna
    mb.add_box("Bronze", 12, 34, 4.5, pos=(-10, 0, 21), bevel=1.0)
    mb.add_cylinder("Gunmetal", r_bot=1.2, r_top=0.8, height=22, sides=6, pos=(-14, 13, 21))
    mb.add_octa_sphere("SpiralCrystal", 2.4, 2.4, 2.4, pos=(-14, 13, 44))
    # Glowing cyan central power stabilizer core
    mb.add_box("SpiralCrystal", 5, 10, 14, pos=(-19.5, 0, 3), bevel=1.0)
    mb.export_glb(os.path.join(OUT_DIR, "SM_Gear_HaulerRig.glb"))


# ---------------------------------------------------------------------------
# 3. WORLD LOOT PICKUP MESHES (~30 cm wide, unmistakable silhouettes)
# ---------------------------------------------------------------------------

def build_loot_scrap_alloy():
    mb = MeshBuilder(["Gunmetal", "RustRed", "Ochre", "Bronze"])
    mb.add_box("Gunmetal", 28, 22, 7, pos=(0, 0, 4), bevel=1.5)
    mb.add_box("RustRed", 24, 19, 6, pos=(1, -1, 10), rot=(0, 0, 14), bevel=1.4)
    mb.add_box("Ochre", 29, 5, 15, pos=(0, 0, 7.5), bevel=0.8)
    for sx in (-9, 9):
        mb.add_cylinder("Bronze", 2.0, 2.0, 3.0, sides=6, pos=(sx, 7, 12.5))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Loot_ScrapAlloy.glb"))


def build_loot_spiral_crystal():
    mb = MeshBuilder(["Gunmetal", "SpiralCrystal", "Bronze"])
    mb.add_cylinder("Gunmetal", r_bot=12, r_top=9, height=6, sides=7, pos=(0, 0, 0))
    mb.add_cylinder("SpiralCrystal", r_bot=6.5, r_top=0.8, height=28, sides=6, pos=(0, 0, 4))
    mb.add_cylinder("SpiralCrystal", r_bot=4.5, r_top=0.6, height=20, sides=6, pos=(7, 5, 3), rot=(18, 20, 0))
    mb.add_cylinder("SpiralCrystal", r_bot=4.2, r_top=0.6, height=18, sides=6, pos=(-6, -5, 3), rot=(-22, -16, 0))
    mb.add_cylinder("Bronze", r_bot=8.0, r_top=8.0, height=2.5, sides=6, pos=(0, 0, 5))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Loot_SpiralCrystal.glb"))


def build_loot_bulkhead_plating():
    mb = MeshBuilder(["Gunmetal", "RustRed", "Ochre"])
    mb.add_box("Gunmetal", 32, 26, 9, pos=(0, 0, 5), bevel=2.0)
    mb.add_box("RustRed", 26, 20, 4, pos=(0, 0, 10), bevel=1.0)
    mb.add_box("Ochre", 30, 5.5, 4.5, pos=(0, 0, 11.2), rot=(0, 0, 32), bevel=0.8)
    mb.export_glb(os.path.join(OUT_DIR, "SM_Loot_BulkheadPlating.glb"))


def build_loot_ancient_core():
    mb = MeshBuilder(["Bronze", "Gunmetal", "SpiralCrystal", "Ochre"])
    mb.add_octa_sphere("SpiralCrystal", 11.5, 11.5, 11.5, pos=(0, 0, 14))
    mb.add_cylinder("Bronze", r_bot=15.0, r_top=15.0, height=4.0, sides=10, pos=(0, 0, 12))
    mb.add_cylinder("Gunmetal", r_bot=15.4, r_top=15.4, height=3.4, sides=10, pos=(0, 0, 14), rot=(90, 0, 0))
    mb.add_cylinder("Ochre", r_bot=5.0, r_top=1.0, height=8.0, sides=6, pos=(0, 0, 24))
    mb.add_cylinder("Ochre", r_bot=5.0, r_top=1.0, height=8.0, sides=6, pos=(0, 0, 4), rot=(180, 0, 0))
    mb.export_glb(os.path.join(OUT_DIR, "SM_Loot_AncientCore.glb"))


if __name__ == "__main__":
    build_pilot_torso()
    build_pilot_head()
    build_pilot_arm("L", -1.0)
    build_pilot_arm("R", 1.0)
    build_pilot_leg("L")
    build_pilot_leg("R")
    build_gear_goggles()
    build_gear_backpack()
    build_gear_wrench()
    build_gear_handdrill()
    build_gear_coil_hammer()
    build_gear_mining_helmet()
    build_gear_hauler_rig()
    build_loot_scrap_alloy()
    build_loot_spiral_crystal()
    build_loot_bulkhead_plating()
    build_loot_ancient_core()
    print("All 17 Pilot, Gear & Loot meshes exported cleanly.")
