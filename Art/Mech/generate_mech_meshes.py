"""
DRILLHAVEN — Concept-Accurate Modular Pocket-Mech 3D Mesh Generator (glTF 2.0 .glb)

Generates hard-surface, beveled, faceted 3D meshes matching:
  - docs/concept_art/modular_arms_design_sheet.png
  - docs/concept_art/pocket_mech_combat_action.png
  - docs/concept_art/haven_crater_sanctuary.png

Authoring coordinate system: Unreal Engine space (+X Forward, +Y Right, +Z Up, cm).
Exported to glTF 2.0 binary (.glb) with named material slots:
  RustRed, Ochre, Gunmetal, Bronze, InkFillBlack, SpiralCore
"""

import json
import math
import os
import struct

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Axis conversion from UE (ux=+Fwd, uy=+Right, uz=+Up, cm) to glTF (meters, RH Y-up).
# Adjust MODE if Unreal Interchange maps axes differently on verification.
AXIS_MODE = "X_FWD_Z_RIGHT"  # gx = ux/100, gy = uz/100, gz = uy/100 -> UE (+X Fwd, +Y Right, +Z Up)


def ue_to_gltf(x, y, z):
    s = 0.01
    if AXIS_MODE == "NEGX_FWD_NEGZ_RIGHT":
        # UE Interchange maps glTF (gx, gy, gz) -> UE (-gx, -gz, +gy) * 100
        return (-x * s, z * s, -y * s)
    elif AXIS_MODE == "Z_FWD_NEGX_RIGHT":
        # UE (+X Fwd, +Y Right, +Z Up) -> glTF (+Z Fwd, -X Right, +Y Up)
        return (-y * s, z * s, x * s)
    elif AXIS_MODE == "X_FWD_Z_RIGHT":
        return (x * s, z * s, y * s)
    elif AXIS_MODE == "X_FWD_NEGZ_RIGHT":
        return (x * s, z * s, -y * s)
    elif AXIS_MODE == "NEGZ_FWD_X_RIGHT":
        return (y * s, z * s, -x * s)
    raise ValueError(AXIS_MODE)


def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_scale(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def v_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_len(a):
    return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def v_norm(a):
    l = v_len(a)
    if l < 1e-9:
        return (0.0, 0.0, 1.0)
    return (a[0] / l, a[1] / l, a[2] / l)


def rot_x(p, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)


def rot_y(p, deg):
    # Right-handed rotation around +Y: positive pitch tilts +Z toward +X (or +X toward -Z)
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)


def rot_z(p, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def xform(p, translate=(0, 0, 0), rx=0.0, ry=0.0, rz=0.0):
    q = p
    if rx:
        q = rot_x(q, rx)
    if ry:
        q = rot_y(q, ry)
    if rz:
        q = rot_z(q, rz)
    return (q[0] + translate[0], q[1] + translate[1], q[2] + translate[2])


MATERIAL_DEFAULTS = {
    "RustRed": ([0.468, 0.119, 0.068, 1.0], 0.22, 0.48),
    "Ochre": ([0.462, 0.301, 0.188, 1.0], 0.15, 0.55),
    "Gunmetal": ([0.060, 0.065, 0.075, 1.0], 0.72, 0.38),
    "Bronze": ([0.220, 0.135, 0.075, 1.0], 0.65, 0.40),
    "InkFillBlack": ([0.005, 0.005, 0.007, 1.0], 0.0, 0.95),
    "SpiralCore": ([0.05, 0.90, 0.75, 1.0], 0.0, 0.15),
}


class MeshBuilder:
    """Builds multi-material hard-surface triangle meshes in UE space and exports .glb."""

    def __init__(self, name):
        self.name = name
        # mat_name -> list of (p0, p1, p2, n0, n1, n2, uv0, uv1, uv2) in UE coords
        self.buckets = {}

    def _bucket(self, mat):
        if mat not in self.buckets:
            self.buckets[mat] = []
        return self.buckets[mat]

    def add_tri(self, p0, p1, p2, mat, normals=None, uvs=None):
        e1 = v_sub(p1, p0)
        e2 = v_sub(p2, p0)
        fn = v_cross(e1, e2)
        if v_len(fn) < 1e-8:
            return
        fn = v_norm(fn)
        if normals is None:
            n0 = n1 = n2 = fn
        else:
            n0, n1, n2 = normals
        if uvs is None:
            # Simple triplanar-ish UV from dominant normal axis
            ax, ay, az = abs(fn[0]), abs(fn[1]), abs(fn[2])
            if az >= ax and az >= ay:
                uv0 = (p0[0] * 0.02, p0[1] * 0.02)
                uv1 = (p1[0] * 0.02, p1[1] * 0.02)
                uv2 = (p2[0] * 0.02, p2[1] * 0.02)
            elif ax >= ay:
                uv0 = (p0[1] * 0.02, p0[2] * 0.02)
                uv1 = (p1[1] * 0.02, p1[2] * 0.02)
                uv2 = (p2[1] * 0.02, p2[2] * 0.02)
            else:
                uv0 = (p0[0] * 0.02, p0[2] * 0.02)
                uv1 = (p1[0] * 0.02, p1[2] * 0.02)
                uv2 = (p2[0] * 0.02, p2[2] * 0.02)
        else:
            uv0, uv1, uv2 = uvs
        self._bucket(mat).append((p0, p1, p2, n0, n1, n2, uv0, uv1, uv2))

    def add_quad(self, p0, p1, p2, p3, mat, flip=False):
        if flip:
            self.add_tri(p0, p2, p1, mat)
            self.add_tri(p0, p3, p2, mat)
        else:
            self.add_tri(p0, p1, p2, mat)
            self.add_tri(p0, p2, p3, mat)

    def add_poly_cap(self, ring, mat, flip=False):
        if len(ring) < 3:
            return
        cx = sum(p[0] for p in ring) / len(ring)
        cy = sum(p[1] for p in ring) / len(ring)
        cz = sum(p[2] for p in ring) / len(ring)
        c = (cx, cy, cz)
        n = len(ring)
        for i in range(n):
            p0 = ring[i]
            p1 = ring[(i + 1) % n]
            if flip:
                self.add_tri(c, p1, p0, mat)
            else:
                self.add_tri(c, p0, p1, mat)

    def add_loft(self, rings, mat, cap_start=True, cap_end=True, flip=False):
        """
        Connects a sequence of rings (each a list of N points in consistent winding).
        By default expects rings ordered so (r0[i], r0[i+1], r1[i+1], r1[i]) faces outward.
        Automatically checks outward orientation relative to loft center!
        """
        if len(rings) < 2:
            return
        n = len(rings[0])
        # Auto-check orientation using middle ring
        mid = len(rings) // 2
        r0 = rings[max(0, mid - 1)]
        r1 = rings[min(len(rings) - 1, mid)]
        if r0 is r1:
            r0, r1 = rings[0], rings[1]
        c0 = tuple(sum(p[k] for p in r0) / n for k in range(3))
        c1 = tuple(sum(p[k] for p in r1) / n for k in range(3))
        cm = tuple((c0[k] + c1[k]) * 0.5 for k in range(3))
        # Measure dot of quad normals with outward vector from loft center
        score = 0.0
        for i in range(n):
            j = (i + 1) % n
            a, b, d = r0[i], r0[j], r1[i]
            fn = v_cross(v_sub(b, a), v_sub(d, a))
            qm = tuple((a[k] + b[k] + d[k]) / 3.0 for k in range(3))
            score += v_dot(fn, v_sub(qm, cm))
        need_flip = (score < 0) ^ flip

        for k in range(len(rings) - 1):
            ra = rings[k]
            rb = rings[k + 1]
            for i in range(n):
                j = (i + 1) % n
                if need_flip:
                    self.add_quad(ra[i], rb[i], rb[j], ra[j], mat)
                else:
                    self.add_quad(ra[i], ra[j], rb[j], rb[i], mat)

        if cap_start:
            # Outward normal at start points away from rings[1]
            self.add_poly_cap(rings[0], mat, flip=(not need_flip))
        if cap_end:
            self.add_poly_cap(rings[-1], mat, flip=need_flip)

    def add_chamfered_box(
        self,
        sx,
        sy,
        sz,
        bevel=2.0,
        mat="Ochre",
        center=(0, 0, 0),
        rx=0.0,
        ry=0.0,
        rz=0.0,
        taper_top=(1.0, 1.0),
        taper_bot=(1.0, 1.0),
    ):
        """Builds a true beveled hard-surface armor block (octagonal cross-section lofted with top/bottom chamfers)."""
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        b = min(bevel, hx * 0.45, hy * 0.45, hz * 0.45)

        def make_oct_ring(z, scale_x, scale_y, inset):
            x1 = max(0.2, hx * scale_x - inset)
            y1 = max(0.2, hy * scale_y - inset)
            bx = min(b * scale_x, x1 * 0.48)
            by = min(b * scale_y, y1 * 0.48)
            pts = [
                (x1, y1 - by, z),
                (x1 - bx, y1, z),
                (-x1 + bx, y1, z),
                (-x1, y1 - by, z),
                (-x1, -y1 + by, z),
                (-x1 + bx, -y1, z),
                (x1 - bx, -y1, z),
                (x1, -y1 + by, z),
            ]
            return [xform(p, center, rx, ry, rz) for p in pts]

        tx0, ty0 = taper_bot
        tx1, ty1 = taper_top
        rings = [
            make_oct_ring(-hz, tx0, ty0, b),
            make_oct_ring(-hz + b, tx0, ty0, 0.0),
            make_oct_ring(hz - b, tx1, ty1, 0.0),
            make_oct_ring(hz, tx1, ty1, b),
        ]
        self.add_loft(rings, mat, cap_start=True, cap_end=True)

    def add_lathe(
        self,
        profile,
        segments=24,
        axis="Z",
        center=(0, 0, 0),
        rx=0.0,
        ry=0.0,
        rz=0.0,
        mat="Gunmetal",
        cap_start=True,
        cap_end=True,
        ellip=(1.0, 1.0),
        angle_range=(0.0, 360.0),
    ):
        """
        Revolves profile [(r, t), ...] along axis ('X', 'Y', or 'Z').
        If angle_range is full 360, builds closed rings; otherwise builds partial arc.
        """
        a0 = math.radians(angle_range[0])
        a1 = math.radians(angle_range[1])
        full = abs(angle_range[1] - angle_range[0] - 360.0) < 1e-4

        rings = []
        for r, t in profile:
            ring = []
            count = segments if full else segments + 1
            for i in range(count):
                frac = i / segments
                ang = a0 + (a1 - a0) * frac
                ca = math.cos(ang) * r * ellip[0]
                sa = math.sin(ang) * r * ellip[1]
                if axis == "Z":
                    p = (ca, sa, t)
                elif axis == "X":
                    p = (t, ca, sa)
                elif axis == "Y":
                    p = (ca, t, sa)
                else:
                    raise ValueError(axis)
                ring.append(xform(p, center, rx, ry, rz))
            rings.append(ring)

        if full:
            # Handle degenerate tip rings (r == 0) cleanly by clamping tiny r
            fixed_rings = []
            for idx, (r, t) in enumerate(profile):
                if r < 1e-4:
                    # Keep tiny radius so loft normals stay valid
                    ring = []
                    for i in range(segments):
                        ang = a0 + (a1 - a0) * (i / segments)
                        ca = math.cos(ang) * 0.05 * ellip[0]
                        sa = math.sin(ang) * 0.05 * ellip[1]
                        if axis == "Z":
                            p = (ca, sa, t)
                        elif axis == "X":
                            p = (t, ca, sa)
                        else:
                            p = (ca, t, sa)
                        ring.append(xform(p, center, rx, ry, rz))
                    fixed_rings.append(ring)
                else:
                    fixed_rings.append(rings[idx])
            self.add_loft(fixed_rings, mat, cap_start=cap_start, cap_end=cap_end)
        else:
            # Open sweep surface
            for k in range(len(rings) - 1):
                ra, rb = rings[k], rings[k + 1]
                for i in range(len(ra) - 1):
                    self.add_quad(ra[i], ra[i + 1], rb[i + 1], rb[i], mat)

    def add_beveled_extrusion_x(
        self,
        poly_yz,
        x_back,
        x_front,
        bevel_x=2.0,
        bevel_in=1.8,
        mat="RustRed",
        curve_x_fn=None,
    ):
        """
        Extrudes a 2D polygon [(y, z), ...] along X from x_back to x_front with chamfered front/back edges.
        Optional curve_x_fn(y, z) adds curvature to X!
        """
        n = len(poly_yz)
        cy = sum(p[0] for p in poly_yz) / n
        cz = sum(p[1] for p in poly_yz) / n

        def inset_poly(amount):
            out = []
            for y, z in poly_yz:
                dy, dz = y - cy, z - cz
                l = math.hypot(dy, dz)
                if l > 1e-5:
                    s = max(0.05, (l - amount) / l)
                    out.append((cy + dy * s, cz + dz * s))
                else:
                    out.append((y, z))
            return out

        def make_ring(poly, xval):
            pts = []
            for y, z in poly:
                dx = curve_x_fn(y, z) if curve_x_fn else 0.0
                pts.append((xval + dx, y, z))
            return pts

        p_in = inset_poly(bevel_in)
        bx = min(bevel_x, abs(x_front - x_back) * 0.4)
        rings = [
            make_ring(p_in, x_back),
            make_ring(poly_yz, x_back + bx),
            make_ring(poly_yz, x_front - bx),
            make_ring(p_in, x_front),
        ]
        self.add_loft(rings, mat, cap_start=True, cap_end=True)

    def add_cylinder(
        self,
        r,
        length,
        axis="Z",
        segments=20,
        bevel=1.2,
        center=(0, 0, 0),
        rx=0.0,
        ry=0.0,
        rz=0.0,
        mat="Gunmetal",
    ):
        hl = length * 0.5
        b = min(bevel, r * 0.35, hl * 0.35)
        profile = [
            (r - b, -hl),
            (r, -hl + b),
            (r, hl - b),
            (r - b, hl),
        ]
        self.add_lathe(
            profile,
            segments=segments,
            axis=axis,
            center=center,
            rx=rx,
            ry=ry,
            rz=rz,
            mat=mat,
        )

    def add_mirror_y(self, other_builder):
        """Copies all geometry from other_builder mirrored across Y=0 (fixing winding)."""
        for mat, tris in other_builder.buckets.items():
            b = self._bucket(mat)
            for p0, p1, p2, n0, n1, n2, uv0, uv1, uv2 in tris:
                mp0 = (p0[0], -p0[1], p0[2])
                mp1 = (p1[0], -p1[1], p1[2])
                mp2 = (p2[0], -p2[1], p2[2])
                mn0 = (n0[0], -n0[1], n0[2])
                mn1 = (n1[0], -n1[1], n1[2])
                mn2 = (n2[0], -n2[1], n2[2])
                # Mirroring reverses handedness -> swap vertex 1 and 2
                b.append((mp0, mp2, mp1, mn0, mn2, mn1, uv0, uv2, uv1))

    def export_glb(self, filepath):
        """Writes self-contained glTF 2.0 binary (.glb) with named material slots."""
        mat_names = sorted(self.buckets.keys())
        materials = []
        for mname in mat_names:
            rgba, metal, rough = MATERIAL_DEFAULTS.get(
                mname, ([0.5, 0.5, 0.5, 1.0], 0.1, 0.6)
            )
            mdef = {
                "name": mname,
                "pbrMetallicRoughness": {
                    "baseColorFactor": rgba,
                    "metallicFactor": metal,
                    "roughnessFactor": rough,
                },
            }
            if mname == "SpiralCore":
                mdef["emissiveFactor"] = [0.1, 0.9, 0.8]
            materials.append(mdef)

        bin_chunks = bytearray()
        buffer_views = []
        accessors = []
        primitives = []

        def align4():
            rem = len(bin_chunks) % 4
            if rem:
                bin_chunks.extend(b"\x00" * (4 - rem))

        def push_vec3(vecs, target=34962):
            align4()
            offset = len(bin_chunks)
            mn = [1e30, 1e30, 1e30]
            mx = [-1e30, -1e30, -1e30]
            for v in vecs:
                bin_chunks.extend(struct.pack("<fff", v[0], v[1], v[2]))
                for k in range(3):
                    if v[k] < mn[k]:
                        mn[k] = v[k]
                    if v[k] > mx[k]:
                        mx[k] = v[k]
            length = len(bin_chunks) - offset
            bv_idx = len(buffer_views)
            buffer_views.append(
                {"buffer": 0, "byteOffset": offset, "byteLength": length, "target": target}
            )
            acc_idx = len(accessors)
            accessors.append(
                {
                    "bufferView": bv_idx,
                    "componentType": 5126,
                    "count": len(vecs),
                    "type": "VEC3",
                    "min": mn,
                    "max": mx,
                }
            )
            return acc_idx

        def push_vec2(vecs, target=34962):
            align4()
            offset = len(bin_chunks)
            for v in vecs:
                bin_chunks.extend(struct.pack("<ff", v[0], v[1]))
            length = len(bin_chunks) - offset
            bv_idx = len(buffer_views)
            buffer_views.append(
                {"buffer": 0, "byteOffset": offset, "byteLength": length, "target": target}
            )
            acc_idx = len(accessors)
            accessors.append(
                {
                    "bufferView": bv_idx,
                    "componentType": 5126,
                    "count": len(vecs),
                    "type": "VEC2",
                }
            )
            return acc_idx

        def push_indices(indices):
            align4()
            offset = len(bin_chunks)
            for idx in indices:
                bin_chunks.extend(struct.pack("<I", idx))
            length = len(bin_chunks) - offset
            bv_idx = len(buffer_views)
            buffer_views.append(
                {"buffer": 0, "byteOffset": offset, "byteLength": length, "target": 34963}
            )
            acc_idx = len(accessors)
            accessors.append(
                {
                    "bufferView": bv_idx,
                    "componentType": 5125,
                    "count": len(indices),
                    "type": "SCALAR",
                    "min": [min(indices)],
                    "max": [max(indices)],
                }
            )
            return acc_idx

        # Check handedness determinant of ue_to_gltf:
        ex = ue_to_gltf(100, 0, 0)
        ey = ue_to_gltf(0, 100, 0)
        ez = ue_to_gltf(0, 0, 100)
        det = v_dot(ex, v_cross(ey, ez))
        # UE is left-handed, glTF is right-handed.
        # In UE LH, outward triangle (p0, p1, p2) has v_cross(p1-p0, p2-p0) pointing INWARD by RH rule,
        # Wait: our add_loft uses RH v_cross(b-a, d-a) pointing OUTWARD in (x,y,z) triples!
        # Since glTF ALSO uses RH rule for front-face CCW normals:
        # If det > 0, (g0, g1, g2) keeps RH outward CCW!
        # If det < 0, we swap (g1, g2) so glTF RH front-face CCW points outward!
        flip_winding = det < 0

        total_tris = 0
        for mat_idx, mname in enumerate(mat_names):
            tris = self.buckets[mname]
            if not tris:
                continue
            positions = []
            normals = []
            uvs = []
            indices = []
            base = 0
            for p0, p1, p2, n0, n1, n2, uv0, uv1, uv2 in tris:
                g0 = ue_to_gltf(*p0)
                g1 = ue_to_gltf(*p1)
                g2 = ue_to_gltf(*p2)
                gn0 = v_norm(ue_to_gltf(*n0))
                gn1 = v_norm(ue_to_gltf(*n1))
                gn2 = v_norm(ue_to_gltf(*n2))
                if flip_winding:
                    positions.extend([g0, g2, g1])
                    normals.extend([gn0, gn2, gn1])
                    uvs.extend([uv0, uv2, uv1])
                else:
                    positions.extend([g0, g1, g2])
                    normals.extend([gn0, gn1, gn2])
                    uvs.extend([uv0, uv1, uv2])
                indices.extend([base, base + 1, base + 2])
                base += 3
                total_tris += 1

            pos_acc = push_vec3(positions)
            nrm_acc = push_vec3(normals)
            uv_acc = push_vec2(uvs)
            idx_acc = push_indices(indices)

            primitives.append(
                {
                    "attributes": {
                        "POSITION": pos_acc,
                        "NORMAL": nrm_acc,
                        "TEXCOORD_0": uv_acc,
                    },
                    "indices": idx_acc,
                    "material": mat_idx,
                }
            )

        align4()
        gltf = {
            "asset": {"version": "2.0", "generator": "DrillHavenMechGenerator"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"name": self.name, "mesh": 0}],
            "meshes": [{"name": self.name, "primitives": primitives}],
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
            f.write(struct.pack("<III", 0x46546C67, 2, total_len))
            f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
            f.write(json_bytes)
            f.write(struct.pack("<II", len(bin_chunks), 0x004E4942))
            f.write(bin_chunks)

        print(f"Wrote {os.path.basename(filepath)}: {total_tris} tris, mats={mat_names}")


# =============================================================================
# 1. FACE-CHASSIS TORSO (SM_Mech_FaceChassis)
#    Origin = MechRoot ground center (0,0,0). Spans Z = 40..158 cm.
# =============================================================================
def build_face_chassis():
    m = MeshBuilder("SM_Mech_FaceChassis")

    # --- A. Sculpted Egg-Shield Main Hull (Ochre back/sides, tapering to V-jaw) ---
    # Cross-section rings from pelvis (Z=42) up to cockpit rim (Z=150)
    # Front flattens/sculpts slightly for the face recess; back curves smoothly
    hull_levels = [
        # (z, rx_front, rx_back, ry, flat_front)
        (42.0, 22.0, 26.0, 24.0, 0.15),
        (52.0, 34.0, 38.0, 36.0, 0.18),
        (68.0, 42.0, 46.0, 46.0, 0.22),
        (88.0, 46.0, 50.0, 53.0, 0.25),
        (108.0, 46.0, 51.0, 56.0, 0.25),
        (128.0, 44.0, 50.0, 54.0, 0.22),
        (142.0, 41.0, 48.0, 50.0, 0.16),
        (150.0, 37.0, 46.0, 45.0, 0.10),
    ]
    segs = 28
    hull_rings = []
    for z, rxf, rxb, ry, ff in hull_levels:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            if ca >= 0:
                # Front half: slightly sculpted shield plane
                x = rxf * (ca ** (1.0 - ff))
            else:
                x = -rxb * ((-ca) ** 0.92)
            y = ry * sa
            ring.append((x, y, z))
        hull_rings.append(ring)
    m.add_loft(hull_rings, "Ochre", cap_start=True, cap_end=False)

    # --- B. Open Cockpit Rim & Recessed Dark Interior (Z=120..156) ---
    rim_outer = []
    rim_top_out = []
    rim_top_in = []
    rim_inner_bot = []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        x_base = (37.0 if ca >= 0 else 46.0) * ca
        y_base = 45.0 * sa
        # Slightly raised back rim, dipped slightly at front behind brow
        z_rim = 152.0 - 3.0 * max(0.0, ca)
        rim_outer.append((x_base, y_base, 148.0))
        rim_top_out.append((x_base * 0.98, y_base * 0.98, z_rim + 3.0))
        rim_top_in.append((x_base * 0.80, y_base * 0.80, z_rim + 2.0))
        rim_inner_bot.append((x_base * 0.65, y_base * 0.65, 118.0))

    # Top cockpit armor lip (RustRed)
    m.add_loft([rim_outer, rim_top_out, rim_top_in], "RustRed", cap_start=False, cap_end=False)
    # Recessed cockpit interior bowl (InkFillBlack)
    m.add_loft([rim_top_in, rim_inner_bot], "InkFillBlack", cap_start=False, cap_end=True, flip=True)

    # Pilot backrest headrest inside rear cockpit (visible when open, tucked under closed dome)
    m.add_chamfered_box(
        10.0, 28.0, 26.0, bevel=2.5, mat="Gunmetal", center=(-28.0, 0.0, 144.0), ry=-10.0
    )
    m.add_chamfered_box(
        7.0, 22.0, 18.0, bevel=2.5, mat="Ochre", center=(-24.0, 0.0, 147.0), ry=-10.0
    )

    # --- C. Front Face Curvature Helper ---
    def face_curve_x(y, z):
        # Gentle heroic shield wrap: bows back toward cheeks and slightly forward at chin/brow
        return -0.0052 * (y * y) + 0.0006 * ((z - 96.0) ** 2)

    # --- D. Bold Outer Rust-Red Armor Frame (Seamless V-Brow, Swept Cheek Rails, Pointed V-Chin) ---
    # Unified left & right armor frame polygons (seamless temple corner, zero notch!)
    for side in (-1.0, 1.0):
        # Upper V-Brow + Temple Cap (sweeps cleanly from Forehead Core bezel out to temple)
        brow_poly = [
            (side * 14.0, 125.0),
            (side * 44.0, 132.0),
            (side * 52.0, 136.0),
            (side * 50.0, 145.0),
            (side * 16.0, 138.0),
        ]
        if side < 0:
            brow_poly = list(reversed(brow_poly))
        m.add_beveled_extrusion_x(
            brow_poly, 39.0, 56.5, bevel_x=2.2, bevel_in=1.5, mat="RustRed", curve_x_fn=face_curve_x
        )

        # Swept Cheek Rail overlapping seamlessly into the temple & chin
        cheek_poly = [
            (side * 39.0, 134.0),
            (side * 52.0, 136.0),
            (side * 48.0, 88.0),
            (side * 35.0, 62.0),
            (side * 24.0, 68.0),
            (side * 37.0, 94.0),
        ]
        if side < 0:
            cheek_poly = list(reversed(cheek_poly))
        m.add_beveled_extrusion_x(
            cheek_poly, 38.0, 55.5, bevel_x=2.2, bevel_in=1.5, mat="RustRed", curve_x_fn=face_curve_x
        )

    # 2. Prominent Pointed V-Chin / Jaw Guard (bottom front)
    chin_poly = [
        (-35.0, 66.0),
        (-24.0, 72.0),
        (-13.0, 58.0),
        (0.0, 54.0),
        (13.0, 58.0),
        (24.0, 72.0),
        (35.0, 66.0),
        (23.0, 47.0),
        (0.0, 38.0),
        (-23.0, 47.0),
    ]
    m.add_beveled_extrusion_x(
        chin_poly, 36.0, 57.5, bevel_x=2.6, bevel_in=1.8, mat="RustRed", curve_x_fn=face_curve_x
    )

    # --- E. Recessed Sculpted Ochre Face Plate (Cheekbones, Jaw, Prominent Nose Bridge) ---
    # Lower face & cheeks base mask
    face_mask_poly = [
        (-38.0, 122.0),
        (38.0, 122.0),
        (36.0, 90.0),
        (24.0, 65.0),
        (11.0, 56.0),
        (-11.0, 56.0),
        (-24.0, 65.0),
        (-36.0, 90.0),
    ]
    m.add_beveled_extrusion_x(
        face_mask_poly, 38.0, 50.5, bevel_x=1.5, bevel_in=1.2, mat="Ochre", curve_x_fn=face_curve_x
    )

    # Sculpted Left & Right Cheekbone Plates (faceted heroic planes below eyes)
    for side in (-1.0, 1.0):
        cb_poly = [
            (side * 8.5, 103.0),
            (side * 35.0, 108.0),
            (side * 33.5, 86.0),
            (side * 16.0, 78.0),
            (side * 8.0, 84.0),
        ]
        if side < 0:
            cb_poly = list(reversed(cb_poly))
        m.add_beveled_extrusion_x(
            cb_poly, 45.0, 53.2, bevel_x=1.6, bevel_in=1.2, mat="Ochre", curve_x_fn=face_curve_x
        )

    # Prominent Sculpted Vertical Nose Bridge (descending boldly between eyes)
    nose_poly = [
        (-6.2, 125.0),
        (6.2, 125.0),
        (7.5, 100.0),
        (5.5, 87.0),
        (0.0, 83.5),
        (-5.5, 87.0),
        (-7.5, 100.0),
    ]
    m.add_beveled_extrusion_x(
        nose_poly, 46.0, 58.2, bevel_x=2.8, bevel_in=2.4, mat="Ochre", curve_x_fn=face_curve_x
    )
    # Crisp dark anime shadow crease directly under nose tip so nose pops in any lighting
    nose_shadow = [
        (-5.2, 85.5),
        (5.2, 85.5),
        (3.8, 82.8),
        (0.0, 81.6),
        (-3.8, 82.8),
    ]
    m.add_beveled_extrusion_x(
        nose_shadow, 49.0, 54.4, bevel_x=0.5, bevel_in=0.3, mat="InkFillBlack", curve_x_fn=face_curve_x
    )

    # Upper lip / chin block
    lip_poly = [
        (-19.0, 73.0),
        (19.0, 73.0),
        (14.0, 58.0),
        (0.0, 55.0),
        (-14.0, 58.0),
    ]
    m.add_beveled_extrusion_x(
        lip_poly, 46.0, 52.6, bevel_x=1.4, bevel_in=1.2, mat="Ochre", curve_x_fn=face_curve_x
    )

    # Crisp Fierce Combat Mouth Crease (Plate 01 COMBAT: straight heroic line with sharp corner ticks)
    mouth_poly = [
        (-15.5, 70.5),
        (-11.5, 73.2),
        (11.5, 73.2),
        (15.5, 70.5),
        (14.2, 69.2),
        (10.5, 71.4),
        (-10.5, 71.4),
        (-14.2, 69.2),
    ]
    m.add_beveled_extrusion_x(
        mouth_poly, 48.0, 53.5, bevel_x=0.5, bevel_in=0.3, mat="InkFillBlack", curve_x_fn=face_curve_x
    )

    # --- F. Deep Eye Visor Cavities (InkFillBlack) + Glowing Angled Eye Lenses (SpiralCore) ---
    # Deep brow shadow socket band tucked cleanly beneath V-brow
    eye_cavity = [
        (-38.0, 127.0),
        (-8.5, 121.0),
        (8.5, 121.0),
        (38.0, 127.0),
        (36.0, 106.0),
        (8.5, 104.0),
        (-8.5, 104.0),
        (-36.0, 106.0),
    ]
    m.add_beveled_extrusion_x(
        eye_cavity, 43.0, 52.2, bevel_x=0.8, bevel_in=0.5, mat="InkFillBlack", curve_x_fn=face_curve_x
    )

    # Left & Right Glowing Almond / Trapezoid Eye Lenses (fierce inward slant)
    for side in (-1.0, 1.0):
        eye_poly = [
            (side * 10.2, 113.0),
            (side * 13.0, 118.2),
            (side * 34.5, 123.5),
            (side * 35.8, 117.5),
            (side * 30.8, 110.5),
            (side * 12.8, 109.0),
        ]
        if side < 0:
            eye_poly = list(reversed(eye_poly))
        m.add_beveled_extrusion_x(
            eye_poly, 49.0, 54.8, bevel_x=1.2, bevel_in=0.9, mat="SpiralCore", curve_x_fn=face_curve_x
        )

    # --- G. Giant Circular Forehead Core (X=+49, Y=0, Z=138, tilted +12 deg up) ---
    core_center = (49.0, 0.0, 138.0)
    core_ry = -12.0  # Tilts +X nose slightly upward toward +Z

    # Outer thick chamfered Bronze/Ochre bezel ring
    bezel_prof = [
        (12.2, -3.5),
        (17.8, -3.5),
        (18.2, 2.5),
        (16.5, 5.2),
        (12.8, 5.2),
        (11.6, 3.0),
        (11.6, -2.5),
    ]
    m.add_lathe(
        bezel_prof, segments=28, axis="X", center=core_center, ry=core_ry, mat="Bronze", cap_start=False, cap_end=False
    )

    # 6 mechanical bezel lug blocks around Forehead Core rim
    for k in range(6):
        ang = math.radians(k * 60.0 + 30.0)
        ly = math.cos(ang) * 17.5
        lz = math.sin(ang) * 17.5
        p_lug = xform((1.5, ly, lz), core_center, ry=core_ry)
        m.add_chamfered_box(
            5.0, 4.2, 3.6, bevel=0.8, mat="Ochre", center=p_lug, rx=math.degrees(ang), ry=core_ry
        )

    # Top RustRed forehead keystone crest locking bezel into brow/dome
    crest_poly = [(-11.0, 146.0), (11.0, 146.0), (8.0, 159.0), (-8.0, 159.0)]
    m.add_beveled_extrusion_x(
        crest_poly, 34.0, 48.0, bevel_x=2.0, bevel_in=1.5, mat="RustRed", curve_x_fn=face_curve_x
    )

    # Dark inner ring collar (InkFillBlack)
    m.add_cylinder(12.0, 4.5, axis="X", segments=24, bevel=0.5, center=xform((2.2, 0, 0), core_center, ry=core_ry), ry=core_ry, mat="InkFillBlack")

    # Domed glowing Forehead Spiral Core lens (SpiralCore)
    lens_prof = [
        (10.8, 2.5),
        (10.8, 4.2),
        (9.2, 6.2),
        (6.2, 7.6),
        (2.8, 8.3),
        (0.0, 8.5),
    ]
    m.add_lathe(
        lens_prof, segments=24, axis="X", center=core_center, ry=core_ry, mat="SpiralCore", cap_start=True, cap_end=True
    )

    # --- H. Recessed Pure-Black Rotary Shoulder Sockets (Y = +/-54, Z = 114, X = -2) ---
    for side in (-1.0, 1.0):
        sh_c = (-2.0, side * 52.0, 114.0)
        # Outer armored socket housing ring (Ochre)
        ring_prof = [
            (24.5, -5.0 * side),
            (24.5, 2.5 * side),
            (21.5, 5.5 * side),
            (18.8, 5.5 * side),
            (18.8, -4.0 * side),
        ]
        m.add_lathe(
            ring_prof, segments=24, axis="Y", center=sh_c, mat="Ochre", cap_start=False, cap_end=False
        )
        # Pure-black recessed shoulder rotary cavity (InkFillBlack)
        m.add_cylinder(
            19.2, 9.0, axis="Y", segments=24, bevel=0.8, center=(-2.0, side * 53.0, 114.0), mat="InkFillBlack"
        )
        # Gunmetal shoulder rotary axle shaft bridging out to the arm pauldron
        m.add_cylinder(
            10.2, 22.0, axis="Y", segments=20, bevel=1.2, center=(-2.0, side * 62.0, 114.0), mat="Gunmetal"
        )
        # Collar flange ring on axle
        m.add_cylinder(
            13.2, 4.0, axis="Y", segments=20, bevel=0.8, center=(-2.0, side * 60.5, 114.0), mat="Bronze"
        )

    # --- I. Lower Pelvis Keel & Recessed Hip Sockets (Z = 40..62) ---
    m.add_chamfered_box(
        44.0, 38.0, 18.0, bevel=3.5, mat="Gunmetal", center=(-4.0, 0.0, 47.0), taper_bot=(0.75, 0.72)
    )
    for side in (-1.0, 1.0):
        # Recessed pure-black hip socket drum
        m.add_cylinder(
            14.5, 14.0, axis="Y", segments=20, bevel=1.5, center=(-4.0, side * 31.0, 54.0), mat="InkFillBlack"
        )
        # Hip axle pin
        m.add_cylinder(
            8.5, 12.0, axis="Y", segments=16, bevel=1.0, center=(-4.0, side * 37.0, 54.0), mat="Gunmetal"
        )

    # --- J. Rear Torso Armor Paneling & Back Spine Mount Plate ---
    m.add_chamfered_box(
        14.0, 48.0, 56.0, bevel=3.5, mat="RustRed", center=(-46.0, 0.0, 104.0), ry=12.0, taper_top=(0.85, 0.88)
    )
    m.add_chamfered_box(
        10.0, 34.0, 36.0, bevel=2.0, mat="Gunmetal", center=(-51.0, 0.0, 106.0), ry=12.0
    )

    m.export_glb(os.path.join(OUT_DIR, "SM_Mech_FaceChassis.glb"))


# =============================================================================
# 2. FACETED GEOMETRIC DOME CANOPY (SM_Mech_CanopyDome)
#    Pivot at CanopyHinge = (-46, 0, 146) in MechRoot space.
#    At Pitch=0 (closed), dome covers MechRoot (-46..+44, -46..+46, 146..195).
# =============================================================================
def build_canopy_dome():
    m = MeshBuilder("SM_Mech_CanopyDome")

    # Dome center in Hinge-Local space: (+45, 0, +2)
    # So at Pitch=0, world-in-MechRoot center is (-1, 0, 148), radius ~47 -> crown at Z=195!
    cx, cy, cz = 45.0, 0.0, 2.0
    rx_d, ry_d, rz_d = 46.5, 46.0, 47.0

    def dome_pt(theta, phi, scale=1.0):
        # theta: elevation 0 (equator) to pi/2 (pole); phi: azimuth 0 (+X) around Z
        ct, st = math.cos(theta), math.sin(theta)
        cp, sp = math.cos(phi), math.sin(phi)
        return (
            cx + rx_d * scale * ct * cp,
            cy + ry_d * scale * ct * sp,
            cz + rz_d * scale * st,
        )

    # --- A. Recessed Glowing Spiral Circuit Core Shell (peeks through seams!) ---
    # Build inner glowing shell slightly below the outer armor plates
    lat_steps = 8
    lon_steps = 24
    glow_rings = []
    inner_rings = []
    for i in range(lat_steps + 1):
        theta = (math.pi * 0.5) * (i / lat_steps)
        gr = []
        ir = []
        for j in range(lon_steps):
            phi = 2.0 * math.pi * (j / lon_steps)
            gr.append(dome_pt(theta, phi, 0.968))
            ir.append(dome_pt(theta, phi, 0.90))
        glow_rings.append(gr)
        inner_rings.append(ir)

    m.add_loft(glow_rings, "SpiralCore", cap_start=False, cap_end=True)
    # Dark interior cockpit ceiling liner (InkFillBlack)
    m.add_loft(inner_rings, "InkFillBlack", cap_start=False, cap_end=True, flip=True)
    # Bottom rim connecting inner liner to outer rim lip (Gunmetal)
    m.add_loft([inner_rings[0], glow_rings[0]], "Gunmetal", cap_start=False, cap_end=False)

    # --- B. Raised Beveled Geometric Armor Tiles (revealing glowing Spiral seams!) ---
    def add_dome_tile(th0, th1, ph0, ph1, mat, r_outer=1.025, r_base=0.965, bevel_frac=0.14):
        """Creates a curved 3D beveled spherical-quad armor plate floating cleanly over the glow shell."""
        dth = (th1 - th0) * bevel_frac
        dph = (ph1 - ph0) * bevel_frac
        # Sample 3x3 subdivisions so the tile curves smoothly with the dome
        sub_t = 3
        sub_p = 3

        def grid_pts(t_a, t_b, p_a, p_b, rad):
            g = []
            for it in range(sub_t + 1):
                tt = t_a + (t_b - t_a) * (it / sub_t)
                row = []
                for ip in range(sub_p + 1):
                    pp = p_a + (p_b - p_a) * (ip / sub_p)
                    row.append(dome_pt(tt, pp, rad))
                g.append(row)
            return g

        top = grid_pts(th0 + dth, th1 - dth, ph0 + dph, ph1 - dph, r_outer)
        bot = grid_pts(th0, th1, ph0, ph1, r_base)

        # Top surface
        for it in range(sub_t):
            for ip in range(sub_p):
                m.add_quad(
                    top[it][ip],
                    top[it][ip + 1],
                    top[it + 1][ip + 1],
                    top[it + 1][ip],
                    mat,
                )
        # 4 beveled perimeter skirts
        for ip in range(sub_p):
            # Bottom latitude edge (th0)
            m.add_quad(bot[0][ip], bot[0][ip + 1], top[0][ip + 1], top[0][ip], mat)
            # Top latitude edge (th1)
            m.add_quad(top[sub_t][ip], top[sub_t][ip + 1], bot[sub_t][ip + 1], bot[sub_t][ip], mat)
        for it in range(sub_t):
            # Left longitude edge (ph0)
            m.add_quad(bot[it + 1][0], bot[it][0], top[it][0], top[it + 1][0], mat)
            # Right longitude edge (ph1)
            m.add_quad(top[it + 1][sub_p], top[it][sub_p], bot[it][sub_p], bot[it + 1][sub_p], mat)

    gap_th = math.radians(3.4)
    gap_ph = math.radians(3.6)

    # 1. Lower tier armor plates (6 plates around the dome, offset to frame front crest)
    # Center front spine tile (RustRed crest) + side/back Ochre armor plates
    lower_spans = [
        (-22, 22, "RustRed"),       # Front brow keystone crest
        (22, 74, "Ochre"),          # Front-right plate
        (74, 130, "Ochre"),         # Mid-right plate
        (130, 180, "Ochre"),        # Rear-right plate
        (180, 230, "Ochre"),        # Rear-left plate
        (230, 286, "Ochre"),        # Mid-left plate
        (286, 338, "Ochre"),        # Front-left plate
    ]
    for a0, a1, mat in lower_spans:
        add_dome_tile(
            math.radians(3.0),
            math.radians(34.0) - gap_th * 0.5,
            math.radians(a0) + gap_ph * 0.5,
            math.radians(a1) - gap_ph * 0.5,
            mat,
            r_outer=1.032 if mat == "RustRed" else 1.018,
        )

    # 2. Upper tier armor plates (staggered brick/hex circuit layout like Plate 02!)
    upper_spans = [
        (-16, 16, "RustRed"),       # Central crest ridge
        (16, 92, "Ochre"),          # Upper-right front/mid
        (92, 164, "Ochre"),         # Upper-right rear
        (164, 196, "RustRed"),      # Rear spine ridge
        (196, 268, "Ochre"),        # Upper-left rear
        (268, 344, "Ochre"),        # Upper-left front/mid
    ]
    for a0, a1, mat in upper_spans:
        add_dome_tile(
            math.radians(34.0) + gap_th * 0.5,
            math.radians(66.0) - gap_th * 0.5,
            math.radians(a0) + gap_ph * 0.6,
            math.radians(a1) - gap_ph * 0.6,
            mat,
            r_outer=1.035 if mat == "RustRed" else 1.020,
        )

    # 3. Crown Cap Plate (faceted octagonal crown cap at zenith)
    crown_bot = []
    crown_top = []
    crown_segs = 12
    for i in range(crown_segs):
        phi = 2.0 * math.pi * i / crown_segs
        crown_bot.append(dome_pt(math.radians(69.5), phi, 0.97))
        crown_top.append(dome_pt(math.radians(73.0), phi, 1.028))
    crown_peak = [dome_pt(math.radians(88.0), 2.0 * math.pi * i / crown_segs, 1.030) for i in range(crown_segs)]
    m.add_loft([crown_bot, crown_top, crown_peak], "Ochre", cap_start=False, cap_end=True)

    # --- C. Rear Mechanical Hinge Knuckles right at (0, +/-14, 0) ---
    for side in (-1.0, 1.0):
        m.add_cylinder(
            5.5, 12.0, axis="Y", segments=16, bevel=0.8, center=(0.0, side * 14.0, 0.0), mat="Gunmetal"
        )
        m.add_chamfered_box(
            12.0, 7.0, 8.0, bevel=1.2, mat="Bronze", center=(4.5, side * 14.0, 2.0)
        )

    m.export_glb(os.path.join(OUT_DIR, "SM_Mech_CanopyDome.glb"))


# =============================================================================
# 3. CONICAL OVERBOOSTER BACK POD (SM_Mech_BackPod)
#    Pivot at (-46, 0, 110) in MechRoot space.
# =============================================================================
def build_back_pod():
    m = MeshBuilder("SM_Mech_BackPod")

    # Tilted boldly backward (-26 deg: top sweeps away from open canopy hinge -> ZERO clipping!)
    tilt = -26.0
    pod_origin = (-24.0, 0.0, 8.0)

    # --- A. Central Rocket Fuselage (RustRed) ---
    body_prof = [
        (16.0, -34.0),
        (22.5, -28.0),
        (24.0, -20.0),
        (24.0, 32.0),
        (22.0, 40.0),
        (19.5, 43.0),
    ]
    m.add_lathe(body_prof, segments=24, axis="Z", center=pod_origin, ry=tilt, mat="RustRed")

    # Twin Bronze clamping collar straps around barrel
    for z_off in (-8.0, 20.0):
        c_pos = xform((0.0, 0.0, z_off), pod_origin, ry=tilt)
        m.add_cylinder(25.2, 6.0, axis="Z", segments=24, bevel=1.0, center=c_pos, ry=tilt, mat="Bronze")

    # Pointed Conical Nose Cap (Bronze + Gunmetal tip)
    # Rises heroically behind & clear of the open dome canopy!
    cone_prof = [
        (21.5, 42.0),
        (22.5, 45.0),
        (20.5, 48.0),
        (13.0, 64.0),
        (5.5, 79.0),
        (0.0, 88.0),
    ]
    m.add_lathe(cone_prof, segments=24, axis="Z", center=pod_origin, ry=tilt, mat="Bronze")

    # Gunmetal tip cap accent
    tip_prof = [(6.2, 77.0), (0.0, 89.5)]
    m.add_lathe(tip_prof, segments=16, axis="Z", center=pod_origin, ry=tilt, mat="Gunmetal")

    # Main Lower Flared Thruster Bell (Gunmetal)
    bell_prof = [
        (15.0, -32.0),
        (13.0, -37.0),
        (16.5, -45.0),
        (21.0, -54.0),
        (18.5, -55.0),
        (12.5, -40.0),
    ]
    m.add_lathe(bell_prof, segments=24, axis="Z", center=pod_origin, ry=tilt, mat="Gunmetal", cap_start=False, cap_end=False)

    # Glowing Spiral exhaust core inside main thruster bell
    core_pos = xform((0.0, 0.0, -45.0), pod_origin, ry=tilt)
    m.add_cylinder(12.0, 4.0, axis="Z", segments=20, bevel=0.5, center=core_pos, ry=tilt, mat="SpiralCore")

    # --- B. Twin Flanking Mini-Booster Pods (Overbooster Pod signature!) ---
    for side in (-1.0, 1.0):
        pod_c = xform((-2.0, side * 25.0, -6.0), pod_origin, ry=tilt)
        # RustRed side booster body
        mini_prof = [
            (9.0, -18.0),
            (11.5, -14.0),
            (11.5, 16.0),
            (8.5, 24.0),
            (0.0, 30.0),
        ]
        m.add_lathe(mini_prof, segments=16, axis="Z", center=pod_c, ry=tilt - 4.0, rx=side * 8.0, mat="RustRed")
        # Bronze strap band
        m.add_cylinder(12.3, 4.0, axis="Z", segments=16, bevel=0.6, center=pod_c, ry=tilt - 4.0, rx=side * 8.0, mat="Bronze")
        # Flared Gunmetal mini thruster nozzle
        mini_bell = [
            (8.5, -17.0),
            (7.5, -21.0),
            (11.5, -30.0),
            (9.8, -30.5),
            (6.5, -21.0),
        ]
        m.add_lathe(mini_bell, segments=16, axis="Z", center=pod_c, ry=tilt - 4.0, rx=side * 8.0, mat="Gunmetal", cap_start=False, cap_end=False)
        # Inner glow core
        glow_c = xform((0.0, 0.0, -25.0), pod_c, ry=tilt - 4.0, rx=side * 8.0)
        m.add_cylinder(6.5, 3.0, axis="Z", segments=14, bevel=0.4, center=glow_c, ry=tilt - 4.0, rx=side * 8.0, mat="SpiralCore")

    # --- C. Heavy Spine Mounting Strut bridging cleanly into Chassis ---
    m.add_chamfered_box(30.0, 28.0, 34.0, bevel=2.5, mat="Gunmetal", center=(-8.0, 0.0, 2.0), ry=tilt * 0.5)

    m.export_glb(os.path.join(OUT_DIR, "SM_Mech_BackPod.glb"))


# =============================================================================
# 4 & 5. ARTICULATED SYMMETRIC ARMS + PROPER 5-FINGER MECHA HANDS
#    Upper arm pivot at shoulder axle (0, 0, 0). Elbow center at (0, +/-14, -40).
#    Forearm pivot at elbow (0, 0, 0), hanging along -Z to wrist at (0, 0, -35).
#    Hand pivot at wrist (0, 0, 0), hanging along -Z (L ~ 20 cm).
# =============================================================================
def build_arm_upper_right_builder():
    m = MeshBuilder("SM_Mech_ArmUpper_R")

    # --- A. Tall Vertical Chamfered Shield Pauldron (matches Plates 01-03!) ---
    # Inner rotary shoulder hub drum
    m.add_cylinder(15.5, 12.0, axis="Y", segments=20, bevel=1.2, center=(0.0, 6.0, 0.0), mat="InkFillBlack")
    # Inner Ochre armored housing frame
    m.add_chamfered_box(
        36.0, 15.0, 56.0, bevel=3.0, mat="Ochre", center=(0.0, 13.0, 10.0), taper_top=(0.88, 0.92), taper_bot=(0.90, 0.94)
    )
    # Outer thick beveled RustRed vertical shield plate
    m.add_chamfered_box(
        32.0, 12.0, 48.0, bevel=3.2, mat="RustRed", center=(0.0, 20.5, 8.0), taper_top=(0.88, 0.88), taper_bot=(0.90, 0.90)
    )
    # Bold Top Ochre cap bevel crown rising cleanly above shoulder
    m.add_chamfered_box(
        30.0, 17.5, 13.0, bevel=2.8, mat="Ochre", center=(0.0, 15.0, 39.5), taper_top=(0.82, 0.82)
    )
    # Pauldron accent rivets
    for bz in (-9.0, 24.0):
        m.add_cylinder(2.5, 3.2, axis="Y", segments=12, bevel=0.4, center=(0.0, 26.2, bz), mat="Gunmetal")

    # --- B. Clean Tapered Ochre Upper Arm / Bicep (Z = -10 .. -38) ---
    m.add_chamfered_box(
        21.0, 20.0, 28.0, bevel=3.0, mat="Ochre", center=(0.0, 14.0, -24.0), taper_bot=(0.86, 0.86)
    )
    # Dark bicep collar band above elbow
    m.add_chamfered_box(
        18.0, 18.0, 5.0, bevel=1.0, mat="Gunmetal", center=(0.0, 14.0, -35.5)
    )

    # --- C. Mechanical Elbow Drum centered precisely at (0, +14, -40) ---
    m.add_cylinder(11.0, 22.0, axis="Y", segments=18, bevel=1.2, center=(0.0, 14.0, -40.0), mat="Gunmetal")
    m.add_cylinder(6.8, 24.5, axis="Y", segments=14, bevel=0.8, center=(0.0, 14.0, -40.0), mat="InkFillBlack")

    return m


def build_forearm_right_builder():
    """Symmetric heroic armored forearm hanging along -Z from elbow (0,0,0) to wrist (0,0,-35)."""
    m = MeshBuilder("SM_Mech_Forearm_R")

    # Upper elbow yoke collar (Z = -2..-12)
    m.add_chamfered_box(
        19.5, 19.0, 12.0, bevel=2.4, mat="Ochre", center=(0.0, 0.0, -7.0), taper_top=(0.86, 0.86)
    )

    # Main tapered Ochre armored forearm housing (Z = -10..-33)
    m.add_chamfered_box(
        23.5, 22.0, 24.0, bevel=3.0, mat="Ochre", center=(0.0, 0.0, -21.0), taper_top=(0.88, 0.88), taper_bot=(0.94, 0.94)
    )

    # Sculpted RustRed outer forearm armor shield (on +Y outer lateral face, wraps cleanly!)
    m.add_chamfered_box(
        21.0, 9.5, 25.0, bevel=2.8, mat="RustRed", center=(0.0, 9.5, -20.5), taper_top=(0.86, 0.86), taper_bot=(0.92, 0.86)
    )
    # Front/outer beveled RustRed gauntlet ridge ribs (matching Plates 01 & 03)
    m.add_chamfered_box(
        18.0, 15.0, 7.0, bevel=1.6, mat="RustRed", center=(3.0, 3.0, -28.0)
    )
    # Recessed dark accent vent on outer guard
    m.add_chamfered_box(
        8.0, 3.0, 4.0, bevel=0.5, mat="InkFillBlack", center=(0.0, 13.8, -16.0)
    )

    # Heavy rotary Gunmetal + Bronze wrist cuff socket at Z = -32..-36
    m.add_cylinder(10.5, 6.0, axis="Z", segments=18, bevel=0.8, center=(0.0, 0.0, -33.5), mat="Gunmetal")
    m.add_cylinder(11.8, 2.8, axis="Z", segments=18, bevel=0.5, center=(0.0, 0.0, -32.0), mat="Bronze")

    return m


def build_hand_right_builder():
    """
    Proper sculpted articulated 5-finger mecha hand/fist!
    Pivot (0,0,0) = wrist ball. Hangs along -Z.
    +X = front (thumb side), +Y = outer/back-of-hand side, -Y = inner palm side!
    """
    m = MeshBuilder("SM_Mech_Hand_R")

    # 1. Wrist rotary ball joint (InkFillBlack)
    m.add_cylinder(7.8, 5.5, axis="Z", segments=16, bevel=1.2, center=(0.0, 0.0, -1.5), mat="InkFillBlack")

    # 2. Palm block (Gunmetal) & Back-of-Hand Armored Dorsal Plate (Ochre/Bronze)
    # Slightly angled naturally so knuckles face outward (+Y) and palm faces inward (-Y)
    m.add_chamfered_box(
        16.5, 11.5, 11.0, bevel=2.0, mat="Gunmetal", center=(0.5, 0.5, -8.0), taper_bot=(0.94, 0.92)
    )
    # Sculpted dorsal hand armor plate on outer face (+Y)
    m.add_chamfered_box(
        15.5, 5.5, 9.5, bevel=1.6, mat="Ochre", center=(0.5, 5.2, -7.5), taper_top=(0.86, 0.85)
    )
    # Heavy Bronze beveled knuckle guard ridge along the bottom-outer edge of the palm
    m.add_chamfered_box(
        17.0, 6.2, 4.6, bevel=1.2, mat="Bronze", center=(0.5, 4.8, -13.0)
    )

    # 3. Four Distinct Articulated Curled Fingers (Index -> Pinky along +X -> -X)
    finger_specs = [
        # (x_pos, width, prox_len, dist_len)
        (6.0, 3.6, 7.2, 6.2),   # Index
        (2.0, 3.8, 7.8, 6.6),   # Middle
        (-2.1, 3.6, 7.3, 6.2),  # Ring
        (-5.9, 3.2, 6.2, 5.4),  # Pinky
    ]
    for fx, fw, l_prox, l_dist in finger_specs:
        # Knuckle hinge cylinder (InkFillBlack)
        m.add_cylinder(1.9, fw * 0.92, axis="X", segments=10, bevel=0.3, center=(fx, 3.0, -13.4), mat="InkFillBlack")
        # Proximal phalanx descending and curling gently inward (-Y)
        m.add_chamfered_box(
            fw, 4.4, l_prox, bevel=0.85, mat="Gunmetal",
            center=(fx, 1.8, -13.4 - l_prox * 0.45), rx=20.0
        )
        # Middle finger joint accent
        j_z = -13.4 - l_prox * 0.86
        m.add_cylinder(1.6, fw * 0.88, axis="X", segments=10, bevel=0.25, center=(fx, 0.2, j_z), mat="InkFillBlack")
        # Distal phalanx curling firmly inward toward palm (-Y)
        m.add_chamfered_box(
            fw * 0.94, 4.0, l_dist, bevel=0.8, mat="Gunmetal",
            center=(fx, -2.6, j_z - 1.5), rx=74.0
        )

    # 4. Opposable Articulated Thumb on front-inner edge (+X, -Y)
    # Thumb base metacarpal
    m.add_chamfered_box(
        5.8, 5.4, 7.2, bevel=1.2, mat="Gunmetal",
        center=(7.8, -3.2, -8.5), rx=-25.0, ry=-18.0
    )
    # Thumb knuckle joint
    m.add_cylinder(2.0, 4.5, axis="Y", segments=10, bevel=0.3, center=(8.6, -4.6, -12.2), mat="InkFillBlack")
    # Thumb distal phalanx curling boldly across the front of the index/middle fingers
    m.add_chamfered_box(
        5.0, 5.2, 7.6, bevel=1.1, mat="Gunmetal",
        center=(5.8, -4.4, -14.8), ry=56.0, rx=-15.0
    )
    # Thumb outer armor cap accent
    m.add_chamfered_box(
        4.2, 2.2, 4.8, bevel=0.6, mat="Bronze",
        center=(7.0, -5.8, -13.8), ry=52.0, rx=-15.0
    )

    return m


def build_arms_and_hands():
    # Right & Left Upper Arms (mirrored across Y=0)
    ur = build_arm_upper_right_builder()
    ur.export_glb(os.path.join(OUT_DIR, "SM_Mech_ArmUpper_R.glb"))
    ul = MeshBuilder("SM_Mech_ArmUpper_L")
    ul.add_mirror_y(ur)
    ul.export_glb(os.path.join(OUT_DIR, "SM_Mech_ArmUpper_L.glb"))

    # Right & Left Forearms (mirrored across Y=0)
    fr = build_forearm_right_builder()
    fr.export_glb(os.path.join(OUT_DIR, "SM_Mech_Forearm_R.glb"))
    fl = MeshBuilder("SM_Mech_Forearm_L")
    fl.add_mirror_y(fr)
    fl.export_glb(os.path.join(OUT_DIR, "SM_Mech_Forearm_L.glb"))

    # Right & Left Sculpted 5-Finger Mecha Hands (mirrored across Y=0)
    hr = build_hand_right_builder()
    hr.export_glb(os.path.join(OUT_DIR, "SM_Mech_Hand_R.glb"))
    hl = MeshBuilder("SM_Mech_Hand_L")
    hl.add_mirror_y(hr)
    hl.export_glb(os.path.join(OUT_DIR, "SM_Mech_Hand_L.glb"))


# =============================================================================
# 6. MODULAR FLUTED HELICAL AUGER DRILL (SM_Mech_AugerDrill)
#    Pivot (0,0,0) = rear mounting hub. Points straight +X (L = 97 cm).
#    Brushed steel Gunmetal spiral cone with crisp dark undercut seam grooves!
# =============================================================================
def build_auger_drill():
    m = MeshBuilder("SM_Mech_AugerDrill")

    # --- A. Rear Stepped Bronze Mounting Collar (X = 0..20 cm) ---
    collar_prof = [
        (9.5, -4.0),
        (13.5, 0.0),
        (17.5, 3.0),
        (19.8, 6.0),
        (19.8, 15.0),
        (18.2, 18.0),
        (16.4, 20.0),
    ]
    m.add_lathe(collar_prof, segments=24, axis="X", mat="Bronze")

    # 8 radial mechanical locking ribs around the Bronze collar
    for k in range(8):
        ang = math.radians(k * 45.0)
        ry = math.cos(ang) * 19.5
        rz = math.sin(ang) * 19.5
        m.add_chamfered_box(
            10.5, 3.6, 3.6, bevel=0.6, mat="Gunmetal", center=(10.5, ry, rz), rx=math.degrees(ang)
        )

    # Glowing Spiral Energy Collar Seam right behind the drill flutes (X = 18.5..21.5)
    m.add_cylinder(17.6, 3.0, axis="X", segments=24, bevel=0.4, center=(19.5, 0.0, 0.0), mat="SpiralCore")

    # --- B. Metallic Gunmetal Conical Core Shaft (X = 20..94 cm) ---
    core_prof = [
        (14.8, 20.0),
        (11.8, 40.0),
        (7.8, 62.0),
        (3.8, 80.0),
        (0.0, 94.0),
    ]
    m.add_lathe(core_prof, segments=24, axis="X", mat="Gunmetal")

    # --- C. True 3D Spiraling Helical Drill Flutes (3.8 full turns!) ---
    turns = 3.8
    steps = 116
    x_start = 20.0
    x_end = 92.5

    def build_helix_strand(phase_offset):
        rings = []
        for i in range(steps + 1):
            t = i / steps
            x_c = x_start + (x_end - x_start) * t
            taper = (1.0 - t) ** 0.88
            r_root = max(0.3, 14.0 * taper)
            r_mid = max(0.5, 18.2 * taper)
            r_crest = max(0.7, 20.4 * taper)
            pitch_span = (x_end - x_start) / turns
            w_back = pitch_span * 0.62 * (0.45 + 0.55 * taper)
            w_front = pitch_span * 0.09 * (0.45 + 0.55 * taper)

            ang = phase_offset + t * turns * 2.0 * math.pi
            ca, sa = math.cos(ang), math.sin(ang)

            p0 = (max(x_start, x_c - w_back), r_root * ca, r_root * sa)
            p1 = (max(x_start, x_c - w_back * 0.30), r_mid * ca, r_mid * sa)
            p2 = (x_c, r_crest * ca, r_crest * sa)
            p3 = (min(x_end + 1.5, x_c + w_front), r_root * ca, r_root * sa)
            rings.append([p0, p1, p2, p3])

        for i in range(steps):
            ra = rings[i]
            rb = rings[i + 1]
            m.add_quad(ra[0], rb[0], rb[1], ra[1], "Gunmetal")
            m.add_quad(ra[1], rb[1], rb[2], ra[2], "Gunmetal")
            m.add_quad(ra[2], rb[2], rb[3], ra[3], "InkFillBlack")
            m.add_quad(ra[3], rb[3], rb[0], ra[0], "Gunmetal")

        m.add_poly_cap(rings[0], "Gunmetal", flip=True)
        m.add_poly_cap(rings[-1], "Gunmetal", flip=False)

    build_helix_strand(0.0)

    # Sharp metallic steel needle tip cone at very front (X = 86..97.5 cm)
    tip_prof = [(3.8, 86.0), (1.9, 92.0), (0.0, 97.5)]
    m.add_lathe(tip_prof, segments=16, axis="X", mat="Gunmetal")

    m.export_glb(os.path.join(OUT_DIR, "SM_Mech_AugerDrill.glb"))


# =============================================================================
# 7. ARTICULATED 2-JOINT LEGS (SM_Mech_Thigh_L/R + SM_Mech_ShinFoot_L/R)
#    Thigh pivot at hip drum (0,0,0). Knee axle at (6, +/-9, -27).
#    ShinFoot pivot at knee axle (0,0,0); flat sole rests precisely at Z = -27.0!
# =============================================================================
def build_thigh_right_builder():
    m = MeshBuilder("SM_Mech_Thigh_R")

    # Hip ball / drum (InkFillBlack)
    m.add_cylinder(12.0, 13.0, axis="Y", segments=18, bevel=1.2, center=(0.0, 0.0, 0.0), mat="InkFillBlack")

    # Lofted muscular rounded Ochre thigh shell (Z = +7 down to -26)
    thigh_levels = [
        (7.0, 0.0, 4.0, 13.5, 12.5),
        (0.0, 2.0, 8.0, 19.0, 16.5),
        (-10.0, 4.5, 10.0, 20.0, 17.0),
        (-20.0, 6.0, 9.5, 16.0, 14.5),
        (-26.0, 6.0, 9.0, 12.0, 11.5),
    ]
    segs = 18
    t_rings = []
    for z, cx, cy, rx, ry in thigh_levels:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ring.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang), z))
        t_rings.append(ring)
    m.add_loft(t_rings, "Ochre", cap_start=True, cap_end=True)

    # Outer thigh armor bevel plate
    m.add_chamfered_box(
        20.0, 5.5, 22.0, bevel=1.8, mat="Ochre", center=(3.5, 24.5, -9.0), ry=10.0
    )

    # Mechanical Knee Drum centered precisely at (6.0, +9.0, -27.0)
    m.add_cylinder(10.5, 24.0, axis="Y", segments=18, bevel=1.2, center=(6.0, 9.0, -27.0), mat="Gunmetal")
    m.add_cylinder(6.5, 26.5, axis="Y", segments=14, bevel=0.8, center=(6.0, 9.0, -27.0), mat="InkFillBlack")

    return m


def build_shinfoot_right_builder():
    """Shin guard + ankle + beveled wedge boot. Pivot = knee axle (0,0,0). Sole = Z -27.0."""
    m = MeshBuilder("SM_Mech_ShinFoot_R")

    # Bold Angled Rust-Red Shin Guard (Z = +4 .. -17)
    m.add_chamfered_box(
        23.0, 24.5, 22.0, bevel=2.8, mat="RustRed", center=(3.5, 0.0, -8.0), ry=-8.0, taper_top=(0.86, 0.88)
    )
    # Dark mechanical ankle joint
    m.add_cylinder(9.0, 18.0, axis="Y", segments=16, bevel=1.0, center=(0.5, 0.0, -17.5), mat="InkFillBlack")

    # Chunky Beveled Wedge Boot (flat sole precisely at Z = -27.0!)
    sole_bot = [
        (23.0, -13.0, -27.0),
        (23.0, 13.0, -27.0),
        (-16.0, 14.0, -27.0),
        (-16.0, -14.0, -27.0),
    ]
    sole_top = [
        (24.0, -13.5, -23.2),
        (24.0, 13.5, -23.2),
        (-17.0, 14.5, -23.2),
        (-17.0, -14.5, -23.2),
    ]
    m.add_loft([sole_bot, sole_top], "Gunmetal", cap_start=True, cap_end=True)

    boot_b = [
        (22.5, -12.5, -23.2),
        (22.5, 12.5, -23.2),
        (-16.0, 13.5, -23.2),
        (-16.0, -13.5, -23.2),
    ]
    boot_m = [
        (18.5, -11.0, -18.0),
        (18.5, 11.0, -18.0),
        (-14.0, 12.5, -16.5),
        (-14.0, -12.5, -16.5),
    ]
    boot_t = [
        (10.0, -8.5, -14.0),
        (10.0, 8.5, -14.0),
        (-9.5, 10.0, -13.0),
        (-9.5, -10.0, -13.0),
    ]
    m.add_loft([boot_b, boot_m, boot_t], "RustRed", cap_start=True, cap_end=True)

    # Front Ochre toe-guard accent cap
    m.add_chamfered_box(
        10.0, 18.0, 6.0, bevel=1.4, mat="Ochre", center=(17.0, 0.0, -20.2), ry=18.0
    )

    return m


def build_legs():
    tr = build_thigh_right_builder()
    tr.export_glb(os.path.join(OUT_DIR, "SM_Mech_Thigh_R.glb"))
    tl = MeshBuilder("SM_Mech_Thigh_L")
    tl.add_mirror_y(tr)
    tl.export_glb(os.path.join(OUT_DIR, "SM_Mech_Thigh_L.glb"))

    sr = build_shinfoot_right_builder()
    sr.export_glb(os.path.join(OUT_DIR, "SM_Mech_ShinFoot_R.glb"))
    sl = MeshBuilder("SM_Mech_ShinFoot_L")
    sl.add_mirror_y(sr)
    sl.export_glb(os.path.join(OUT_DIR, "SM_Mech_ShinFoot_L.glb"))


# =============================================================================
# 8. STYLIZED COZY PILOT PROXY (SM_Mech_PilotProxy)
#    Pivot at PilotVisProxy (0, 0, 152) in MechRoot space.
# =============================================================================
def build_pilot_proxy():
    m = MeshBuilder("SM_Mech_PilotProxy")

    # Cozy Ochre poncho torso tucked inside open cockpit
    poncho_prof = [
        (17.5, -20.0),
        (16.0, -8.0),
        (13.5, 0.0),
        (8.5, 6.0),
    ]
    m.add_lathe(poncho_prof, segments=16, axis="Z", ellip=(0.82, 1.12), mat="Ochre")

    # Warm RustRed scarf wrap around neck
    m.add_cylinder(9.5, 6.5, axis="Z", segments=16, bevel=1.5, center=(0.0, 0.0, 7.5), mat="RustRed")

    # Head (Ochre stylized silhouette)
    head_prof = [
        (6.0, 10.0),
        (10.0, 15.0),
        (10.5, 22.0),
        (8.8, 28.0),
        (4.5, 31.5),
        (0.0, 32.5),
    ]
    m.add_lathe(head_prof, segments=18, axis="Z", ellip=(1.04, 0.94), mat="Ochre")

    # Spiky Gurren-style hair tuft crown (Bronze/brown silhouette)
    for ang_deg, dist, z_off, sz in [
        (180, 6.5, 29.0, 9.0),
        (140, 7.0, 28.0, 8.5),
        (-140, 7.0, 28.0, 8.5),
        (95, 7.5, 26.0, 7.5),
        (-95, 7.5, 26.0, 7.5),
        (0, 3.0, 32.5, 7.0),
    ]:
        ang = math.radians(ang_deg)
        c = (math.cos(ang) * dist, math.sin(ang) * dist, z_off)
        m.add_chamfered_box(sz, sz * 0.85, sz * 0.75, bevel=1.8, mat="Bronze", center=c, rz=ang_deg, ry=25.0)

    # Oversized Aviator Forehead Goggles (Gunmetal strap + Bronze frames + glowing SpiralCore lenses)
    m.add_cylinder(10.8, 4.2, axis="Z", segments=18, bevel=0.6, center=(0.0, 0.0, 26.5), mat="Gunmetal")
    for side in (-1.0, 1.0):
        gc = (10.2, side * 4.6, 27.0)
        m.add_cylinder(4.2, 3.8, axis="X", segments=14, bevel=0.6, center=gc, rz=side * -14.0, mat="Bronze")
        m.add_cylinder(3.1, 4.4, axis="X", segments=14, bevel=0.4, center=gc, rz=side * -14.0, mat="SpiralCore")

    m.export_glb(os.path.join(OUT_DIR, "SM_Mech_PilotProxy.glb"))


def main():
    print(f"Generating DrillHaven Pocket-Mech modular .glb assets in {OUT_DIR} (AXIS_MODE={AXIS_MODE})")
    build_face_chassis()
    build_canopy_dome()
    build_back_pod()
    build_arms_and_hands()
    build_auger_drill()
    build_legs()
    build_pilot_proxy()
    print("Done! All articulated modular mech .glb files generated.")


if __name__ == "__main__":
    main()
