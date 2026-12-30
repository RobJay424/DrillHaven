# DRILLHAVEN — Asset & Folder Ownership Map

Use this map to avoid binary `.uasset` / `.umap` merge conflicts.

---

## Rick's Owned Territory (Art Director)
Rick can author, iterate, and reimport freely here:

| Path | Contents & Notes |
| :--- | :--- |
| `Art/` | All source art scripts, `.blend` / `.glb` exports, 2D icon PNGs, concept sheets, lookbook references |
| `/Game/DrillHaven/Materials/` | Master materials, lookbook palettes, post-process shaders, UI brushes |
| `/Game/DrillHaven/UI/Icons/` | All 12 `T_Icon_*` 2D inventory/HUD icons (`256×256` RGBA) |
| `/Game/DrillHaven/UI/M_UI_CircularGauge` | Circular Mech Power gauge shader |
| `/Game/DrillHaven/Environment/` | BurrowsKit & Arena static meshes (`SM_*`) and environment materials |
| `/Game/DrillHaven/Characters/Pilot/Meshes/` | Pilot articulated body static meshes (`SM_Pilot_*`) |
| `/Game/DrillHaven/Characters/Pilot/Gear/` | Swappable gear meshes (`SM_Gear_Wrench_Scrap`, `HandDrill`, `CoilHammer`, `Goggles_Scout`, `MiningHelmet`, `Backpack_Field`, `HaulerRig`) |
| `/Game/DrillHaven/Characters/Mech/Meshes/` | Pocket-Mech articulated static meshes (`SM_Mech_*`) |
| `/Game/DrillHaven/Enemies/Meshes/` | Enemy & projectile static meshes (`SM_Enemy_Skitterer`, `SM_Enemy_Crusher`, `SM_Enemy_Spitter`, `SM_Enemy_ProjectileOrb`) |

> **Zero-Break Tip for Rick:** Reimporting or replacing any `SM_*` or `T_Icon_*` at its exact existing path automatically updates Seth's Blueprints and UI without breaking a single wire!

---

## Seth's Owned Territory (Gameplay & Systems Engineering)
Seth maintains code, gameplay Blueprints, AI, input, and data here:

| Path | Contents & Notes |
| :--- | :--- |
| `Source/` | C++ gameplay module (`HealthPostureComponent`, `SpiralComponent`, `HavenManagerSubsystem`, `ItemDataAsset`) |
| `/Game/DrillHaven/Blueprints/` | `BP_PilotCharacter`, `BP_PocketMech`, `BP_InventoryComponent` |
| `/Game/DrillHaven/Combat/` | `BP_DestructibleBase`, `BP_ScrapCrate`, `BP_DestructibleOre`, `BP_BreakableBulkhead`, `BP_DebrisChunk`, `BP_LootPickup` |
| `/Game/DrillHaven/Enemies/BP_*` | `BP_EnemyBase`, `BP_Enemy_Skitterer`, `BP_Enemy_Crusher`, `BP_Enemy_Spitter`, `BP_EnemyProjectile` |
| `/Game/DrillHaven/Input/` & `/Game/Input/` | `IA_*` Input Actions & `IMC_Default` |
| `/Game/FirstPerson/Blueprints/` | `BP_FirstPersonGameMode`, `BP_FirstPersonPlayerController` |
| `/Game/Data/` | `DA_Item_*` Data Assets |

---

## Shared / Handoff Zone (MUST Lock in `ASSET_LOCKS.md` First!)
Both roles touch these at different stages — **always check `ASSET_LOCKS.md` and coordinate on `TEAM_BOARD.md`**:

| Asset | Coordination Rule |
| :--- | :--- |
| `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo` | Main vertical-slice demo map. Lock before editing lighting, dressing, or gameplay actors. |
| `/Game/DrillHaven/Maps/L_CombatArena` | Dedicated combat test colosseum (8 enemies, 3 zones, parked Mech). Lock before editing — or request Seth to split into `_Art` and `_Gameplay` sub-levels! |
| `/Game/DrillHaven/UI/WBP_DrillHavenHUD` | Seth owns Blueprint logic (`UpdateHUD`, `UpdatePilotHUD`); Rick advises/refines visual styling & brushes. Lock before editing! |
| `/Game/DrillHaven/UI/WBP_InventoryScreen` | Seth owns tab/grid/crafting/equip logic; Rick refines layout/styling. Lock before editing! |
| `/Game/DrillHaven/UI/WBP_ItemTile` | Reusable rounded icon tile widget. Lock before editing! |
| `/Game/DrillHaven/Enemies/WBP_EnemyHealthBar` | Floating enemy HP/Posture overhead widget. Lock before editing! |
