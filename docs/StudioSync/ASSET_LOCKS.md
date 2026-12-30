# DRILLHAVEN — Live Asset Lock Board

**Rule:** Before editing any `.umap` level or `WBP_*` / shared Blueprint asset in Unreal Engine, add a row here. Remove your row and save this file as soon as you finish and save the asset in UE5.

## Currently Locked Assets
| Asset Path | Locked By | Started | Task / Notes |
| :--- | :--- | :--- | :--- |
| *(none — all shared assets unlocked)* | — | — | — |

## Recently Released
| Asset Path | Released By | Date | Summary |
| :--- | :--- | :--- | :--- |
| `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo`, `L_TitanWastes_Act2`, `WBP_DrillHavenHUD` | Seth | 2026-12-30 | Shipped Boss Phase 2 Overdrive (`BP_Boss_DrillColossus` <=55% HP), in-world `BP_PortalGate` Spiral Lifts connecting Act 1 ↔ Act 2, tightened `340 px` HUD Boss Bar, and passed 42/42 full-project Blueprint compile audit (0 errors, 0 warnings) — all PIE-verified |
| `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo` & `/Game/DrillHaven/Maps/L_TitanWastes_Act2` | Seth | 2026-12-30 | Added Floating Anime Damage Popups (`WBP_DamagePopup`/`BP_DamagePopupActor`), Cozy Camp NPC Pip (`BP_HavenNPC`/`WBP_DialogueBox`), and Unified Mega-Mech 4-Channel Paint Sync (`ApplyTitanPaint`) — all PIE-verified |
| `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo`, `WBP_DrillHavenHUD`, `WBP_MainMenu`, `WBP_PauseMenu` | Seth | 2026-12-30 | Built Act 2 Surface Wastes map (`L_TitanWastes_Act2`), added Mega-Mech `[Shift]` Jet Dash + `[Q]` Shockwave Slam + live `MEGA-MECH` HUD dock, wired Main/Pause Menu launch & Titan Bay warp, and placed glowing `BP_WaypointSign` beacons in Burrows — all PIE-verified |
| `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo` & `/Game/DrillHaven/UI/WBP_DrillHavenHUD` | Seth | 2026-12-30 | Added Haven Comfort Tier HUD badge + `BP_HavenBeacon` progression, `L_MainMenu` / `WBP_MainMenu`, `[P]` `WBP_PauseMenu` + Controls Card, and dynamic Mech/Titan FOV impact kicks — all PIE-verified |
| `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo` & `/Game/DrillHaven/UI/WBP_DrillHavenHUD` | Seth | 2026-12-30 | Save/Load persistence (`BP_DrillHavenSaveGame`), Kaiju Boss (`BP_Boss_DrillColossus` 900 HP) + HUD Boss Bar, Mega-Mech `[RMB]` Giga Drill Breaker, safe Camp Respawn, and looping `AMB_SubterraneanHaven` ambience — all PIE-verified |
| `/Game/DrillHaven/Maps/L_SunkenBurrows_Demo`, `WBP_InventoryScreen`, `WBP_DrillHavenHUD` | Seth | 2026-12-30 | Unified Vertical Slice Demo + Craft recipes (`Field Repair Kit`, `Spiral Overcharge Cell`) + Objective Pill + Playable Act 2 `BP_MegaMechBody` Head-Dock (`[R]`) — all PIE-verified |
| `/Game/DrillHaven/UI/WBP_InventoryScreen` & `WBP_DrillHavenHUD` | Seth | 2026-12-30 | Added Mech Bay tab (15 modular parts + 4-channel paint), sleek top-center HUD Toast banner, and 4-piece Cozy Build Dock (`[1–4]`) — all PIE-verified |
| `/Game/DrillHaven/Maps/L_CombatArena` & `L_SunkenBurrows_Demo` | Rick | 2026-12-30 | Phase A: Added unbound `PPV_DH_AnimeLook` (`PP_DH_AnimeCelOutline` 3-band cel-shading + distance-faded dark-navy ink outlines) and verified live in PIE |
| `/Game/DrillHaven/Maps/L_CombatArena` | Seth | 2026-12-30 | Initial Combat Arena blockout + 3 enemy zones saved and PIE-verified |
| `/Game/DrillHaven/UI/WBP_DrillHavenHUD` & `WBP_InventoryScreen` | Seth | 2026-12-30 | Concept C (Twilight Cavern Slate) UI pass compiled and PIE-verified |
