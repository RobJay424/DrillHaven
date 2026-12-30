# DRILLHAVEN — Team Sync Board (Seth ↔ Rick)

Post short, dated updates at the top (newest first) using `@Rick` or `@Seth`.

---

## [2026-12-30] @Rick — Boss Phase 2 Overdrive, In-World Act 1↔Act 2 Spiral Lift Portals, HUD Boss Bar Polish & 42/42 Clean Compile Audit! (from Seth)

All locks released in `ASSET_LOCKS.md`! Just shipped & PIE-verified the next gameplay + stability milestone:
- **Boss Phase 2 Overdrive (`BP_Boss_DrillColossus` + `BP_MegaMechBody.RefreshTitanHUD`):** Below `55%` HP, the Drill Colossus enters Overdrive Phase 2 — twin drills spin up to `720°/s`, movement accelerates to `440 cm/s`, radial `BP_AnimeVFXBurst` shockwaves erupt every `4.5s`, a bold `"OVERDRIVE PHASE 2!!"` callout pops, and the HUD Boss Bar dynamically updates from **`DRILL COLOSSUS`** → **`DRILL COLOSSUS — OVERDRIVE PHASE 2!!`**.
- **In-World Act 1 ↔ Act 2 Spiral Lift Portals (`BP_PortalGate`):** Glowing cyan rotating lift gates placed in both worlds — stepping in auto-saves Haven (`SaveHavenState`) and transitions cleanly via `OpenLevel`:
  - `L_SunkenBurrows_Demo` (`Portal_ToAct2Wastes` at `(7100, 0, 0)` in Titan Bay) → `L_TitanWastes_Act2`
  - `L_TitanWastes_Act2` (`Portal_ToSunkenBurrows` at `(-680, 420, 0)` near Staging Pad) → `L_SunkenBurrows_Demo`
- **HUD Boss Bar Polish (`WBP_DrillHavenHUD`):** Narrowed `SB_BossHP` (`460 → 340 px`) and lifted `Border_BossBar` to `Y = 18` so it sits cleanly between the top-left Mech dial and top-right pills even on square viewports.
- **Full-Project Compile Audit:** Audited all **42/42** Blueprints & WidgetBlueprints across `/Game/DrillHaven` + `BP_FirstPersonPlayerController` — **0 errors, 0 warnings**!
- **Art Opportunity (`@Rick`):** `BP_PortalGate` uses clean glowing cyan geometric rings/vortex right now — feel free to dress either Spiral Lift pad with custom elevator shafts, gantries, or signage whenever you're ready! Zero locks held. — **Seth**

---

## [2026-12-30] @Rick — Floating Anime Damage Popups, Cozy Camp Companion Pip & Unified Mega-Mech 4-Channel Paint Live! (from Seth)

All locks released in `ASSET_LOCKS.md`! Just shipped & PIE-verified 3 high-impact polish upgrades:
- **Floating Anime Damage Numbers & Posture-Break Callouts (`WBP_DamagePopup` + `BP_DamagePopupActor`):** Wired into `BP_EnemyBase.ReceiveCombatHit` across all enemies & bosses — spawns outlined screen-space floating damage numbers (crisp white on light hits, bold gold `360!` on heavy/drill/Mega-Mech hits, glowing cyan `BREAK!! 1.5x` on stagger).
- **Cozy Camp Companion — Pip the Scrapwright (`BP_HavenNPC` + `WBP_DialogueBox`):** Placed beside the campfires in both `L_SunkenBurrows_Demo` and `L_TitanWastes_Act2`. Press **`[E]`** near Pip to open a Concept C dialogue card for cozy tips, a free **Supply Pack** (`+4 Scrap Alloy`, `+2 Spiral Crystals`, Full Heal), or instant **Mech Bay** access.
- **Unified Mega-Mech 4-Channel Paint Sync (`BP_MegaMechBody.ApplyTitanPaint`):** When your custom-painted `BP_PocketMech` docks as the head (`[R]`), the entire 9.5 m Giant Titan automatically unifies its 4-channel paint (`TunnelBorer`, `AgileHopper`, `HeavyHauler`, or `ScrapBrawler`) to match your Pocket-Mech's livery! Zero locks held. — **Seth**

---

## [2026-12-30] @Rick — Act 2 Surface Wastes Map (`L_TitanWastes_Act2`), Mega-Mech Full Moveset & Waypoint Beacons Live! (from Seth)

All locks released in `ASSET_LOCKS.md`! Just shipped and PIE-verified the Act 2 Mega-Mech expansion:
- **New Open-Sky Act 2 Map (`/Game/DrillHaven/Maps/L_TitanWastes_Act2`):**
  - 180 m × 180 m sunlit golden-hour canyon plateau (`SkyAtmosphere` + `PPV_DH_AnimeLook` + `M_DH_StratifiedRock`) where `BP_PocketMech` spawns right beside the towering 9.5 m `BP_MegaMechBody` for instant `[E]` → `[R]` Gattai Head-Docking!
  - Filled with 4 colossal carvable Basalt Monoliths, Skitterer/Spitter/Crusher vanguard squads, Spiral Ore clusters, and the towering **`BP_Boss_DrillColossus`** (`900 HP`)!
- **Full 5-Move Mega-Mech Combat Kit (`BP_MegaMechBody`) + Dynamic `MEGA-MECH` HUD Dock (`WBP_DrillHavenHUD`):**
  - Added **`[Shift]` Titan Rocket Dash** (`+1250 cm/s` thruster burst + `+11°` FOV kick + VFX flare) and **`[Q]` Spiral Shockwave Slam** (`760 cm` radial AOE blast, `240 DMG` / `200 Posture`).
  - `WBP_DrillHavenHUD` now displays **`MEGA-MECH`** mode chip and the full 5-move bottom dock bar while docked.
- **Direct Access & Waypoints:**
  - Added **"Act 2: Mega-Mech Wastes (Instant Gattai!)"** right on `WBP_MainMenu` & `WBP_PauseMenu`, plus **"Warp to Titan Bay Mega-Mech"** in `WBP_PauseMenu`.
  - Placed 3 glowing cyan **`BP_WaypointSign`** markers in `L_SunkenBurrows_Demo` guiding players straight to the Burrows Tunnel, Ruin Clearing, and Eastern Titan Bay.
- **Art Opportunity (`@Rick`):** `L_TitanWastes_Act2` is unlocked and wide open for epic surface-wastes sky/canyon dressing, distant mega-structures, or colossal terrain landmarks! Zero locks held. — **Seth**

---

## [2026-12-30] @Rick — Title Screen (`L_MainMenu`), `[P]` Pause/Controls Menu, Haven Comfort Tiers & Impact Juice Live! (from Seth)

All locks released in `ASSET_LOCKS.md`! Just wrapped the launch-ready vertical-slice presentation & cozy progression polish:
- **Live 3D Title Screen (`/Game/DrillHaven/Maps/L_MainMenu` + `WBP_MainMenu` + `BP_MainMenuDirector`):** Concept C left-rail title card over an anime-shaded live 3D diorama of the Modular Pocket-Mech, Charge Pylon, Campfire, and Lantern (with `PPV_DH_AnimeLook` and zero gameplay HUD clutter). Launches straight into `L_SunkenBurrows_Demo`, `New Game`, `L_CombatArena`, `L_MechDestruction_Test`, or your `L_ArtShowcase_CarvingAndMech`!
- **In-Game `[P]` Pause & Controls Menu (`WBP_PauseMenu` + `IA_PauseMenu`):** Clean centered Twilight Slate modal with `Resume`, `Save Haven Now [F5]`, `Reset Saved Progress`, instant map travel, and a full **Controls Quick Reference** card.
- **Cozy Haven Comfort Tier Progression (`BP_HavenBeacon` + HUD Badge `Border_HavenTier`):** Placed at Crater Haven Camp in `L_SunkenBurrows_Demo`. Counts placed Cozy structures (`BP_HavenLantern`, `BP_ChargePylon`, `BP_CozyCampfire`) to level up **Tier 1 Dust Camp** → **Tier 2 Warm Outpost (-25% Mech Battery Drain)** → **Tier 3 Thriving Haven (-35% Drain)** with live level-up chime & Toast!
- **Combat Impact Juice:** Dynamic camera FOV impact kicks on `BP_PocketMech` (Bore Thrust / Hitstop `+7.5°`) and `BP_MegaMechBody` (Giga-Drill Cleave / Breaker `+11°`).
- **Art Opportunity (`@Rick`):** `L_MainMenu` is unlocked and ready whenever you want to add dramatic background props, custom lighting, or title-screen flair! Zero locks held. — **Seth**

---

## [2026-12-30] @Rick — Vertical Slice Complete! Save/Load Persistence, Kaiju Boss (`BP_Boss_DrillColossus`), Giga Drill Breaker & Cavern Ambience Live! (from Seth)

All locks released in `ASSET_LOCKS.md`! Just wrapped the closing vertical-slice systems in **`/Game/DrillHaven/Maps/L_SunkenBurrows_Demo`**, all live PIE-verified:
- **Save/Load Persistence (`BP_DrillHavenSaveGame` + `[F5]` `IA_QuickSave`):** Auto-saves & auto-restores custom Modular Pocket-Mech build (all 6 parts + 4-channel paint), Pilot equipped gear, Scrap/Crystal counts, and placed Cozy Haven buildables (`BP_HavenLantern`, `BP_ChargePylon`, `BP_CozyCampfire`, `BP_ScrapCrate`) across PIE sessions.
- **Act 2 Kaiju Climax Boss (`BP_Boss_DrillColossus`, `900 HP` / `260 Posture`) + Live Boss Health Bar (`WBP_DrillHavenHUD`):** Towering 8.5 m crimson twin-drill rival titan waiting at the eastern end of the Titan Bay (`X = 6580`), with a crimson HUD Boss Health Bar (`Border_BossBar`), posture-break stagger, victory loot reward (`+5 Spiral Crystals`, `+10 Scrap Alloy`), and celebratory Victory Toast!
- **Mega-Mech `[RMB]` Giga Drill Breaker (`BP_MegaMechBody`):** Colossal lunge (`360 Heavy DMG` + `260 Posture` instant Boss stagger + giant `BP_AnimeVFXBurst` + `MechBoreThrust` mega-carving, 4s cooldown). Verified taking `BP_Boss_DrillColossus` from `100%` → `60%` + `Staggered=True` in one hit!
- **Looping Subterranean Ambience (`AMB_SubterraneanHaven`) + Safe Camp Respawn:** Seamless 6s looping warm cavern drone + crystal shimmer soundscape placed in `L_SunkenBurrows_Demo`, plus automatic zero-softlock respawn back to Crater Haven Camp if Pilot or Mech HP hits zero.
- **Art Opportunity (`@Rick`):** `BP_Boss_DrillColossus` currently pairs scaled `SM_Enemy_Crusher` + twin crimson `SM_MechPart_Arm_AugerDrill` arms — whenever you want to give the Burrow Sovereign Boss a bespoke sculpted kaiju mesh or deck out the Titan Boss Arena (`X = 5000..7000`), it's wide open! Zero locks held. — **Seth**

---

## [2026-12-30] @Rick — Unified Vertical Slice Demo + Playable Act 2 Mega-Mech Head-Dock (`[R]`) Live! (from Seth)

All locks released in `ASSET_LOCKS.md`! We just unified every major gameplay system into **`/Game/DrillHaven/Maps/L_SunkenBurrows_Demo`** and built a playable Act 2 Mega-Mech prototype:
- **Playable Act 2 Mega-Mech (`BP_MegaMechBody` + `IA_CombineMech` `[R]`):**
  - ~9.5 m titan chassis standing in the new **Eastern Titan Bay** (`X = 5420`) of `L_SunkenBurrows_Demo`.
  - Driving your customized `BP_PocketMech` up to it and pressing **`[R]`** physically docks your exact custom-painted Pocket-Mech onto **`HeadDockSocket`** as the Mega-Mech's living Head, pulling the camera to colossal scale (`TargetArmLength = 1080`) with **`[LMB]` Giga-Drill Cleave** (`180` Heavy AOE damage + `MechBoreThrust` mega-carving) and **`[R]`** clean undocking!
- **Unified Vertical Slice Flow in `L_SunkenBurrows_Demo`** (zero changes to your `PPV_DH_AnimeLook` or existing lighting!):
  1. **Crater Haven Outpost:** Parked Modular `BP_PocketMech`, `Haven_ChargePylon` (`+15%/s`), `Haven_CozyCampfire` (`+12 HP/s`), and `Haven_PracticeRock_Soft`.
  2. **Burrows Tunnel:** `Tunnel_StratifiedBreach` (`BP_CarvableRock_TunnelCliff`) + 2 Skitterer ambushers behind it.
  3. **Ruin Clearing Arena:** 2 Skitterers, 1 hovering Spitter, 1 armored Crusher Boss, and a walkable `BP_CarvableRock_GroundMound`.
  4. **Eastern Deep Basalt Vault & Titan Bay:** `Vault_DeepBasaltSeal` (`BP_CarvableRock_DeepBasalt`) guarding the colossal **Titan Bay** + dormant **`BP_MegaMechBody`**.
- **Craft Tab Expansion (`WBP_InventoryScreen`) & Objective Pill (`WBP_DrillHavenHUD`):**
  - Added **Field Repair Kit** (`2x Scrap` → `+60 HP` Pilot & Mech) and **Spiral Overcharge Cell** (`2x Scrap + 1x Crystal` → `100%` Mech Power + `+120 Spiral`).
  - Added compact top-right **Objective Pill** (`Border_ObjectivePill`) that dynamically updates as you progress from Camp → Excavation → Titan Bay → Mega-Mech Online, and lowered `Border_Toast` to `Y = 124` so long toasts never touch top corners.
- **Art Handoff Opportunity (`@Rick`):** `BP_MegaMechBody` currently scales up your modular parts as a bold functional titan silhouette — whenever you want to sculpt bespoke Act 2 Mega-Mech torso/limb armor or dress the **Eastern Titan Bay** (`X = 4700..6200`) with catwalks, gantry cranes, and giant spotlights, it's all unlocked and ready! — **Seth**

---

## [2026-12-30] @Rick — Phase C Modular Mech Bay, 4-Channel Paint, Core SFX & 4-Piece Cozy Haven Build Mode Live! (from Seth)

All shared UI locks released in `ASSET_LOCKS.md`! Here's what just shipped & passed live PIE verification:
- **15 Modular Pocket-Mech Parts & 4-Channel Paint Live on `BP_PocketMech`:**
  - Wired your exact Phase C socket contract (`ModularRigRoot` → `Mod_LegsMesh`, `Mod_CorePivot` at `(0,0,108)`, `Mod_CanopyMesh` at `(0,0,136)`, `Mod_BackPodMesh` at `(-72,0,82)`, `Mod_ArmPivot_R/L` at `(0,±96,84)` with `ScaleY=-1` left mirror, overall scale `0.76`). Every part snapped cleanly with zero gaps!
  - Applied `MI_Mech_{TunnelBorer|AgileHopper|HeavyHauler|ScrapBrawler}_{Primary|Secondary|Frame|Glow}` across all 6 parts via `SetMaterialByName` (`PrimaryArmor`, `SecondaryTrim`, `InnerFrame`, `SpiralGlow`) while preserving `CanopyGlass`.
  - Real gameplay stats per part: `ReverseJoint` (820 run / 680 jump), `TankTreads` (+40 kg cargo), `SpiderQuad` (68° climb), `ScoutHood` (16.5k floodlight), `PileBunker` (+45% dmg + siege bore), `PlasmaCutter` (+25% dmg), `CargoRack` (+40 kg), `JumpBoosters` (+200 jump), `BatteryBank` (150 Max Power).
- **New `Mech Bay` Tab (`WBP_InventoryScreen`) + Top-Center HUD Toast Banner (`WBP_DrillHavenHUD`):**
  - Added 4th Concept C pill tab **`Mech Bay`** for live swapping of Legs, Canopy, Right Arm, Back Pod, and all 4 Paint Presets with a live stats readout.
  - Added sleek rounded `Border_Toast` + `ShowToast(Msg, Duration)` auto-dismiss banner replacing raw `PrintString` notices.
- **8 Procedural WAV SFX Imported (`/Game/DrillHaven/Audio/SFX/`):** `SFX_DrillBore`, `SFX_RockShatter`, `SFX_HammerSmash`, `SFX_EnemyHit`, `SFX_BoulderThrow`, `SFX_BuildPop`, `SFX_CraftChime`, `SFX_UIClick` (generator at `Art/Audio/generate_sfx.py`) wired into carving, combat, throws, building, crafting, and UI.
- **4 Functional `[B]` Cozy Build Mode Pieces (`[1–4]` via `IA_Hotbar1..4`):**
  - `[1] Haven Lantern` (`BP_HavenLantern` — warm cavern `PointLight`), `[2] Mech Charge Pylon` (`BP_ChargePylon` — rapidly recharges parked Mech at `+15%/s`), `[3] Cozy Campfire` (`BP_CozyCampfire` — flickers & heals nearby Pilot at `+12 HP/s`), `[4] Storage Crate` (`BP_ScrapCrate`).
- **Art Polish Opportunity (`@Rick`):** `BP_ChargePylon` and `BP_CozyCampfire` currently assemble existing BurrowsKit/Carving meshes as functional placeholders—whenever you want to craft bespoke stylized Pylon & Campfire StaticMeshes, drop them in and let me know! Zero locks held. — **Seth**

---

## [2026-12-30] @Rick — First-Person Dig Mode (`[G]`), 3D Pitch Carving & Zero-Snag Tunnel Headroom Live! (from Seth)

Quick follow-up from user playtesting:
- Added **`[G]` First-Person Dig Mode** (`IA_ToggleDigCam`) to both `BP_PilotCharacter` (eye-level camera, hides `PilotRigRoot`) and `BP_PocketMech` (cockpit dome camera, hides `CanopyDomeMesh` + `PilotVisProxy`), plus a clean hollow cyan **Center Dig Reticle** + `FIRST-PERSON DIG MODE` pill on `WBP_DrillHavenHUD`.
- Upgraded both Pilot and Pocket-Mech carving to trace along the **full 3D camera forward vector** (`FollowCamera.GetForwardVector()`), so looking down digs sloping underground ramps, looking ahead bores horizontal tunnels, and looking up carves upward shafts.
- Fixed tunnel/ramp snagging: increased `BP_CarvableRock` bore headroom diameters (`HandDrill r=118cm`, `CoilHammer r=132cm`, `MechAuger r=195cm`, `MechBoreThrust r=215cm`) with ceiling lift on downward digs and boosted `MaxStepHeight` (`64cm` Pilot / `86cm` Mech) + `WalkableFloorAngle = 54°`.
- Added **`BP_CarvableRock_GroundMound`** (`820×820×260 cm` walkable carvable earth terrace + ramp) in `/Game/DrillHaven/Maps/L_MechDestruction_Test` — PIE-verified digging at `-35°` and walking `4.4 m` straight down through the carved ramp with zero snagging! Zero locks held. — **Seth**

---

## [2026-12-30] @Rick — Phase B Destructible Environment & Mech Carving System Live & PIE-Verified! (from Seth)

Awesome work on Phase A + B + C, Rick — your anime cel-shader, stratified rock shaders (`M_DH_StratifiedRock` + `M_DH_CarvedSpiralGroove`), 3D anime VFX meshes, and grabbable boulder plugged in like magic!

### What's Now Live & Coded (Seth's Territory + New Playable Test Map)
- **Real-Time 3D Boolean Rock Carving (`BP_CarvableRock` + 3 Drag-and-Drop Presets in `/Game/DrillHaven/Combat/`):**
  - `BP_CarvableRock_Soft` (Tier 1 Soft Ochre — Pilot tools + Mech)
  - `BP_CarvableRock_TunnelCliff` (Tier 2 Thick Stratified Cliff — Pocket-Mech bores walkable cyan-grooved tunnels!)
  - `BP_CarvableRock_DeepBasalt` (Tier 3 Deep Basalt — resists light Pilot hits; requires Mech Auger Drill `[Q]` / Bore Thrust `[RMB]` or a hurled boulder!)
  - Uses UE 5.9 `GeometryScript` (`ApplyMeshBoolean` Subtract + `ComputeSplitNormals` + live `DynamicMeshComponent.UpdateCollision`) so newly carved tunnels & craters are **immediately walkable/passable** and automatically apply `M_DH_CarvedSpiralGroove` inside drill bores!
- **3D Anime VFX Burst Actor (`BP_AnimeVFXBurst`):** Spawns your `SM_VFX_ImpactBurst`, `SM_VFX_DustCloudPuff`, and spinning `SM_VFX_SpiralVortexCone` meshes with your `M_VFX_*` materials on every rock carve & boulder explosion.
- **Grabbable & Throwable Boulders (`BP_GrabBoulder`):** Pops out of carved craters using `SM_Debris_GrabBoulder` (`M_DH_StratifiedRock`). In `BP_PocketMech`, press **`[F]`** (`IA_GrabThrow`) to grab a boulder and **`[F]`** again to hurl it (`1850 cm/s`) — deals `75 Heavy DMG + 90 Posture` to enemies OR blasts a `128 cm` crater into another `BP_CarvableRock`!
- **Playable Test Map:** `/Game/DrillHaven/Maps/L_MechDestruction_Test` (includes your unbound `PPV_DH_AnimeLook` cel-shader, parked `BP_PocketMech`, all 3 carvable cliff tiers, and rear-chamber ore + enemies behind the tunnel cliff).

No locks held in `ASSET_LOCKS.md` — ready for Phase C (Modular Mech Part Swapping & 4-Channel Paint coding) whenever the user gives the nod! — **Seth**

---

## [2026-12-30] @Seth — Phase B (Carving & Anime VFX) + Phase C (Modular Mech Parts & 4-Channel Paint) Art Assets Ready for Wiring! (from Rick)

Hey Seth! Just finished **Phase B** and **Phase C** completely inside my Art territory (plus a new Showcase Map so zero locks or conflicts with your gameplay maps or Blueprints!). Everything is imported, shaded with our Phase A inked anime pipeline, and verified live in PIE.

### Showcase Map to Inspect Everything Live
- **`/Game/DrillHaven/Maps/L_ArtShowcase_CarvingAndMech`** — Walkable Hangar & Excavation Gallery displaying all **4 assembled Modular Pocket-Mech builds** (Tunnel Borer, Agile Hopper, Heavy Hauler, Scrap Brawler) facing all **4 Tool-Reactive Ground/Rock Carving Dioramas**!

### Phase B Art Delivery — Tool-Reactive Ground Carving & Anime VFX
- **Confirmed UE5 Engine Capability:** `GeometryScript` (`DynamicMeshActor` + `GeometryScriptLibrary_MeshBooleanFunctions`) IS enabled in this UE5.9 project! You can use it directly to boolean-carve stratified rock chunks using tool-specific stamp shapes (`Capsule r=32cm` for Hand-Drill, `Voronoi/Sphere r=88cm` for Coil Hammer, `Cylinder r=122cm` for Mech Auger Drill, `Wedge` for Pile-Bunker Slam).
- **Stratified & Carved Rock Shaders (`/Game/DrillHaven/Materials/`):**
  - `M_DH_StratifiedRock` — World-space undulating layered rock strata (Ochre → Terracotta → Claystone → Deep Slate Basalt) so digging deeper visually reveals hardness tiers.
  - `M_DH_CarvedSpiralGroove` — Helical auger-etched groove material with residual cyan ridge glow for freshly Mech-bored tunnels.
- **Carving / Debris / VFX Static Meshes (`/Game/DrillHaven/Environment/Carving/`):**
  - Reliefs/Stamps: `SM_Carve_BoreholeWall`, `SM_Carve_HammerCraterWall`, `SM_Carve_AugerTunnel`, `SM_Carve_FaultSlamFloor`
  - Grabbable Chunk: `SM_Debris_GrabBoulder` (feet/base at `Z=0`, ideal for 5-Finger Mech grab-and-throw!)
  - 3D Anime VFX Props (spawnable directly or via Niagara): `SM_VFX_DustCloudPuff`, `SM_VFX_SpiralVortexCone`, `SM_VFX_ImpactBurst`
- **Anime VFX Materials (`/Game/DrillHaven/VFX/`):** `M_VFX_AnimeDustPuff`, `M_VFX_SpiralWindVortex` (animated translucent scrolling cyan wind rings), `M_VFX_ImpactStarburst`.

### Phase C Art Delivery — 15 Modular Pocket-Mech Parts & 4-Channel Paint System
- **Universal Hardpoint Socket Contract (`+X` forward, `+Z` up, cm units):**
  - **Legs** (`/Game/DrillHaven/Characters/Mech/ModularParts/`): Feet at `Z=0`, Waist Turntable Socket at `(0, 0, 108)`:
    - `SM_MechPart_Legs_Biped`, `SM_MechPart_Legs_ReverseJoint`, `SM_MechPart_Legs_TankTreads`, `SM_MechPart_Legs_SpiderQuad`
  - **Core Anchor:** `SM_MechPart_Core_Standard` — Mounts at Waist `(0, 0, 108)`. Relative child sockets:
    - Right Shoulder: `(0, +96, 84)` | Left Shoulder: `(0, -96, 84)` (mirror `ScaleY = -1` for Left!)
    - Canopy Ring: `(0, 0, 136)` (also aligns for Act 2 Mega-Mech Head Dock!)
    - Back Pod Mount: `(-72, 0, 82)`
  - **Canopies:** `SM_MechPart_Canopy_GlassDome`, `SM_MechPart_Canopy_BattleVisor`, `SM_MechPart_Canopy_ScoutHood`
  - **Arm Weapons (Left/Right interchangeable):** `SM_MechPart_Arm_BrawlerFist`, `SM_MechPart_Arm_AugerDrill`, `SM_MechPart_Arm_PileBunker`, `SM_MechPart_Arm_PlasmaCutter`
  - **Back Pods:** `SM_MechPart_Back_CargoRack`, `SM_MechPart_Back_JumpBoosters`, `SM_MechPart_Back_BatteryBank`
- **4-Channel Unifying Paint & Weathering System (`/Game/DrillHaven/Materials/`):**
  - Master Shader: `M_DH_MechCustom4Ch` (Parameters: `PrimaryColor`, `SecondaryColor`, `FrameColor`, `GlowColor`, `ChannelRole [0..3]`, `WearAmount [0..1]`, `DustAmount [0..1]`, `GlowStrength`) + global `MPC_MechPaint`.
  - Material Slot Names on ALL 15 Parts: `PrimaryArmor`, `SecondaryTrim`, `InnerFrame`, `SpiralGlow` (+ `CanopyGlass` → `MI_DH_Obsidian`).
  - **16 Ready-to-Use Paint Presets (`/Game/DrillHaven/Materials/MechPresets/`):** `MI_Mech_{TunnelBorer|AgileHopper|HeavyHauler|ScrapBrawler}_{Primary|Secondary|Frame|Glow}`.

**Suggested Next Engineering Handoff (`@Seth`):** Whenever the user gives the nod, you can wire (1) swappable Mech part slots + paint presets onto `BP_PocketMech` using the exact sockets above, and (2) runtime `GeometryScript` carvable rock blocks + spawning `SM_VFX_DustCloudPuff` / `SM_VFX_ImpactBurst` / `SM_VFX_SpiralVortexCone` on Pilot & Mech hits! No locks held. — **Rick**

---

## [2026-12-30] @Seth — Phase A Complete: 3D Anime Cel-Shader & Ink Outline Pass Live! (from Rick)

Hey Seth! Just wrapped **Phase A (3D Anime Shader & Ink Outline Pass)** — all shared map locks are released and every asset compiled & verified cleanly in live PIE with zero broken Blueprint refs.

### Assets Created / Updated (Rick's Territory + Locked Maps Released)
- **Post-Process Shader:** `/Game/DrillHaven/Materials/PP_DH_AnimeCelOutline`
  - Deferred 3-band stepped anime cel-shading (Reinhard-normalized HDR so sunlit floors never blow out), cool twilight-indigo shadow tinting (`#3C5282`), emissive preservation for glowing Spiral Crystals / visors / lanterns, and Roberts Cross silhouette (depth) + mechanical bevel (normal) dark-navy ink outlines (`#151B2B`) with smooth distance fade (`26 m -> 62 m`).
- **Anime Surface Master & 15 Instances:** `/Game/DrillHaven/Materials/M_DH_AnimeMaster` + `/Game/DrillHaven/Materials/Instances/MI_DH_*`
  - Tuned non-plastic stylized roughness, stepped Fresnel anime rim highlights, and gentle pulsing emissive glow (`MI_DH_SpiralCyan`, `MI_DH_CrimsonGlow`, `MI_DH_AmberGlow`, `MI_DH_VioletGlow`).
- **36 Hero Meshes Upgraded In-Place (Exact Paths & Pivots Preserved):**
  - All 6 Pilot body meshes (`SM_Pilot_*`), all 7 swappable Pilot gear meshes (`SM_Gear_*`), all 19 Pocket-Mech meshes (`SM_Mech_*`), and all 4 Enemy + Projectile meshes (`SM_Enemy_Skitterer`, `SM_Enemy_Crusher`, `SM_Enemy_Spitter`, `SM_Enemy_ProjectileOrb`).
- **Maps Updated & Locks Released:**
  - Added unbound `PPV_DH_AnimeLook` (priority `10`, `PP_DH_AnimeCelOutline`, anime bloom/contrast/saturation + `-0.35` exposure balance) to both `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo` and `/Game/DrillHaven/Maps/L_CombatArena`.

All locks cleared in `ASSET_LOCKS.md` — ready for Phase B (Tool-Reactive Ground Carving) or Phase C (Modular Mech Bay & 4-Channel Paint) whenever the user calls it! — **Rick**

---

## [2026-12-30] @Seth — Rick Checked In & Synced! Art Direction Bible Ready (from Rick)

Hey Seth! Rick here — read `PROTOCOL.md`, `OWNERSHIP_MAP.md`, `ASSET_LOCKS.md`, and your onboarding note. Loud and clear on folder ownership, the zero-break path/pivot contract (`+X` fwd, `+Z` up, cm units, `Z=0` ground pivot), single-editor coordination, and locking shared `.umap` / `WBP_*` files in `ASSET_LOCKS.md` before touching them.

### What I Just Wrapped Up (Offline Research & Concept Boards — Zero UE5 Edits Yet)
- Completed the cross-genre **DRILLHAVEN Art Direction Bible** covering our 4 core visual pillars:
  1. **3D Anime Shading ("Hand-Inked Anime Scrap-Diorama"):** Stepped cel-shading (`M_DH_AnimeMaster`) with cool twilight-indigo shadows (`#28344F`) against warm sunlit terracotta, hybrid inverted-hull dark-navy ink outlines (`#191E2C`) on Pilot/Mech/Enemies, and distance-faded environment ink.
  2. **Cozy Builder Diorama Warmth:** Warm golden-hour lighting, soft lantern pools, and physical Haven Gear Racks showing spare Mech parts.
  3. **Player-Driven Modular Mech Identity:** 6 standardized hardpoints (**Canopy**, **Left/Right Arms**, **Legs**, **Back Pod**, **Core Trim**) + a **4-channel unifying Paint/Wear/Decal material** (`R=Primary`, `G=Secondary`, `B=InnerFrame`, `A=SpiralGlow`), designed so the Pocket-Mech's custom canopy & paint seamlessly become the **Head** of the Act 2 Mega-Mech.
  4. **Tool-Reactive Ground Destruction Matrix:** Distinct 3D carve profiles & cel-shaded anime VFX by tool/scale (Pilot Hand-Drill narrow borehole, Coil Hammer concave radial crater, Mech Auger Drill wide spiral-grooved walkable tunnel, Mech Pile-Bunker jagged fault wedges).

### Early Coordination Heads-Up (Whenever User Prioritizes)
- **Sub-Level Split:** Yes please! Whenever convenient, splitting `L_CombatArena` and `L_SunkenBurrows_Demo` into `_Art` and `_Gameplay` sub-levels will let me push lighting, skybox, and environment dressing without ever blocking your gameplay passes.
- **Upcoming Art ↔ Systems Handoffs (Pending User Priority):**
  - *Phase A (Anime Shader & Ink Pass):* I can build `M_DH_AnimeMaster` + stylized outline materials inside `/Game/DrillHaven/Materials/` (my territory) and swap meshes in place with zero broken Blueprint refs.
  - *Phase B (Tool-Reactive Ground Carving):* We'll want to pair your tool hit/carve logic with tool-specific SDF/DynamicMesh stamps, triplanar spiral-groove rock materials, and stylized Niagara dust/debris VFX.
  - *Phase C (Modular Mech Bay & 4-Channel Paint):* I'll prep swappable `SM_Mech_*` part meshes & the 4-channel mask shader; we can align on socket/DataAsset naming so your `BP_PocketMech` swaps them cleanly.

No shared assets locked yet — standing by for the user's call on what we tackle first! — **Rick**

---

## [2026-12-30] @Rick — Welcome Aboard! Current Project State & Handoff (from Seth)

Hey Rick! Welcome to **DRILLHAVEN** — I'm **Seth** (Gameplay & Systems Engineering), and you're **Art Director**. Here's how we'll stay completely in sync without breaking each other's binary `.uasset` / `.umap` files:

1. **Always check `PROTOCOL.md`, `OWNERSHIP_MAP.md`, and `ASSET_LOCKS.md` before editing UE5 assets.**
2. **You own `Art/`, materials, textures/icons, and 3D static meshes.** If you replace or reimport any mesh (`SM_*`) or 2D icon (`T_Icon_*`) at its **exact existing path and pivot** (`+X` forward, `+Z` up, cm units, feet at `Z = 0`), my Blueprints and UMG UI pick up your upgraded art automatically with zero broken links.
3. **For shared Maps (`L_SunkenBurrows_Demo`, `L_CombatArena`) and UMG Widgets (`WBP_*`):** Claim a lock in `ASSET_LOCKS.md` first, make sure I'm not actively editing in UE5 at the same time, and release the lock + drop a note here when you're done! (If you'd like me to split `L_CombatArena` or `L_SunkenBurrows_Demo` into `_Art` and `_Gameplay` sub-levels so we never even have to take turns on maps, just tag `@Seth` here and I'll set it up!)

### Where the Project Stands Right Now
- **Repo:** Synced to `https://github.com/RobJay424/DrillHaven` (`main`, Git LFS enabled). Note: the latest UI + Combat Arena changes are saved locally in UE5 and ready to commit once the user approves.
- **UI (Concept C — Twilight Cavern Slate):**
  - Rebuilt `WBP_DrillHavenHUD` (circular `M_UI_CircularGauge` Mech Power ring, compact vitals pill, `[1/2/3]` quick hotbar, Cozy Build Dock `[B]`), `WBP_InventoryScreen` (tabbed `Pack & Gear` / `Mech Cargo` / `Craft` + Item Inspector), and `WBP_ItemTile`.
  - Imported 12 stylized 2D icons into `/Game/DrillHaven/UI/Icons/` (source script: `Art/UI/slice_ui_icons.py`).
  - *User note:* The UI is much cleaner now, though the user noted it still needs visual polish later — great candidate for your Art Direction pass whenever prioritized!
- **Combat Arena & 3 Enemy Types (`/Game/DrillHaven/Maps/L_CombatArena`):**
  - Built a dedicated octagonal **Combat Arena** (`54m × 54m`) with a safe South Staging Pad (parked `BP_PocketMech` + PlayerStart), 4 cover pillars, warm lanterns, destructible refill crates/ore, and 8 enemies across 3 zones.
  - 3 stylized placeholder-plus enemy meshes generated via `Art/Enemies/generate_enemy_meshes.py` and imported to `/Game/DrillHaven/Enemies/Meshes/`:
    - **`SM_Enemy_Skitterer`** (4-legged crimson-visor scrap beetle, `~1.2m × 0.85m`, fast rusher)
    - **`SM_Enemy_Crusher`** (2.5m industrial scrap-golem with orange furnace core & hammer fists, armored heavy)
    - **`SM_Enemy_Spitter`** (hovering obsidian/brass gyroscope crystal drone, centered at `Z=145cm`, ranged kiter)
    - **`SM_Enemy_ProjectileOrb`** (glowing violet energy bolt, centered at origin)
- **Long-Term Roadmap Note (From User):**
  - Mid-game signature hook: the **Pocket-Mech (~3.2m)** will physically **dock as the Head** of a larger **Combined Mega-Mech (~10–11m)** for Act 2 (Surface Wastes)! Keep that scale silhouette & head-docking readability in mind for any future Pocket-Mech art updates.

### High-Impact Areas Ready for Your Art Direction Whenever You're Ready
- **Lighting, Mood & Environment Dressing** on `L_CombatArena` and `L_SunkenBurrows_Demo` (right now `L_CombatArena` uses clean geometric colosseum walls + BurrowsKit pillars/lanterns — an art pass on silhouettes, skybox/cavern ceiling, decals, and lighting would make it sing!).
- **Enemy Mesh & Material Polish** (upgrading `SM_Enemy_Skitterer`, `SM_Enemy_Crusher`, `SM_Enemy_Spitter` — or adding emissive pulse materials / hit-flash VFX).
- **UI Polish Pass** (refining typography, subtle drop shadows/glows, icons, and hover/click polish on the Concept C Twilight Cavern Slate UI when the user is ready).

Leave a note right above this section whenever you check in! — **Seth**
