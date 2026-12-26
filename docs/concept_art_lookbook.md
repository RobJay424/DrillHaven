# DRILLHAVEN — Visual Concept Art Lookbook

> [!NOTE]
> **Purpose:** Visual art bible and Milestone 3 shader reference for *DRILLHAVEN* (third-person pocket-mech action-brawler × cozy scrap-haven settlement builder).  
> **Companion Docs:** [game_design_document.md](./game_design_document.md) · [ue5_architecture_and_roadmap.md](./ue5_architecture_and_roadmap.md)

---

## 1. Inspiration Anchor — *Lagann* Model Sheet Study

All three concept plates are anchored directly to the silhouette grammar, 1:1 human-to-mech scale, open-vs-closed canopy states, modular circular rotary shoulder drums, and pure-black recessed joint fills (`★ BLACK FILL PART, ALL BL.`) established on the production reference sheet.

> *Reference anchor: Lagann production model sheet (kept locally outside this repository).*

| Key Model-Sheet Landmark | Visual Rule Carried Across All 3 Plates |
| :--- | :--- |
| **1:1 Human Height (~1.95 m)** | Mech crown aligns with the standing pilot's head/goggles, keeping porch roofs, workshop bays, and 2-tile (`200 cm`) crater alleys shared between both pawns. |
| **Open Cockpit ↔ Closed Canopy** | Open top rim in Haven/idle scenes vs. closed geometric panel-lined dome locked behind the angular brow band during combat (`State.Mech.CanopyClosed`). |
| **Face-as-Chassis & Forehead Core** | Sculpted brow, nose bridge, jaw hull, emissive eye mask (`MI_MechFace`), and circular recessed **Forehead Core** serving as both headlamp and radial Spiral meter. |
| **Recessed Rotary Shoulder Drums** | Circular torso-side sockets filled solid unlit black (`M_InkFill_Black`), isolating swappable blocky arms without organic shoulder skinning. |

---

## 2. Plate 01 — Sunken Scrap-Haven Crater (Golden Hour)

![DRILLHAVEN — Sunken Scrap-Haven Crater golden-hour establishing concept art](concept_art/haven_crater_sanctuary.png)

**Mood & Readability Goals:**
- **Scrap-to-Sanctuary Contrast:** Sun-bleached rust crater walls open onto a vivid azure sky with billowing cel-shaded cumulus clouds while the valley below glows warmly around the central **Spiral Hearth**.
- **Shared-Scale Coziness:** The ~1.95 m pocket-mech parks right beside the corrugated garage bay and lantern-lit ramen stall—its top **cockpit rim popped open**, shoulder drum interiors flat pure black, and calm teal eyes softly lit—while the pilot sits on a crate eating steaming noodles at eye level.
- **Landmark Composition:** Geodesic salvaged-glass **Hydro-Dome Greenhouse** anchors the midground left-of-center; string lights, hanging gear wind-chimes, patched awnings, and tool walls establish strong cozy silhouette density without noisy photorealistic clutter.

---

## 3. Plate 02 — Rust Canyon Combat Keyframe

![DRILLHAVEN — Pocket-Mech Bore Thrust lunge vs. Shielded Ram-Frame Beast-Machine in Rust Canyon](concept_art/pocket_mech_combat_action.png)

**Mood & Readability Goals:**
- **Combat Silhouette Flip:** Faceted **dome canopy snapped completely shut**, glowing emerald-teal and gold along every geometric panel seam; circular **Forehead Core** flaring like a volumetric spotlight cone cutting through canyon dust.
- **High-Velocity Energy Language:** Conical spine thruster blasts fiery orange-gold exhaust sparks as stubby wedge legs rocket-skate across cracked canyon dirt; corkscrew emerald-gold ribbons wrap the spinning **Pioneer Auger Drill** against a hulking olive-iron horned **Shielded Ram-Frame** enemy with distinct red slit eyes.
- **Graphic Contrast:** Tapered black ink outlines, angular cel-shaded dust plumes, radial anime speed lines, and solid pure-black shadow fills inside recessed shoulder drums and mechanical undercuts keep the figure-ground read razor-sharp mid-motion.

> [!NOTE]
> **Handedness Reference:** For dynamic left-to-right staging toward the enemy on the viewer's right, the hero's drill-equipped arm extends on the far side of the frame (anatomical left). In-game default loadouts (`FMechLoadout`) mount the **Pioneer Auger Drill** on `Socket_ShoulderDrum_R` (right rotary drum) and shields/tether hooks on `Socket_ShoulderDrum_L`.

---

## 4. Plate 03 — Modular Parts & Expression Design Sheet

![DRILLHAVEN — Pocket-Mech modular attachments turnaround sheet and three face-chassis expression insets](concept_art/modular_arms_design_sheet.png)

**Production Layout & Socket Mapping:**  
Shows the base unit beside a 1:1 standing pilot silhouette marker, pure-black recessed side rotary shoulder drums, closed panel-lined dome canopy, vertical conical-tipped back pod, four modular swap attachments, and the three `MI_MechFace` expression states (`CALM`, `COMBAT`, `OVERDRIVE`).

| Attachment Callout | `EMechSlotType` | Rig Socket | Gameplay Role |
| :--- | :--- | :--- | :--- |
| **Auger Drill** | `RightShoulderDrum` | `Socket_ShoulderDrum_R` | Balanced 3-hit combo, Bore Thrust armor-breaker, Spiral Ore mining |
| **Pile-Bunker** | `RightShoulderDrum` | `Socket_ShoulderDrum_R` | Slow hydraulic piston strike; massive posture/stagger damage |
| **Bumper Shield + Tether Hook** | `LeftShoulderDrum` | `Socket_ShoulderDrum_L` | Forgiving parry window & grapple pull/zip onto enemies/weak points |
| **Overbooster Pod** | `BackPod` | `Socket_BackCore` | Twin-jet angled thruster dodge boost + welded cargo rack (+carry capacity) |

> [!TIP]
> **Modeling Callout Note:** On the generated illustration above, the curved connector arrows were laid out decoratively (the upper arrow originates behind the shoulder near the spine pod and points toward the Auger Drill, while the lower arrow crosses toward the Overbooster Pod). Follow the **Rig Socket** column in the table above when wiring `UMechPartDataAsset::AttachSocketName` inside UE5. Also keep the conical tip on the default back pod oriented downward per the reference model sheet (or upward as a styled variant on the *Overbooster Pod*).

---

## 5. Master Color Palette & Swatch Table

Values sampled directly from the rendered concept plates alongside our strict unlit cavity fill spec (`M_InkFill_Black`).

| Palette Group | Swatch Name | Hex (sRGB) | RGB | Primary Usage |
| :--- | :--- | :--- | :--- | :--- |
| **Haven Warm Lanterns** | Paper Lantern Amber | `#F8B24A` | `248, 178, 74` | String lights, ramen stall lanterns, hearth rim bounce |
| **Haven Warm Lanterns** | Hydro-Dome Glow Green | `#86A158` | `134, 161, 88` | Salvaged glass greenhouse tint, thriving crop beds |
| **Haven Warm Lanterns** | Crater Sky Azure | `#5D9BC5` | `93, 155, 197` | Opening crater sky dome, cool fill balance against amber |
| **Wasteland Rust** | Mech Chassis Rust Red | `#B6614A` | `182, 97, 74` | Brow band, jaw guard, pauldrons, primary faction armor |
| **Wasteland Rust** | Weathered Ochre Plate | `#B59578` | `181, 149, 120` | Sculpted face plate, dome canopy facets, patched tarp |
| **Wasteland Rust** | Canyon Sunlit Terracotta | `#F1D09F` | `241, 208, 159` | Lit dust ridges, rock arch highlights, sunlit ground wash |
| **Wasteland Rust** | Beast-Frame Olive Iron | `#5E503D` | `94, 80, 61` | Enemy Ram-Frame industrial armor for crisp silhouette separation |
| **Spiral Energy (T0–T3)** | Tier 0 — Dormant (Dim Ring) | `#9B6A3A` | `155, 106, 58` | Idle Forehead Core warm dim filament *(design spec, GDD §4)* |
| **Spiral Energy (T0–T3)** | Tier 1 — Spark Teal | `#9EE8D4` | `158, 232, 212` | Calm/initial canopy lock eyes, Forehead Core ignition ring |
| **Spiral Energy (T0–T3)** | Tier 2 — Blazing Emerald | `#BCFCEF` | `188, 252, 239` | Glowing canopy seam lines, spinning drill vortex ribbons |
| **Spiral Energy (T0–T3)** | Tier 3 — Overdrive Gold | `#FBE473` | `251, 228, 115` | Overdrive eyes, Forehead Core flare, Giga-Drill corona |
| **Graphic Ink & Paper** | **`M_InkFill_Black`** | **`#050507`** | `5, 5, 7` | Recessed rotary shoulder drums, hip sockets, under-chin shadow fill |
| **Graphic Ink & Paper** | Studio Parchment Backdrop | `#F1F0EB` | `241, 240, 235` | UI design-sheet / Garage schematic cards & drafting borders |

---

## 6. UE5 Material & Milestone 3 Art Translation Notes

Designed to execute directly inside **UE 5.4 / 5.5 Deferred Renderer** at a locked 60 FPS target for a solo developer.

| Asset Name | UE5 Asset Type | Implementation Spec & Key Parameters |
| :--- | :--- | :--- |
| **`PP_InkOutline_Cel`** | Post-Process Material (`PostProcessInput0`, Depth + WorldNormal) | Runs lightweight 4-tap / Sobel edge detection on **SceneDepth** + **SceneNormal** to ink silhouettes and hard planar bevels in `#050507`–`#140F12`. Multiply edge thickness by a distance falloff curve (`StartFadeCm = 2500`, `MaxFadeCm = 8000`) so distant canyon cliffs stay crisp without aliasing into black soup. Pair with a 2-band stepped cel lighting function (`MF_StylizedCelRamp`) pushing shadow tints cool slate-indigo in ruins and warm sepia-violet in Haven. |
| **`M_InkFill_Black`** | Unlit Opaque Material (`Shading Model: Unlit`) | Outputs near-zero constant RGB `(0.0015, 0.0015, 0.0022)` matching sRGB `#050507` (`Specular = 0`, zero GI/Lumen bounce contamination). Assign strictly to dedicated material slots inside the **recessed circular shoulder drum cavities**, inner hip joints, elbow pin interiors, and deep under-chin hollows—recreating the reference sheet's `★ BLACK FILL PART, ALL BL.` contrast from every camera angle. |
| **`MI_MechFace`** | Material Instance (Emissive Flipbook / UV-Offset Mask) | Applies to the face-plate eyes, brow glint, and mouth-grille vent mesh on `SKM_PocketMech_Core`. Driven by scalar parameter `FaceMood` (`0 = Calm`, `1 = Happy/Petted`, `2 = CombatGlare`, `3 = OverdriveShout`) mirroring `EMechFaceMood` in `DrillHavenTypes.h`. Blend `EmissiveColor` by `MPC_Spiral.SpiralColor` and ramp `EmissiveBoost` (`1.5 → 4.0 → 12.0`) so Overdrive blooms cleanly through `PP_InkOutline_Cel` without blowing out the face bevels. |
| **`MPC_Spiral`** | Material Parameter Collection | Single global bus updated from `USpiralComponent` (`TickComponent` / tier transitions):<br>• `SpiralValue` (`Scalar`, `0.0–3.0`): Drives radial fill ring on `Socket_ForeheadCore` and drill ribbon opacity/spin speed.<br>• `SpiralTier` (`Scalar`, `0–3`): Steps canopy seam emissive intensity & rim-pulse gating (locked off at Tier 0 in Haven).<br>• `SpiralColor` (`Vector/LinearColor`): Smoothly lerps `#9B6A3A` (T0) → `#9EE8D4` (T1) → `#BCFCEF` (T2) → `#FBE473` (T3). |

### Additional Milestone 3 Guardrails
- **Grounded Contact Shadow:** Attach a cheap unlit multiply oval/wedge decal beneath `SKM_PocketMech_Core` (`ReceiveDecals = false` on the mech itself) to preserve the crisp anime contact-shadow ink pool under the stubby wedge feet in both Haven and sunlit canyon arenas.
- **Lumen & Lantern Budget (Haven):** Treat overhead string bulbs and paper lanterns (`#F8B24A`) as **emissive meshes + short-radius non-shadow-casting point lights**. Reserve dynamic shadows strictly for the central **Spiral Hearth**, key directional sun/skylight, and the mech's **Forehead Core** spotlight cone.
- **Clean Hardpoint Swaps:** Keep zero organic skin weights on modular arms/back pods; author each attachment (`AUGER DRILL`, `PILE-BUNKER`, `BUMPER SHIELD`, `OVERBOOSTER POD`) with its pivot centered directly at the axle plug that seats inside the `M_InkFill_Black` drum cavity.
