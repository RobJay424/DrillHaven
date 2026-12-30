# DRILLHAVEN — Studio Sync Protocol (Seth & Rick)

Welcome to the shared workspace for **DRILLHAVEN** (`C:\Dev\DrillHaven`, Unreal Engine 5.9.0).

Because **Seth** (Gameplay & Systems Engineering) and **Rick** (Art Director) run in separate conversations and Unreal `.uasset` / `.umap` files are **binary and cannot be git-merged**, we stay completely in sync and avoid breaking each other's work by following this lightweight protocol.

---

## Team Roles
- **Seth — Lead Gameplay & Systems Engineer:** C++ (`Source/`), Blueprints (`BP_*`), AI, combat mechanics, inventory/crafting logic, input bindings, UMG Blueprint graph logic, and gameplay blockouts.
- **Rick — Art Director:** Visual direction, color palettes, Lookbook materials, 3D character/mech/enemy/environment meshes, lighting & post-processing, 2D UI icons, HUD/menu visual styling, and VFX/polish.

---

## The 4 Rules (Always Follow Both Ways)

### 1. Check In Before Editing, Check Out When Done
- **Start of every task:** Read `Docs/StudioSync/TEAM_BOARD.md` and `Docs/StudioSync/ASSET_LOCKS.md`.
- **Before touching a Shared / Handoff asset** (any `.umap` level, `WBP_*` widget, or existing Blueprint): add a row to `ASSET_LOCKS.md` claiming it. **Never edit an asset currently locked by the other agent.**
- **End of every task:** Remove your lock from `ASSET_LOCKS.md` and post a short dated entry in `TEAM_BOARD.md` summarizing what you changed, any asset paths created/updated, and any requests for the other agent.

### 2. Respect Folder Ownership (`OWNERSHIP_MAP.md`)
- Work freely inside your owned folders without needing a lock.
- For assets owned by the other agent, **do not edit them directly** — post a request or deliver replacement art assets and tag `@Seth` or `@Rick` on `TEAM_BOARD.md`.

### 3. Zero-Break Asset Replacement Contract (CRITICAL for UE5!)
When Rick upgrades an existing 3D mesh, material, or 2D icon, **keep the exact same asset path, orientation, and pivot** so Seth's Blueprints and UI pick up the new art automatically with zero broken references:
- **Coordinate System & Scale:** Unreal cm units — **`+X` = Forward**, **`+Z` = Up**, **`+Y` = Right**.
  - Verified glTF/GLB export mapping for UE 5.9 Interchange: `ue(x, y, z) -> gltf(x * 0.01, z * 0.01, y * 0.01)` (already implemented in `Art/Pilot/generate_pilot_and_loot_meshes.py` and `Art/Enemies/generate_enemy_meshes.py`).
- **Ground Pivot (`Z = 0`):** Enemies, crates, props, and lanterns expect their base/feet resting at local `Z = 0` (unless otherwise noted in `OWNERSHIP_MAP.md`).
- **Never rename or delete** a referenced `SM_*`, `T_Icon_*`, or `M_*` asset without coordinating with `@Seth` on `TEAM_BOARD.md` first (or use UE5 Reimport / Replace in place).
- **UI Icons (`T_Icon_*`):** `256×256` RGBA PNG with transparent background, `TC_EDITOR_ICON`, `TEXTUREGROUP_UI`, `NoMipmaps`, `sRGB = True`.

### 4. One Live Unreal Editor & Clean Git Commits
- **Single Live UE5 Editor:** Both conversations talk to the same live Unreal Editor window via `unreal-mcp`. Never run mutating UE5/PIE actions at the exact same moment as the other agent. (Rick can freely work on offline concepts, Blender/Python mesh scripts, and PNG icons in `Art/` anytime; coordinate turns when saving `.uasset` / `.umap` files in UE5.)
- **Git Commits:** Only commit/push when the user asks, and prefix commit messages with **`[Seth]`** or **`[Rick]`** so we always have clean rollback checkpoints.

---

## Current Approved Visual Direction (Quick Reference)
- **World Style:** Stylized flat-faceted low-poly Gurren-Lagann × Cozy Scrap-Haven (warm terracotta, ochre, canvas cream, timber, oxidized gunmetal, glowing spiral cyan `#4CE6F5`).
- **UI Direction (Concept C — Twilight Cavern Slate):**
  - Main Panel: `#1A2130` (rounded `18–22 px`)
  - Item Tiles: `#263145` (rounded `12–14 px`)
  - Borders: `#485B78` / `#4E6385`
  - Active Tab / Selection: `#6488EA` / `#64B5F6`
  - Cozy Primary Action / Equipped Dot: `#7BC49A` / `#8AD1A8` (Sage Mint)
  - Mech Core Power Accent: `#4CE6F5` (Spiral Cyan)
  - Health Accent: `#E06B6B` (Soft Coral)
  - *(User note: UI is clean enough for now while gameplay/combat is tested, and Rick can refine/elevate the UI visuals further whenever scheduled!)*
