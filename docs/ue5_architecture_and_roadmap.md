# DRILLHAVEN — UE5 Technical Architecture & Solo-Dev Roadmap

> [!NOTE]
> **Target Engine:** Unreal Engine 5.4 / 5.5+  
> **Workflow Strategy:** Blueprints-first with a lean **~6–8 class C++ foundation** where Blueprints traditionally become brittle (structs, cross-level persistence, grid math, data assets).  
> **Companion Doc:** [game_design_document.md](./game_design_document.md)

---

## 1. The Blueprints-First + Light C++ Split

Pure Blueprint projects hit a wall quickly around **Blueprint Struct corruption**, awkward save serialization, and losing camp state across `OpenLevel` calls. Pure C++ slows down solo visual iteration. The sweet spot puts **data contracts, persistence, grid math, and core stat components in C++**, while keeping **feel, combat choreography, UI, VFX, and AI iteration in Blueprints**.

```mermaid
flowchart TD
    DA["C++ UPrimaryDataAsset Registry (Items, Buildings, MechParts, Meals, Villagers)"]
    Save["USpiralSaveGame (Disk Persistence)"]
    GI["UHavenManagerSubsystem (UGameInstanceSubsystem)"]
    Grid["UHavenGridSubsystem (UWorldSubsystem)"]
    PC["BP_DrillPlayerController"]
    IMC["Enhanced Input Mapping Contexts (Pilot, Build, Mech)"]
    Pilot["BP_PilotCharacter (Open Haven Walk & Interact)"]
    Mech["BP_MechCharacter (Pocket-Mech Rig & Combat)"]
    Spiral["USpiralComponent + UHealthPostureComponent"]
    BuildTool["BP_BuildToolComponent + BP_PlacedBuilding_Base"]

    DA --> GI
    Save <--> GI
    GI --> Grid
    GI --> PC
    PC --> IMC
    PC --> Pilot
    PC --> Mech
    Mech --> Spiral
    Pilot --> BuildTool
    BuildTool <--> Grid
```

### Decision Table: C++ vs. Blueprints

| Layer | Class / Asset | Language | Why It Belongs Here |
| :--- | :--- | :--- | :--- |
| **Data Assets** | `UItemDataAsset`, `UBuildingDataAsset`, `UMechPartDataAsset`, `UMealRecipeDataAsset`, `UVillagerDataAsset` (`UPrimaryDataAsset`) | **C++** | Rock-solid Asset Manager IDs, zero BP struct corruption on field edits, clean designer authoring inside Content Browser Data Asset instances. |
| **Core Structs & Save** | `FPlacedBuildingRecord`, `FMechLoadout`, `FInventorySlot`, `USpiralSaveGame` | **C++** | Safe versioning and fast serialization for every placed building, painted part, crop timer, and villager bond. |
| **Global Persistence** | `UHavenManagerSubsystem` (`UGameInstanceSubsystem`) | **C++** | Survives `OpenLevel` transitions automatically between `L_Haven_Persistent` and expedition maps—stores inventory, Haven Morale, active meal buff, unlocked blueprints, and placed building array. |
| **Grid Validation** | `UHavenGridSubsystem` (`UWorldSubsystem`) | **C++** | Holds `TMap<FIntPoint, FPlacedBuildingRecord>` for O(1) multi-tile footprint overlap checks, 100 cm snapping helpers, and fast cozy-radius morale queries. |
| **Combat Components** | `USpiralComponent`, `UHealthPostureComponent`, Native Gameplay Tags | **C++** (thin) + **BP** (tuning) | Deterministic float/tier events (`OnSpiralTierChanged`, `OnPostureBroken`), clean Blueprint-assignable delegates driving VFX, MetaSounds, and UI without tick bloat. |
| **Controller & Pawns** | `BP_DrillPlayerController`, `BP_PilotCharacter`, `BP_MechCharacter` | **Blueprints** | Rapid iteration on camera lag, FOV curves, mount/dismount transitions, and coyote/input buffering. |
| **Combat Moves & Feel** | Anim Montages, `ANS_DrillSweepTrace`, `ANS_ComboWindow`, `ANS_IFrames`, `ANS_ParryWindow` | **Blueprints** (optionally tiny C++ base for sweep dedupe) | Frame-accurate animation timing tweaks directly inside the Montage editor alongside Niagara spark bursts and audio notifies. |
| **Base Builder UX** | `BP_BuildToolComponent`, `BP_PlacedBuilding_Base` subclasses | **Blueprints** | Easy ghost material swapping, bouncy spawn timelines, smart-object hooks, and interactive station triggers. |
| **Enemies, UI & Audio** | StateTrees, Smart Objects, CommonUI/UMG, MetaSounds, Niagara | **Data / BP / Graphs** | Built-in UE5 visual authoring designed for fast solo creative iteration. |

> [!IMPORTANT]
> **Trade-off — Custom `USpiralComponent` + Native Gameplay Tags vs. Gameplay Ability System (GAS):**  
> For a **single-player Blueprints-first solo dev**, skip full GAS. GAS shines in multiplayer prediction and RPGs with 80+ interacting buffs, but imposes heavy C++ boilerplate (`GameplayEffect`, `AttributeSet`, `AbilitySystemComponent` lifecycle, prediction keys). A focused `USpiralComponent` + `UHealthPostureComponent` paired with UE5's **Native Gameplay Tags** (e.g., `State.Combat.ParryWindow`, `State.Mech.CanopyClosed`, `Haven.Activity.Cook`) delivers 90% of the structural clarity at ~10% of the engineering overhead. Revisit GAS only if you decide to add networked co-op later.

---

## 2. Project Directory Structure

```text
DrillHaven/
├── Source/DrillHaven/
│   ├── Core/
│   │   ├── DrillHavenTags.h/.cpp          # Native Gameplay Tags
│   │   ├── SpiralSaveGame.h/.cpp          # Persistent save payload
│   │   └── HavenManagerSubsystem.h/.cpp   # UGameInstanceSubsystem
│   ├── Data/
│   │   ├── DrillHavenTypes.h              # FPlacedBuildingRecord, FMechLoadout, FInventorySlot
│   │   ├── ItemDataAsset.h
│   │   ├── BuildingDataAsset.h
│   │   ├── MechPartDataAsset.h
│   │   ├── MealRecipeDataAsset.h
│   │   └── VillagerDataAsset.h
│   ├── Combat/
│   │   ├── SpiralComponent.h/.cpp
│   │   └── HealthPostureComponent.h/.cpp
│   └── Haven/
│       └── HavenGridSubsystem.h/.cpp      # UWorldSubsystem (TMap<FIntPoint, ...>)
└── Content/DrillHaven/
    ├── Characters/
    │   ├── Pilot/                         # Mannequin-based rig, poncho/goggles, IK
    │   └── Mech/                          # SKM_PocketMech_Core, canopy, modular arms & pods
    ├── Combat/                            # Montages, AnimNotifyStates, CameraShakes, Enemies
    ├── BaseBuilding/                      # BP_BuildToolComponent, Stations, Props, SmartObjects
    ├── Data/                              # Authored Data Assets (DA_Part_*, DA_Bldg_*, ...)
    ├── Maps/                              # L_Haven_Persistent, L_Exp_Burrows, L_Exp_Canyon, L_Exp_Spire
    ├── UI/                                # CommonUI root layouts, HUD, Garage, Canteen, Build Bar
    ├── Audio/                             # MetaSounds reactive Spiral graph, foley, camp loops
    ├── VFX/                               # Niagara drill trails, sparks, dust, build pop-in
    └── Art/Materials/                     # PP_InkOutline_Cel, M_InkFill_Black, MPC_Spiral, trims
```

---

## 3. Shared-Scale Metrics, Possession & Map Transitions

One of the biggest engineering wins from the Lagann concept sheet is **1:1 human-to-mech scale**:

| Metric | Pilot (`BP_PilotCharacter`) | Pocket-Mech (`BP_MechCharacter`) | Haven Grid Alignment |
| :--- | :--- | :--- | :--- |
| **Height** | ~170 cm | ~195 cm | Fits under standard 250 cm porch roofs & cave arches |
| **Capsule Radius** | 34 cm | 65–70 cm | Comfortably walks down **2-tile (200 cm)** cozy camp streets |
| **Grid Snap Size** | — | — | **100 cm × 100 cm** (`FIntPoint` keys in `UHavenGridSubsystem`) |

### Single Controller + Enhanced Input Swapping
`BP_DrillPlayerController` stays alive across mount/dismount and swaps **Enhanced Input Mapping Contexts (IMCs)** cleanly:
- `IMC_Pilot_Explore` — Walk, interact with stations/villagers, gift, mount mech, enter build mode.
- `IMC_Haven_Build` — Cursor/grid preview, rotate 90°/45°, place, demolish, cancel back to explore.
- `IMC_Mech_Combat` — Move/rocket-skate, Light Combo, Bore Thrust, Dash, Drill-Hook, Parry, Giga-Drill, dismount (outside combat lock).

### Mount / Dismount & Canopy Choreography
1. Pilot presses Interact near parked `BP_MechCharacter` → play quick hop-in montage toward the open cockpit rim.
2. `BP_DrillPlayerController` calls `Possess(MechPawn)` + `SetViewTargetWithBlend(MechPawn, 0.35s, Cubic)` and swaps `IMC_Pilot_Explore` → `IMC_Mech_Combat`.
3. While inside Haven or idle out of combat, **`CanopyDome` remains retracted/open**. Upon entering combat aggro, crossing an expedition gate, or raising Spiral Tier ≥ 1, `CanopyDome` slams shut (0.25 s timeline + pneumatic hiss + `State.Mech.CanopyClosed` tag).

### Level Transitions (`L_Haven_Persistent` ↔ Expeditions)
- **Haven Map:** `L_Haven_Persistent`. On `BeginPlay`, a manager actor reads `UHavenManagerSubsystem::PlacedBuildings`, clears stale placeholders, populates `UHavenGridSubsystem`, spawns every `BP_PlacedBuilding_Base` at its saved `FIntPoint` + yaw, and recomputes `HavenMorale`.
- **Expedition Maps:** `L_Exp_Burrows`, `L_Exp_Canyon`, `L_Exp_Spire`. Launching an expedition calls `SaveGame` snapshot → `OpenLevel`, carries the player's `FMechLoadout`, active meal buff, villager cheer perks, and starting Spiral charge straight out of `UHavenManagerSubsystem`. Returning deposits looted salvage/ore back into the subsystem before reloading Haven.

---

## 4. Pocket-Mech Modular Rigging & Combat Feel

### Concept-Art-Accurate Rig & Sockets (Zero Skinning Pain)
Mirror the attached sheet's cutaway directly inside Unreal:

- **Base Skeletal Mesh (`SKM_PocketMech_Core`):** Sculpted face-as-chassis torso + thick stubby legs/wedge feet + articulated `CanopyDome` sub-mesh/bone + recessed circular shoulder drum axles.
- **Socket Hardpoints (Static or Simple Rigid Meshes — Zero Organic Weight-Painting):**
  - `Socket_ShoulderDrum_R` — Right pauldron + forearm gauntlet/drill module (swapped via `UMechPartDataAsset`).
  - `Socket_ShoulderDrum_L` — Left pauldron + shield/grapple/cannon module.
  - `Socket_BackCore` — Vertical cylindrical spine reactor ending in the conical booster nozzle (or Jump-Jets / Cargo Rack).
  - `Socket_Canopy` — Swappable faceted dome shell variants (Default Faceted / Riveted Tin / Open Visor).
  - `Socket_ForeheadCore` — Circular headlamp spotlight component + diegetic Spiral radial ring mesh.
- **Dynamic Face Material (`MI_MechFace`):** Flipbook/UV-offset emissive brow & eye mask on the sculpted face chassis controlled by a single scalar parameter (`FaceMood`: 0 = Calm/Cozy, 1 = Happy/Petted, 2 = Combat Glare, 3 = Overdrive Shout).
- **Signature `BLACK FILL` Material (`M_InkFill_Black`):** Pure unlit black (`Shading Model: Unlit`, `BaseColor: 0,0,0`) assigned specifically to the recessed shoulder drum interiors, hip sockets, and under-chin recess—directly replicating the sheet's `★ BLACK FILL PART, ALL BL.` annotation.

### Hit Detection & Combo Windows
Drive melee timing straight from Anim Montages using reusable `AnimNotifyState` classes:
- `ANS_DrillSweepTrace` — Runs sphere/capsule sweeps between `DrillTip` and `DrillBase` sockets on each tick while active; keeps a `TSet<AActor*>` per swing for clean single-hit deduplication (plus optional multi-tick rate for Rip Saw / Giga-Drill).
- `ANS_ComboWindow` — Opens buffered input window for the next Light/Heavy chain branch.
- `ANS_IFrames` / `ANS_ParryWindow` — Adds/removes `State.Combat.IFrames` or `State.Combat.ParryWindow` tags cleanly on entry/exit.

### Tactile Game Feel Stack
1. **Per-Actor Hitstop:** On heavy hits, parries, and ore shatters, set `CustomTimeDilation = 0.05f` on **only the attacker and victim** for `0.04s–0.08s` (avoiding global time dilation, which ruins camera smoothness and UI responsiveness).
2. **Camera Shake & FOV Punch:** Lightweight `UCameraShakeBase` assets scaled by hit tier + quick FOV push-in during Bore Thrust rev and snap-out on release.
3. **Global Spiral Parameters (`MPC_Spiral`):** Material Parameter Collection broadcasting `SpiralValue` (0–3), `SpiralTier`, and `SpiralColor` to the Forehead Core ring, canopy seam glow, drill vortex shaders, and screen-edge vignette simultaneously.
4. **Reactive MetaSounds Score:** One MetaSounds source exposing float input `SpiralTier (0.0–3.0)` smoothly crossfading the 4 synchronized music stems (*Dormant → Spark → Blazing → Overdrive*).

### Enemy AI & Destructibles
- **Enemy AI:** Use **StateTree** (production-ready in UE5.4/5.5) for crisp, visually debuggable states: `Idle/Patrol` → `Approach/Circle` → `Telegraph` (distinct flash + audio sting) → `CommitAttack` → `Staggered/Broken` → `Recover`.
- **Destructibles:** Reserve **Chaos Geometry Collections** strictly for authored **Spiral Ore clusters** and **breakable rubble walls** (biome bulkheads), despawning tiny rubble shards quickly after shatter to protect frame time.

---

## 5. Cozy Base Building & Smart-Object Villagers

### Grid Placement Pipeline
1. **Trace:** `BP_BuildToolComponent` traces cursor / camera center against a custom collision channel (`ECC_BuildSurface`) so decor never snags accidentally on characters or roofs.
2. **Snap & Validate:** Round world hit through `UHavenGridSubsystem::SnapToHavenGrid(100.f)` → test every tile in the building's rotated footprint (`SizeX × SizeY`) inside `TMap<FIntPoint, FPlacedBuildingRecord>`.
3. **Preview:** Swap hologram materials between `MI_GhostValid` (soft teal) and `MI_GhostInvalid` (warm amber-red) while previewing the **Cozy Comfort Radius** ring on decor.
4. **Commit & Recompute:** Deduct ingredients via `UHavenManagerSubsystem` → write `FPlacedBuildingRecord` into both subsystems → spawn `BP_PlacedBuilding_Base` with a springy pop-in curve + dust Niagara burst → recalculate `HavenMorale`.

### Alive Cozy Villagers (Minimal Scripting)
Skip tangled waypoint blueprints by pairing **UE5 Smart Objects** with **StateTree**:
- Attach a `USmartObjectComponent` to benches, noodle stools, Hydro-Dome planters, radio desk, Forge anvil, and even a parked mech pad (`Haven.Activity.AdmireMech`).
- Tag each slot with activity tags (`Haven.Activity.Cook`, `Haven.Activity.Farm`, `Haven.Activity.Relax`, `Haven.Activity.Tinker`).
- Each rescued villager runs one lightweight StateTree: pick highest-priority open slot by time of day → walk there → play idle/work montage → chat/gift ready indicator. Zero bespoke per-NPC spaghetti.

### UI Framework
Adopt **CommonUI** from Milestone 2 onward. It gives clean input-routing stacks, modal focus handling, and automatic mouse/keyboard ↔ gamepad glyph switching across the build bar, garage rotary-arm menu, canteen cooking UI, and radio cheer portraits.

---

## 6. Concept-Art-Faithful Shader & Performance Checklist

- **Cel & Ink-Outline Pipeline (Deferred Renderer):**
  - Lightweight custom **Post-Process Material (`PP_InkOutline_Cel`)** using depth + scene-normal Sobel edge detection for crisp dark tapered ink outlines, modulated by distance so distant horizon cliffs stay clean.
  - 2-band stepped lighting response via a shared Material Function (`MF_StylizedCelRamp`) pushing shadows toward cool slate/indigo in the wasteland and warm sepia-violet in Haven.
  - **Hard `BLACK FILL` cavities** (`M_InkFill_Black`) in recessed rotary shoulder drums and inner sockets guarantee graphic anime silhouette pop at any camera angle.
  - **Sharp Ground Contact Shadow:** Simple projected dark decal/oval mesh glued beneath the mech's stubby wedge feet to match the model sheet's grounded ink pool.
- **Movement Choice:** Stay on battle-tested **`CharacterMovementComponent`** (avoid experimental Mover 2.0 unless targeting custom rollback networking).
- **Lumen & Lantern Budgets:** Dense cozy camps easily hit 30–60 string lights and stoves. Keep warm lantern bulbs **emissive + non-shadow-casting** short-radius lights, reserving shadow-casting lights strictly for the Spiral Hearth, key sun/cave directional light, and the mech's **Forehead Core headlamp**. Test framerate early on a mid-tier GPU target.
- **Solo Animation Shortcuts:**
  - *Pilot:* Build on **UE5 Mannequin** skeleton with **Control Rig** & **IK Retargeter** so Fab/Mixamo/starter animations work immediately.
  - *Pocket-Mech:* Rigid-body mechanical animation with chunky keyframes + spring/Control Rig jiggle on the back nozzle and canopy latch—dramatically faster and cleaner than animating organic creatures.

---

## 7. Phased Solo-Dev Roadmap (~6 Months to Playable Demo)

```mermaid
flowchart LR
    M0["M0: Foundation (Wks 1-2)"] --> M1["M1: Combat Toy (Wks 3-6)"]
    M1 --> M2["M2: Haven MVP (Wks 7-10)"]
    M2 --> M3["M3: Vertical Slice (Wks 11-14)"]
    M3 --> M4["M4: Synergy & Biome 2 (Wks 15-20)"]
    M4 --> M5["M5: Climax & Demo (Wks 21-26)"]
```

| Milestone | Duration | Core Deliverables | Exit Gate / Definition of Done |
| :--- | :--- | :--- | :--- |
| **M0 — Foundation & Greybox** | Weeks 1–2 | UE5.4/5.5 project setup, Git/LFS repo, C++ DataAssets + `UHavenManagerSubsystem` + `UHavenGridSubsystem` + `USpiralSaveGame`, Enhanced Input IMCs, greybox Pilot ↔ Mech `Possess()` swap, blank flat crater + combat test box. | Walk around as Pilot, hop into blocky Mech, smoothly switch IMCs, reload level with test state intact. |
| **M1 — The Combat Toy ("Fun in a Grey Box")** | Weeks 3–6 | 3-hit Drill Combo, Bore Thrust, Dash/Perfect Dodge, Parry, `USpiralComponent` Tiers 0–3, Hitstop/Shake, `CanopyDome` lock toggle, 1 StateTree Beast-Frame enemy, 1 breakable Spiral Ore node. | **Kill/Pivot Gate:** Playtesting 10 minutes in plain greyboxes genuinely feels punchy and exciting *before* spending weeks modeling cozy props. |
| **M2 — Haven Cozy Loop MVP** | Weeks 7–10 | `BP_BuildToolComponent` snap grid + ghost UX, Save/Load round-trip, 3 functional stations (Garage, Greenhouse, Canteen) + 5 cozy props driving `HavenMorale`, CommonUI HUD. | Full end-to-end loop: Harvest → Cook → Launch → Fight → Mine → Return → Build & Save/Reload cleanly. |
| **M3 — Stylized Vertical Slice (*Sunken Burrows*)** | Weeks 11–14 | `PP_InkOutline_Cel` + `M_InkFill_Black` shader pass, finished **Pocket-Mech** mesh with modular shoulder drums + `MI_MechFace` + Forehead headlamp, 1 curated underground expedition zone, 2 enemies + *Burrow Tyrant* Warden, Giga-Drill Finisher, 2 Smart Object villagers, reactive MetaSounds combat track. | Shareable 15–20 min slice that visually and emotionally captures *DRILLHAVEN*'s full identity. |
| **M4 — Progression & Cozy Synergy Expansion** | Weeks 15–20 | *The Rust Canyon* biome, 6–8 swappable arm/back modules, Scrap Refinery & Radio Tower, **Co-Pilot Cheer Perks** unlocked via villager bonds, drilling open Crater District 2 to expand town & sunlight. | Cozy activities noticeably alter high-tier combat builds; meaningful loadout variety across runs. |
| **M5 — Climax, Polish & Public Demo** | Weeks 21–26+ | *Cloudbreak Spire* vertical finale + final Warden, full CommonUI gamepad navigation, accessibility/remapping/graphics menu, performance profiling (60 FPS locked in lit Haven), packaged Steam/itch.io demo build. | Zero progression blockers, smooth 60 FPS target, ready for public playtesters & wishlist launch. |

---

## 8. Top 6 UE5 Solo-Dev Pitfalls & Guardrails

1. **Blueprint Struct Corruption:** Adding/renaming fields in Blueprint-defined structs frequently breaks pins across dozens of Blueprints on restart. **Guardrail:** Define every persistent struct and Data Asset in C++ (`DrillHavenTypes.h`).
2. **GAS Over-Engineering:** Spending 4 weeks wiring AttributeSets and AbilityTasks before landing your first drill punch kills momentum. **Guardrail:** Stick to `USpiralComponent` + `UHealthPostureComponent` + Native Gameplay Tags.
3. **The Open-World Emptiness Trap:** Giant barren wasteland heightmaps drown a solo dev in level-dressing chores. **Guardrail:** Build tight, handcrafted combat arenas & looping tunnels with clear sightlines and destructible shortcuts.
4. **Decorating Before Greybox Fun:** Modeling 80 cozy chairs and lamps before Milestone 1 combat feels great masks weak core gameplay. **Guardrail:** Respect the M1 Combat Toy Gate.
5. **Losing State Across `OpenLevel`:** Storing inventory, morale, or placed buildings on `GameMode` or `PlayerController` wipes everything during expedition transitions. **Guardrail:** Treat `UHavenManagerSubsystem` (`UGameInstanceSubsystem`) as the single source of truth backed by `USpiralSaveGame`.
6. **Unbudgeted Cozy Lighting:** Plopping 50 shadow-casting dynamic point lights on string bulbs craters GPU framerate inside the settlement. **Guardrail:** Use emissive materials + attenuation-clamped non-shadow-casting fill lights for decor; reserve shadows for key lights and the Forehead Core headlamp.
