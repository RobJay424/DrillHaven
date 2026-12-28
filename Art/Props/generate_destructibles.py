"""
DRILLHAVEN — Stylized Hard-Surface Destructible Props & Shatter Chunks Generator
Generates Lookbook-matched glTF 2.0 (.glb) StaticMeshes using the verified UE5.9
Interchange axis mapping (AXIS_MODE = X_FWD_Z_RIGHT: ue(x,y,z) -> gltf(x,z,y)*0.01).

Outputs to C:\Dev\DrillHaven\Art\Props\Exports\:
  - SM_Ore_Cluster_Intact.glb      (Basalt mound + glowing hexagonal Spiral crystals)
  - SM_Ore_Shard_0.glb .. 2.glb    (Rock & glowing crystal shatter chunks)
  - SM_Bulkhead_Wall_Intact.glb    (Armored cracked steel-framed rubble bulkhead)
  - SM_Bulkhead_Chunk_0.glb .. 2.glb (Masonry & steel beam shatter chunks)
  - SM_Scrap_Crate_Intact.glb      (Banded ochre/gunmetal riveted scrap crate)
  - SM_Crate_Chunk_0.glb .. 1.glb  (Splintered crate panel/frame chunks)
"""

import json
import math
import os
import random
import struct

OUT_DIR = r"C:\Dev\DrillHaven\Art\Props\Exports"
os.makedirs(OUT_DIR, exist_ok=True)


def ue_to_gltf(x, y, z):
    # Verified empirically with UE 5.9 glTF Interchange:
    # UE (X=Fwd, Y=Right, Z=Up) in cm -> glTF (gx=X*0.01, gy=Z*0.01, gz=Y*0.01) in m
    return (x * 0.01, z * 0.01, y * 0.01)


class MeshBuilder:
    def __init__(self, material_names):
        self.material_names = list(material_names)
        # Per-material list of flat-shaded triangles: [(p0, p1, p2), ...] in UE cm
        self.tris = {m: [] for m in self.material_names}

    def add_tri(self, mat, p0, p1, p2):
        self.tris[mat].append((p0, p1, p2))

    def add_quad(self, mat, p0, p1, p2, p3):
        self.add_tri(mat, p0, p1, p2)
        self.add_tri(mat, p0, p2, p3)

    def _xform(self, pt, pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        x, y, z = pt[0] * scale[0], pt[1] * scale[1], pt[2] * scale[2]
        rx, ry, rz = [math.radians(a) for a in rot]
        # Roll (X)
        cy, sy = math.cos(rx), math.sin(rx)
        y, z = y * cy - z * sy, y * sy + z * cy
        # Pitch (Y)
        cp, sp = math.cos(ry), math.sin(ry)
        x, z = x * cp + z * sp, -x * sp + z * cp
        # Yaw (Z)
        cz, sz = math.cos(rz), math.sin(rz)
        x, y = x * cz - y * sz, x * sz + y * cz
        return (x + pos[0], y + pos[1], z + pos[2])

    def add_box(self, mat, sx, sy, sz, pos=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        if bevel <= 0.0:
            v = [
                (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
            ]
            v = [self._xform(p, pos, rot) for p in v]
            # Outward CCW faces in UE (+X fwd, +Y right, +Z up)
            # Wait: check winding with ue_to_gltf(x,y,z)=(x,z,y) which swaps Y and Z (flips handedness!)
            # So in UE coords, CW becomes CCW in glTF! Let's verify using outward-normal check per triangle!
            faces = [
                (0, 1, 2, 3),  # -Z bottom
                (4, 7, 6, 5),  # +Z top
                (0, 4, 5, 1),  # -Y left
                (2, 6, 7, 3),  # +Y right
                (1, 5, 6, 2),  # +X front
                (3, 7, 4, 0),  # -X back
            ]
            center = self._xform((0, 0, 0), pos, rot)
            for a, b, c, d in faces:
                self.add_quad_outward(mat, v[a], v[b], v[c], v[d], center)
        else:
            # Chamfered box (beveled top & bottom cap)
            b = min(bevel, hx * 0.4, hy * 0.4, hz * 0.4)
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
            center = self._xform((0, 0, 0), pos, rot)
            for r in range(len(rings) - 1):
                for i in range(4):
                    j = (i + 1) % 4
                    self.add_quad_outward(mat, pts[r][i], pts[r][j], pts[r + 1][j], pts[r + 1][i], center)
            self.add_quad_outward(mat, pts[0][0], pts[0][3], pts[0][2], pts[0][1], center)
            self.add_quad_outward(mat, pts[-1][0], pts[-1][1], pts[-1][2], pts[-1][3], center)

    def add_tri_outward(self, mat, p0, p1, p2, ref_center):
        # Enforce outward normal in glTF coordinate space!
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
            self.add_tri(mat, p0, p2, p1)
        else:
            self.add_tri(mat, p0, p1, p2)

    def add_quad_outward(self, mat, p0, p1, p2, p3, ref_center):
        self.add_tri_outward(mat, p0, p1, p2, ref_center)
        self.add_tri_outward(mat, p0, p2, p3, ref_center)

    def add_crystal(self, mat, radius, height, sides=6, tip_height=24.0, pos=(0, 0, 0), rot=(0, 0, 0), taper=0.78):
        """Hexagonal faceted crystal spire with pointed pyramidal tip, base at local z=0."""
        base_ring = []
        top_ring = []
        for i in range(sides):
            ang = 2.0 * math.pi * i / sides
            c, s = math.cos(ang), math.sin(ang)
            base_ring.append(self._xform((c * radius, s * radius, 0.0), pos, rot))
            top_ring.append(self._xform((c * radius * taper, s * radius * taper, height), pos, rot))
        tip = self._xform((0.0, 0.0, height + tip_height), pos, rot)
        bot_c = self._xform((0.0, 0.0, 0.0), pos, rot)
        mid_c = self._xform((0.0, 0.0, height * 0.5), pos, rot)
        for i in range(sides):
            j = (i + 1) % sides
            self.add_quad_outward(mat, base_ring[i], base_ring[j], top_ring[j], top_ring[i], mid_c)
            self.add_tri_outward(mat, top_ring[i], top_ring[j], tip, mid_c)
            self.add_tri_outward(mat, bot_c, base_ring[j], base_ring[i], mid_c)

    def add_faceted_rock(self, mat, rx, ry, rz, pos=(0, 0, 0), rot=(0, 0, 0), seed=1, flat_bottom=False):
        """Low-poly stylized jagged rock boulder (octahedral-subdivided icosahedron)."""
        rng = random.Random(seed)
        phi = (1.0 + math.sqrt(5.0)) / 2.0
        raw_verts = [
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
        for vx, vy, vz in raw_verts:
            ln = math.sqrt(vx * vx + vy * vy + vz * vz)
            nx, ny, nz = vx / ln, vy / ln, vz / ln
            jitter = rng.uniform(0.80, 1.18)
            px, py, pz = nx * rx * jitter, ny * ry * jitter, nz * rz * jitter
            if flat_bottom and pz < -rz * 0.45:
                pz = -rz * 0.48
            verts.append(self._xform((px, py, pz), pos, rot))
        center = self._xform((0, 0, 0), pos, rot)
        for a, b, c in faces:
            self.add_tri_outward(mat, verts[a], verts[b], verts[c], center)

    def export_glb(self, filepath):
        bin_chunks = bytearray()
        buffer_views = []
        accessors = []
        primitives = []

        def align4():
            while len(bin_chunks) % 4 != 0:
                bin_chunks.append(0)

        for mat_idx, mat_name in enumerate(self.material_names):
            tri_list = self.tris[mat_name]
            if not tri_list:
                continue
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
                nl = math.sqrt(nx * nx + ny * ny + nz * nz)
                if nl < 1e-9:
                    continue
                nx, ny, nz = nx / nl, ny / nl, nz / nl
                for gp in (g0, g1, g2):
                    pos_data += struct.pack("<fff", gp[0], gp[1], gp[2])
                    norm_data += struct.pack("<fff", nx, ny, nz)
                    for k in range(3):
                        if gp[k] < min_p[k]:
                            min_p[k] = gp[k]
                        if gp[k] > max_p[k]:
                            max_p[k] = gp[k]
                    vert_count += 1

            align4()
            pos_off = len(bin_chunks)
            bin_chunks += pos_data
            bv_pos = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": pos_off, "byteLength": len(pos_data), "target": 34962})
            acc_pos = len(accessors)
            accessors.append({
                "bufferView": bv_pos,
                "componentType": 5126,
                "count": vert_count,
                "type": "VEC3",
                "min": min_p,
                "max": max_p,
            })

            align4()
            norm_off = len(bin_chunks)
            bin_chunks += norm_data
            bv_norm = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": norm_off, "byteLength": len(norm_data), "target": 34962})
            acc_norm = len(accessors)
            accessors.append({
                "bufferView": bv_norm,
                "componentType": 5126,
                "count": vert_count,
                "type": "VEC3",
            })

            primitives.append({
                "attributes": {"POSITION": acc_pos, "NORMAL": acc_norm},
                "material": mat_idx,
            })

        align4()
        gltf = {
            "asset": {"version": "2.0", "generator": "DrillHaven Destructibles Generator"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": os.path.splitext(os.path.basename(filepath))[0]}],
            "materials": [{"name": m} for m in self.material_names],
            "meshes": [{"name": os.path.splitext(os.path.basename(filepath))[0], "primitives": primitives}],
            "buffers": [{"byteLength": len(bin_chunks)}],
            "bufferViews": buffer_views,
            "accessors": accessors,
        }
        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        while len(json_bytes) % 4 != 0:
            json_bytes += b" "

        total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunks)
        with open(filepath, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total_len))
            f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
            f.write(json_bytes)
            f.write(struct.pack("<II", len(bin_chunks), 0x004E4942))
            f.write(bin_chunks)

        total_tris = sum(len(v) for v in self.tris.values())
        print(f"Exported {os.path.basename(filepath)} ({total_tris} tris, mats={self.material_names})")


def build_ore_cluster():
    # Base seated cleanly on Z = 0
    m = MeshBuilder(["RockSlate", "SpiralCrystal"])
    # Main basalt boulder cluster
    m.add_faceted_rock("RockSlate", 64, 58, 44, pos=(0, 0, 22), seed=101, flat_bottom=True)
    m.add_faceted_rock("RockSlate", 40, 36, 32, pos=(34, 26, 16), rot=(0, 12, 25), seed=102, flat_bottom=True)
    m.add_faceted_rock("RockSlate", 38, 42, 30, pos=(-32, -22, 15), rot=(8, -10, -30), seed=103, flat_bottom=True)
    m.add_faceted_rock("RockSlate", 30, 32, 26, pos=(28, -32, 13), rot=(-6, 14, 42), seed=104, flat_bottom=True)

    # Erupting glowing hexagonal Spiral crystal spires!
    m.add_crystal("SpiralCrystal", 16, 78, sides=6, tip_height=34, pos=(0, 0, 34), rot=(4, -6, 10))
    m.add_crystal("SpiralCrystal", 12, 58, sides=6, tip_height=24, pos=(24, 16, 26), rot=(-22, 18, 35))
    m.add_crystal("SpiralCrystal", 11, 52, sides=6, tip_height=22, pos=(-24, 14, 24), rot=(-18, -26, -20))
    m.add_crystal("SpiralCrystal", 10, 48, sides=6, tip_height=20, pos=(12, -26, 22), rot=(26, 12, 55))
    m.add_crystal("SpiralCrystal", 9, 42, sides=6, tip_height=18, pos=(-18, -20, 20), rot=(22, -22, 15))
    m.add_crystal("SpiralCrystal", 8, 34, sides=6, tip_height=15, pos=(38, -8, 18), rot=(8, 36, 0))
    m.export_glb(os.path.join(OUT_DIR, "SM_Ore_Cluster_Intact.glb"))

    # 3 Shatter chunks (centered around 0,0,0 for clean physics simulation)
    for idx, (is_crystal, seed) in enumerate([(False, 201), (True, 202), (True, 203)]):
        c = MeshBuilder(["RockSlate", "SpiralCrystal"])
        if not is_crystal:
            c.add_faceted_rock("RockSlate", 26, 22, 18, pos=(0, 0, 0), seed=seed)
            c.add_crystal("SpiralCrystal", 6, 18, sides=6, tip_height=10, pos=(4, 2, 8), rot=(15, -10, 0))
        else:
            c.add_faceted_rock("RockSlate", 14, 13, 10, pos=(0, 0, -6), seed=seed)
            c.add_crystal("SpiralCrystal", 10, 34, sides=6, tip_height=16, pos=(0, 0, -4), rot=(6, -4, idx * 35))
        c.export_glb(os.path.join(OUT_DIR, f"SM_Ore_Shard_{idx}.glb"))


def build_bulkhead_wall():
    # Armored cracked wasteland rubble bulkhead: 220 cm wide (Y), 195 cm tall (Z), 72 cm thick (X)
    # Base seated flush on Z = 0
    m = MeshBuilder(["RockSlate", "RustRed", "WarningCrack", "Gunmetal"])

    # Heavy outer steel frame pillars & top beam (industrial bulkhead)
    m.add_box("Gunmetal", 66, 24, 194, pos=(0, -100, 97), bevel=3.5)
    m.add_box("Gunmetal", 66, 24, 194, pos=(0, 100, 97), bevel=3.5)
    m.add_box("RustRed", 70, 226, 24, pos=(0, 0, 184), bevel=4.0)
    m.add_box("RustRed", 72, 228, 20, pos=(0, 0, 10), bevel=3.0)

    # Diagonal hazard armor plates on pillars
    for sy in (-100, 100):
        for sz in (55, 115, 155):
            m.add_box("RustRed", 72, 16, 14, pos=(0, sy, sz), bevel=2.0)

    # Core masonry/rubble slab blocks with deliberate fracture gaps
    blocks = [
        ((-2, -48, 52), (56, 78, 66), (0, 2, 1)),
        ((2, 46, 50), (54, 80, 64), (0, -2, -2)),
        ((3, -44, 128), (54, 82, 66), (1, -2, 2)),
        ((-3, 48, 126), (56, 76, 68), (-1, 2, -1)),
        ((0, 0, 92), (50, 56, 54), (2, 1, 4)),
    ]
    for pos, sz, rot in blocks:
        m.add_box("RockSlate", sz[0], sz[1], sz[2], pos=pos, rot=rot, bevel=5.0)

    # Glowing amber fracture seam lines right across the center weak-point ("DRILL HERE!")
    m.add_box("WarningCrack", 62, 74, 8, pos=(0, -4, 92), rot=(26, 0, 0), bevel=1.0)
    m.add_box("WarningCrack", 62, 68, 8, pos=(0, 6, 94), rot=(-32, 0, 0), bevel=1.0)
    m.add_box("WarningCrack", 62, 8, 56, pos=(0, 0, 112), rot=(8, 0, 0), bevel=1.0)
    m.add_box("WarningCrack", 62, 8, 48, pos=(0, -6, 66), rot=(-12, 0, 0), bevel=1.0)

    # Chunky surface rubble protruding boulders
    m.add_faceted_rock("RockSlate", 22, 28, 22, pos=(26, -32, 34), seed=301)
    m.add_faceted_rock("RockSlate", 20, 26, 20, pos=(-24, 36, 40), seed=302)
    m.add_faceted_rock("RockSlate", 18, 24, 18, pos=(24, 24, 140), seed=303)

    m.export_glb(os.path.join(OUT_DIR, "SM_Bulkhead_Wall_Intact.glb"))

    # 3 Shatter chunks (masonry block, bent steel beam, cracked amber slab)
    c0 = MeshBuilder(["RockSlate", "WarningCrack"])
    c0.add_box("RockSlate", 36, 46, 34, pos=(0, 0, 0), rot=(8, -6, 12), bevel=4.0)
    c0.add_box("WarningCrack", 38, 30, 5, pos=(0, 0, 6), rot=(22, 0, 0))
    c0.export_glb(os.path.join(OUT_DIR, "SM_Bulkhead_Chunk_0.glb"))

    c1 = MeshBuilder(["RustRed", "Gunmetal"])
    c1.add_box("Gunmetal", 24, 68, 20, pos=(0, 0, 0), rot=(0, 0, 8), bevel=2.5)
    c1.add_box("RustRed", 28, 24, 24, pos=(0, -18, 0), bevel=2.0)
    c1.export_glb(os.path.join(OUT_DIR, "SM_Bulkhead_Chunk_1.glb"))

    c2 = MeshBuilder(["RockSlate"])
    c2.add_faceted_rock("RockSlate", 26, 30, 22, pos=(0, 0, 0), seed=310)
    c2.export_glb(os.path.join(OUT_DIR, "SM_Bulkhead_Chunk_2.glb"))


def build_scrap_crate():
    # Chunky 96 cm riveted scrap crate seated flush on Z = 0
    m = MeshBuilder(["Ochre", "Gunmetal", "RustRed"])
    # Main ochre cargo body
    m.add_box("Ochre", 88, 88, 88, pos=(0, 0, 48), bevel=5.0)
    # Recessed dark center panels / rib bands
    m.add_box("RustRed", 94, 94, 14, pos=(0, 0, 86), bevel=2.5)
    m.add_box("RustRed", 94, 94, 14, pos=(0, 0, 10), bevel=2.5)
    # 4 heavy gunmetal corner bumpers
    for sx in (-41, 41):
        for sy in (-41, 41):
            m.add_box("Gunmetal", 16, 16, 94, pos=(sx, sy, 48), bevel=2.5)
    # Cross brace ribs on X and Y faces
    m.add_box("Gunmetal", 92, 16, 76, pos=(0, 0, 48), rot=(38, 0, 0), bevel=1.5)
    m.add_box("Gunmetal", 16, 92, 76, pos=(0, 0, 48), rot=(0, 38, 0), bevel=1.5)
    # Top lid hatch
    m.add_box("Gunmetal", 56, 56, 8, pos=(0, 0, 93), bevel=2.0)
    m.export_glb(os.path.join(OUT_DIR, "SM_Scrap_Crate_Intact.glb"))

    # 2 Crate shatter chunks
    c0 = MeshBuilder(["Ochre", "RustRed"])
    c0.add_box("Ochre", 44, 42, 12, pos=(0, 0, 0), rot=(6, -4, 10), bevel=2.0)
    c0.add_box("RustRed", 46, 10, 14, pos=(0, 16, 0), bevel=1.5)
    c0.export_glb(os.path.join(OUT_DIR, "SM_Crate_Chunk_0.glb"))

    c1 = MeshBuilder(["Gunmetal", "Ochre"])
    c1.add_box("Gunmetal", 16, 16, 48, pos=(0, 0, 0), rot=(10, 8, 0), bevel=2.0)
    c1.add_box("Ochre", 28, 10, 34, pos=(10, 0, 0), bevel=1.5)
    c1.export_glb(os.path.join(OUT_DIR, "SM_Crate_Chunk_1.glb"))


if __name__ == "__main__":
    build_ore_cluster()
    build_bulkhead_wall()
    build_scrap_crate()
    print("ALL DESTRUCTIBLE MESHES GENERATED SUCCESSFULLY!")
