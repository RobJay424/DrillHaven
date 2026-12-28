"""
DRILLHAVEN — Sunken Crater Haven & Sunken Burrows Environment Kit Generator
Generates stylized, low-poly faceted Lookbook-matched glTF 2.0 (.glb) meshes
using the verified UE 5.9 glTF Interchange axis mapping (ue(x,y,z) -> gltf(x,z,y)*0.01).

Outputs to C:\Dev\DrillHaven\Art\Environment\Exports\:
  - SM_Crater_CliffWall.glb    (Layered terracotta/slate cliff segment, 600w x 520h x 260d, base Z=0)
  - SM_Haven_Hearth.glb        (Central cozy Spiral Hearth reactor-bonfire, 240 diam x 210h, base Z=0)
  - SM_Haven_LanternPost.glb   (Warm amber paper-and-steel camp lantern post, 260h, base Z=0)
  - SM_Haven_Awning.glb        (Patched desert canvas canopy & timber posts for camp nook, 420x280x290h)
  - SM_Burrows_ArchRib.glb     (Heavy rusted steel tunnel support arch, 740w inner clear ~560w x 460h)
  - SM_Burrows_RailSegment.glb (Rusted underground mining track segment, 400 long x 180 wide, base Z=0)
  - SM_Burrows_Pillar.glb      (Ruined monolithic cavern support column, 150x150x620h, base Z=0)
  - SM_Burrows_MossPatch.glb   (Bioluminescent cyan underground moss cluster, 180x140x24h, base Z=0)
  - SM_Burrows_RockSlab.glb    (Chunky faceted slate floor/ceiling rock slab, 600x600x120, base Z=0)
"""

import json
import math
import os
import random
import struct

OUT_DIR = r"C:\Dev\DrillHaven\Art\Environment\Exports"
os.makedirs(OUT_DIR, exist_ok=True)


def ue_to_gltf(x, y, z):
    return (x * 0.01, z * 0.01, y * 0.01)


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

    def add_cylinder(self, mat, r_bot, r_top, height, sides=10, pos=(0, 0, 0), rot=(0, 0, 0)):
        """Vertical frustum/cylinder from z=0 to z=height in local space."""
        bot_r, top_r = [], []
        for i in range(sides):
            ang = 2.0 * math.pi * i / sides
            c, s = math.cos(ang), math.sin(ang)
            bot_r.append(self._xform((c * r_bot, s * r_bot, 0.0), pos, rot))
            top_r.append(self._xform((c * r_top, s * r_top, height), pos, rot))
        bot_c = self._xform((0, 0, 0), pos, rot)
        top_c = self._xform((0, 0, height), pos, rot)
        mid_c = self._xform((0, 0, height * 0.5), pos, rot)
        for i in range(sides):
            j = (i + 1) % sides
            self.add_quad_outward(mat, bot_r[i], bot_r[j], top_r[j], top_r[i], mid_c)
            self.add_tri_outward(mat, bot_c, bot_r[j], bot_r[i], mid_c)
            if r_top > 0.01:
                self.add_tri_outward(mat, top_c, top_r[i], top_r[j], mid_c)

    def add_faceted_rock(self, mat, rx, ry, rz, pos=(0, 0, 0), rot=(0, 0, 0), seed=1, flat_bottom=False):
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
            jitter = rng.uniform(0.82, 1.16)
            px, py, pz = nx * rx * jitter, ny * ry * jitter, nz * rz * jitter
            if flat_bottom and pz < -rz * 0.42:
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
                "bufferView": bv_pos, "componentType": 5126, "count": vert_count,
                "type": "VEC3", "min": min_p, "max": max_p,
            })

            align4()
            norm_off = len(bin_chunks)
            bin_chunks += norm_data
            bv_norm = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": norm_off, "byteLength": len(norm_data), "target": 34962})
            acc_norm = len(accessors)
            accessors.append({"bufferView": bv_norm, "componentType": 5126, "count": vert_count, "type": "VEC3"})

            primitives.append({"attributes": {"POSITION": acc_pos, "NORMAL": acc_norm}, "material": mat_idx})

        align4()
        base = os.path.splitext(os.path.basename(filepath))[0]
        gltf = {
            "asset": {"version": "2.0", "generator": "DrillHaven Environment Kit Generator"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": base}],
            "materials": [{"name": m} for m in self.material_names],
            "meshes": [{"name": base, "primitives": primitives}],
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
        print(f"Exported {os.path.basename(filepath)} ({total_tris} tris)")


def build_crater_cliff():
    # Layered terracotta & slate faceted cliff wall segment (base Z=0, width Y=620, height Z=540, depth X=260)
    m = MeshBuilder(["Terracotta", "RockSlate"])
    # Lower slate rock ledge
    m.add_box("RockSlate", 250, 620, 175, pos=(0, 0, 87), bevel=18.0)
    # Mid terracotta sandstone cliff band
    m.add_box("Terracotta", 220, 610, 210, pos=(18, 0, 265), rot=(0, -3, 0), bevel=22.0)
    # Upper overhanging rim cap
    m.add_box("Terracotta", 240, 630, 170, pos=(28, 0, 445), rot=(0, 4, 0), bevel=24.0)
    # Faceted protruding buttress boulders for organic silhouette
    m.add_faceted_rock("RockSlate", 105, 140, 120, pos=(-85, -180, 95), seed=401, flat_bottom=True)
    m.add_faceted_rock("Terracotta", 95, 130, 130, pos=(-75, 175, 220), seed=402)
    m.add_faceted_rock("RockSlate", 110, 150, 110, pos=(-90, 20, 70), seed=403, flat_bottom=True)
    m.add_faceted_rock("Terracotta", 100, 160, 110, pos=(-65, -90, 385), seed=404)
    m.export_glb(os.path.join(OUT_DIR, "SM_Crater_CliffWall.glb"))


def build_haven_hearth():
    # Cozy central Spiral Hearth campfire/reactor: stone ring + steel tripod + blazing honey-amber fire core
    m = MeshBuilder(["RockSlate", "Gunmetal", "RustRed", "HearthGlow"])
    # Octagonal stone hearth base
    m.add_cylinder("RockSlate", 132, 118, 36, sides=8, pos=(0, 0, 0))
    m.add_cylinder("Gunmetal", 98, 92, 16, sides=8, pos=(0, 0, 36))
    # Glowing honey-amber ember core + faceted flame spires
    m.add_cylinder("HearthGlow", 72, 46, 38, sides=8, pos=(0, 0, 44))
    m.add_cylinder("HearthGlow", 38, 2, 72, sides=6, pos=(0, 0, 68), rot=(5, -4, 0))
    m.add_cylinder("HearthGlow", 22, 2, 50, sides=6, pos=(24, 16, 62), rot=(-12, 14, 25))
    m.add_cylinder("HearthGlow", 20, 2, 46, sides=6, pos=(-22, -14, 60), rot=(14, -10, -20))
    # 4 curved industrial steel tripod struts framing a suspended chimney hood
    for i in range(4):
        ang = math.radians(45 + i * 90)
        cx, cy = math.cos(ang) * 96, math.sin(ang) * 96
        m.add_box("Gunmetal", 16, 16, 155, pos=(cx * 0.88, cy * 0.88, 112), rot=(math.sin(ang) * 14, -math.cos(ang) * 14, 45 + i * 90), bevel=2.0)
    # Rust-red riveted hood ring & conical chimney top
    m.add_cylinder("RustRed", 82, 44, 48, sides=8, pos=(0, 0, 175))
    m.add_cylinder("Gunmetal", 30, 26, 46, sides=8, pos=(0, 0, 222))
    m.export_glb(os.path.join(OUT_DIR, "SM_Haven_Hearth.glb"))


def build_lantern_post():
    # Cozy wasteland camp lamp post with hanging glowing amber lantern
    m = MeshBuilder(["Gunmetal", "RustRed", "HearthGlow", "Timber"])
    m.add_cylinder("Gunmetal", 22, 16, 26, sides=6, pos=(0, 0, 0))
    m.add_box("Timber", 14, 14, 240, pos=(0, 0, 140), bevel=1.5)
    # Angled arm bracket
    m.add_box("Gunmetal", 64, 10, 10, pos=(26, 0, 248), rot=(0, -10, 0), bevel=1.0)
    # Lantern cap + glowing paper-amber housing + bottom cap
    m.add_cylinder("RustRed", 22, 6, 14, sides=6, pos=(54, 0, 232))
    m.add_cylinder("HearthGlow", 16, 18, 30, sides=6, pos=(54, 0, 202))
    m.add_cylinder("Gunmetal", 14, 18, 8, sides=6, pos=(54, 0, 194))
    m.export_glb(os.path.join(OUT_DIR, "SM_Haven_LanternPost.glb"))


def build_haven_awning():
    # Cozy patched desert-canvas workshop shelter (420 wide Y, 280 deep X, 280 tall Z — mech-scale clearance!)
    m = MeshBuilder(["Timber", "CanvasCream", "RustRed", "Gunmetal"])
    # 4 timber corner posts (100% clear 380w x 240h walk-through!)
    for sx in (-125, 125):
        for sy in (-190, 190):
            h = 285 if sx < 0 else 245
            m.add_box("Timber", 18, 18, h, pos=(sx, sy, h * 0.5), bevel=2.0)
            m.add_box("Gunmetal", 24, 24, 18, pos=(sx, sy, 9), bevel=2.0)
    # Sloped patched canvas canopy roof + rust-red trim bands
    m.add_box("CanvasCream", 295, 425, 14, pos=(0, 0, 268), rot=(0, 8.5, 0), bevel=2.0)
    m.add_box("RustRed", 302, 54, 18, pos=(0, -188, 268), rot=(0, 8.5, 0), bevel=1.5)
    m.add_box("RustRed", 302, 54, 18, pos=(0, 188, 268), rot=(0, 8.5, 0), bevel=1.5)
    m.add_box("RustRed", 302, 48, 18, pos=(0, 0, 268), rot=(0, 8.5, 0), bevel=1.5)
    # Cozy wooden workbench tucked along the back edge
    m.add_box("Timber", 66, 220, 12, pos=(-90, 0, 86), bevel=2.0)
    m.add_box("Timber", 54, 16, 82, pos=(-90, -95, 41), bevel=1.5)
    m.add_box("Timber", 54, 16, 82, pos=(-90, 95, 41), bevel=1.5)
    m.export_glb(os.path.join(OUT_DIR, "SM_Haven_Awning.glb"))


def build_burrows_arch_rib():
    # Heavy industrial mining tunnel rib framing the Sunken Burrows (clear opening: 600 wide Y x 420 tall Z)
    m = MeshBuilder(["Gunmetal", "RustRed", "RockSlate"])
    # Left & Right heavy steel legs
    m.add_box("Gunmetal", 62, 56, 350, pos=(0, -330, 175), bevel=4.0)
    m.add_box("Gunmetal", 62, 56, 350, pos=(0, 330, 175), bevel=4.0)
    # Angled haunches
    m.add_box("RustRed", 68, 60, 155, pos=(0, -280, 395), rot=(-38, 0, 0), bevel=4.0)
    m.add_box("RustRed", 68, 60, 155, pos=(0, 280, 395), rot=(38, 0, 0), bevel=4.0)
    # Top cross header beam
    m.add_box("Gunmetal", 64, 490, 56, pos=(0, 0, 448), bevel=4.0)
    # Rust-red keystone bracket
    m.add_box("RustRed", 74, 110, 66, pos=(0, 0, 448), bevel=3.0)
    # Concrete footings
    m.add_box("RockSlate", 82, 82, 34, pos=(0, -330, 17), bevel=4.0)
    m.add_box("RockSlate", 82, 82, 34, pos=(0, 330, 17), bevel=4.0)
    m.export_glb(os.path.join(OUT_DIR, "SM_Burrows_ArchRib.glb"))


def build_rail_segment():
    # Rusted mining rail track segment (400 cm long X, 170 cm wide Y, flush Z=0)
    m = MeshBuilder(["Timber", "Gunmetal"])
    for ix in range(-160, 180, 64):
        m.add_box("Timber", 20, 175, 10, pos=(ix, 0, 5), bevel=1.5)
    m.add_box("Gunmetal", 400, 12, 14, pos=(0, -64, 14), bevel=1.0)
    m.add_box("Gunmetal", 400, 12, 14, pos=(0, 64, 14), bevel=1.0)
    m.export_glb(os.path.join(OUT_DIR, "SM_Burrows_RailSegment.glb"))


def build_burrows_pillar():
    # Ruined subterranean cavern column (150x150x620h, base Z=0)
    m = MeshBuilder(["RockSlate", "Gunmetal", "RustRed"])
    m.add_box("RockSlate", 168, 168, 54, pos=(0, 0, 27), bevel=8.0)
    m.add_cylinder("RockSlate", 70, 62, 520, sides=8, pos=(0, 0, 50))
    # Industrial steel reinforcement bands
    for sz in (130, 290, 450):
        m.add_cylinder("RustRed", 74, 74, 24, sides=8, pos=(0, 0, sz))
        m.add_cylinder("Gunmetal", 78, 78, 8, sides=8, pos=(0, 0, sz + 8))
    m.add_box("RockSlate", 174, 174, 58, pos=(0, 0, 590), bevel=8.0)
    m.export_glb(os.path.join(OUT_DIR, "SM_Burrows_Pillar.glb"))


def build_moss_patch():
    # Bioluminescent cyan underground moss cluster (base Z=0)
    m = MeshBuilder(["RockSlate", "BioMoss"])
    m.add_faceted_rock("RockSlate", 88, 72, 16, pos=(0, 0, 6), seed=501, flat_bottom=True)
    for px, py, r, h, sd in [
        (0, 0, 34, 14, 502),
        (36, 22, 26, 12, 503),
        (-34, 18, 28, 11, 504),
        (22, -28, 24, 13, 505),
        (-26, -24, 22, 10, 506),
    ]:
        m.add_faceted_rock("BioMoss", r, r * 0.85, h, pos=(px, py, 12), seed=sd, flat_bottom=True)
    m.export_glb(os.path.join(OUT_DIR, "SM_Burrows_MossPatch.glb"))


def build_rock_slab():
    # Stylized chunky subterranean rock wall/ceiling slab (600x600x120, base Z=0)
    m = MeshBuilder(["RockSlate"])
    m.add_box("RockSlate", 600, 600, 120, pos=(0, 0, 60), bevel=14.0)
    m.export_glb(os.path.join(OUT_DIR, "SM_Burrows_RockSlab.glb"))


if __name__ == "__main__":
    build_crater_cliff()
    build_haven_hearth()
    build_lantern_post()
    build_haven_awning()
    build_burrows_arch_rib()
    build_rail_segment()
    build_burrows_pillar()
    build_moss_patch()
    build_rock_slab()
    print("ALL ENVIRONMENT KIT MESHES GENERATED SUCCESSFULLY!")
