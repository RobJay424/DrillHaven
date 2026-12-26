# DRILLHAVEN — Game Design Document (GDD)

> [!NOTE]
> **Working Title:** *DRILLHAVEN*  
> **Genre:** Third-Person Action-Brawler × Cozy Scrap-Haven Base Builder  
> **Engine & Workflow:** Unreal Engine 5 (5.4 / 5.5+) — Solo Developer, Blueprints-first with light C++  
> **Inspirations:** *Tengen Toppa Gurren Lagann* (spiral escalation, defiant grit, Lagann-scale pocket-mech), *Dark Cloud* / *Cult of the Lamb* (combat-to-village synergy), *Slime Rancher* / *My Time at Sandrock* (warm post-apocalyptic homestead craft)

---

## 1. High Concept & Design Pillars

**Elevator Pitch:**  
In a sun-bleached, buried wasteland ruled by tyrannical scrap-forged Beast-Frames, you pilot a stubborn, human-height drill-mech dug up from the rubble. Smash through hostile ruins on adrenaline-fueled third-person expeditions powered by reckless momentum—then pop open your canopy back in a sunken crater sanctuary, plant glowing crops, cook hot noodles, decorate with string lights, and rally rescued survivors whose bond fuels your next push toward the sky.

**Tone Contrast:**  
- **Wasteland Runs:** Blazing rust-ochre dust, crisp graphic black ink shadows, crunching steel, screaming turbines, defiant bravado.  
- **Haven Refuge:** Warm amber paper-and-bulb lanterns, creaking timber porches, teal hydroponic steam, crackling hearth fire, acoustic guitar, a chunky parked pocket-mech snoozing beside your ramen stall.

### The Three Design Pillars
1. **Momentum & Defiance** — Playing boldly (closing distance, parrying telegraphs, chaining strikes, refusing to back down) builds *Spiral Power*, escalating your speed, impact, silhouette energy, and soundtrack until you shatter bosses with a Giga-Drill finisher.
2. **Scrap-to-Sanctuary Contrast** — Every jagged bolt ripped from a wasteland ambush transforms into a warm lantern, a patched awning, or a bubbling soup pot back home. Survival isn't grim minimalism; it's defiant coziness built out of ruins.
3. **Heart Fuels Steel** — Base building is never a disconnected chore. Cozy village comfort, home-cooked meals, and friendships with rescued survivors directly charge your Spiral gauge, unlock mid-battle co-pilot cheer perks, and shape how your mech fights.

---

## 2. Concept Art Study & Design DNA

> *Reference anchor: Lagann production model sheet (kept locally outside this repository).*

Studying the attached production model sheet reveals why the *Lagann* silhouette is so iconic—and why it solves half a dozen solo-dev game design and engineering headaches at once. The sheet contrasts two turnaround configurations (top: open cockpit; bottom: closed faceted canopy dome) alongside a pilot height reference, a detached arm/shoulder-drum cutaway, and close-ups of the planar sculpted face chassis.

| Visual Element Observed on the Sheet | Gameplay & Art Translation in *DRILLHAVEN* |
| :--- | :--- |
| **1:1 Human-Scale Pocket-Mech** (~1.8–2.0 m beside the pilot in an oversized cozy poncho, shorts, boots, and forehead goggles) | Instead of a towering 15 m skyscraper mech, your rig stands roughly shoulder-to-crown with you. Pilot and Mech share the exact same cavern tunnels, camp alleys, and porch clearances—and when parked outside your workshop, the mech reads like a loyal, chunky pet/companion rather than an oversized vehicle. |
| **Open Cockpit vs. Closed Faceted Dome Canopy** (top row open rim vs. bottom row geometric plated dome locking shut) | **Two diegetic stance states.** In Haven or peaceful exploration, the canopy stays retracted/open so the player sees the pilot's scarf, goggles, and expressions. Entering combat or igniting Spiral Tier 1 snaps the faceted armor dome shut with a hydraulic *CLACK-HISS*—instantly flipping the silhouette from cozy crawler to battle wedge. |
| **"Face-as-Chassis" & Diegetic Forehead Core** (torso sculpted into a stern brow, nose, jaw; giant circular forehead ring) | The mech's face *is* its armor and emotional UI. Simple emissive eye/brow masks shift from a fierce angled combat glare to sleepy/happy squints while idling by the campfire. The prominent circular **Forehead Core** doubles as both a volumetric headlamp in underground tunnels and a live radial **Spiral Tier** charge ring. |
| **Detached Modular Rotary Shoulder Drums & Cylindrical Back Pod** (cutaway shows boxy pauldron + gauntlet separated from a circular drum marked `★ BLACK FILL PART, ALL BL.`; cylindrical spine pod ending in a conical nozzle) | The visual design literally advertises modular socket swaps. Right and left arms detach cleanly at the circular shoulder drums (no organic shoulder skinning), allowing Drill, Hammer, Saw, Shield, Grapple, and Scrap-Cannon swaps that look bolted straight onto the rig. The cylindrical back spine pod swaps cleanly between Boost Thrusters, Jump-Jets, and Salvage Cargo Racks. |
| **Stubby Rounded Legs & Wedge Feet** (compact thighs and flat-bottomed boots tucked tight beneath the torso) | Delivers irresistible high-charm silhouette readability. In Haven, the mech waddles with a bouncy squash-and-stretch stomp; in combat, its conical tail booster ignites so it rocket-skates forward into wide drill lunges. |
| **Graphic Ink-Fill Aesthetic** (crisp tapered linework, faceted bevels, pure-black cavity note `★ BLACK FILL PART, ALL BL.`, sharp contact shadows) | Defines our stylized visual signature: flat planar armor facets, bold ink outlines, deliberate unlit pure-black shadow fills tucked inside deep joint drums/under-chin cavities, and crisp grounded contact shadows right beneath the wedge feet. |

---

## 3. Core Gameplay Loop

```mermaid
flowchart LR
    Haven["Haven Prep (Harvest, Cook, Build, Bond, Tune Mech)"] --> Launch["Canopy Slam and Launch Expedition"]
    Launch --> Combat["Third-Person Pocket-Mech Combat and Mining"]
    Combat --> Extract["Push-Your-Luck Extraction or Warden Boss"]
    Extract --> Return["Return to Haven and Unload Salvage"]
    Return --> Unlock["Unlock Villagers, Crater Expansion, and Blueprints"]
    Unlock --> Haven
```

### Loop Pacing Cadence
- **Micro Loop (Seconds — Combat):** Read telegraph → Perfect Dodge or Steel Will Clash → chain 3-hit Drill Combo → hold Bore Thrust to crack armor → watch Forehead Core flare up a Spiral Tier → repeat until Giga-Drill Finisher.
- **Meso Loop (8–15 min Expedition + 5–10 min Haven):** Drop into a curated biome sector with a chosen meal buff and loadout → harvest Spiral Ore, clear Beast-Frame ambushes, rescue a stranded survivor or trigger a Warden fight → decide whether to extract safely with full haul or push one room deeper for a rare blueprint → return home at sunset to cook, build a lantern row, swap an arm module, and chat with campmates.
- **Macro Loop (3-Act Arc):** Grow your sunken crater from a cramped subterranean burrow into an open-air tiered town, break through three sealed rubble strata guarding *The Sunken Burrows*, *The Rust Canyon*, and *Cloudbreak Spire*, and pierce the sky.

---

## 4. Third-Person Pocket-Mech Combat System

### Scale, Camera & Canopy States
- **Dimensions:** ~1.95 m tall pocket-mech, wide muscular silhouette with compact wedge feet. Third-person camera sits low-to-mid shoulder height so enemies feel hefty, sparks fill the lower frame, and the **Forehead Core** and **closed canopy seam** remain clearly legible on the player's back/side silhouette.
- **Open vs. Closed Canopy Transition:**
  - *Open Cockpit (Haven / Non-Combat Travel):* Pilot's upper torso, fluttering scarf, and goggles are visible inside the recessed rim; camera relaxes slightly wider; mech face displays calm/curious idle eyes.
  - *Battle Dome Locked (Combat / Spiral Tier ≥ 1):* Segmented faceted armor shell slams forward over the rim (0.25 s transition with steam hiss); seams glow subtly with Spiral color; pilot speaks via cockpit radio portrait + cheer pop-ins.

### Core Moveset (Tight Solo-Dev Animation Scope)

| Action | Input Archetype | Tactical Role & Feel |
| :--- | :--- | :--- |
| **Light Drill Combo** | Primary Attack (×3 tap) | Rhythmic 3-hit chain: Left Jab → Right Cross Spin → Double-Handed Overhead Slam. Builds steady Spiral charge and resets dodge recovery smoothly. |
| **Heavy / Bore Thrust** | Secondary Attack (hold & release) | Reversing rear cone thruster kicks up dust as you hold to rev the right-arm drill. Releases a surging piercing lunge that shatters shields, cracks Spiral Ore veins, and punches open weak rubble walls. |
| **Thruster Dash & Perfect Dodge** | Dodge / Boost | Rocket-skating burst using the cylindrical back nozzle. Dodging in the final window of a telegraph grants generous i-frames, a crisp spark slow-mo beat (~0.15 s), and a burst of Spiral Power. |
| **Drill-Hook / Grapple** | Utility / Ranged | Fires a tethered hook from the left drum module. Pulls light scavengers into combo range, zips the pocket-mech onto large Warden weak points, or yanks overhead scrap hazards loose. |
| **Steel Will Clash / Parry** | Block / Guard (tap at impact) | Crosses both boxy gauntlets across the face-chassis. A timed tap triggers a metallic *CLANG*, hitstop freeze, posture break on the attacker, and massive Spiral surge. |
| **Giga-Drill Finisher** | Ultimate (Tier 3 only) | Consumes Tier 3 Spiral Power to spin a colossal energy auger around the right drum, triggering a brief dynamic low-angle camera sweep, sweeping AoE armor-shatter, and guaranteed high-tier core drops. |

### The Spiral Gauge (4-Tier Escalation)

```mermaid
stateDiagram-v2
    [*] --> Tier0_Dormant: Expedition Start
    Tier0_Dormant --> Tier1_Spark: Hits / Mining / Dodges
    Tier1_Spark --> Tier2_Blazing: Combos / Parries / Cheer Perks
    Tier2_Blazing --> Tier3_Overdrive: Sustained Defiance
    Tier3_Overdrive --> GigaDrill: Spend Finisher
    GigaDrill --> Tier1_Spark: Aftershock Momentum
    Tier3_Overdrive --> Tier2_Blazing: Out-of-Combat Decay
    Tier2_Blazing --> Tier1_Spark: Out-of-Combat Decay
    Tier1_Spark --> Tier0_Dormant: Out-of-Combat Decay
```

| Spiral Tier | Canopy & Forehead Core | Gameplay Bonus | Audiovisual Escalation |
| :--- | :--- | :--- | :--- |
| **Tier 0 — Dormant** | Open canopy (or unlit closed seam); dim amber ring | Baseline stats | Raw metallic clanks, low diesel hum, wind ambiance |
| **Tier 1 — Spark** | Faceted dome locks shut; bright teal-emerald ring | +10% attack speed, faster Bore rev | Crisp spark arcs on drill spins, bassline joins combat track |
| **Tier 2 — Blazing** | Glowing canopy panel lines; spinning inner halo | +20% damage, Co-Pilot Cheer Perks can trigger, wider dash trail | Heavy exhaust flares from conical back nozzle, driving drums & brass layer |
| **Tier 3 — Overdrive** | Blazing gold/crimson flare; pulsing brow glint | +35% damage, armor-piercing light hits, unlocks **Giga-Drill Finisher** | Full cel-shaded rim pulse, ground dust vortex, soaring lead synth/guitar melody |

> [!TIP]
> **Giga-Drill Aftershock:** Returning straight to Tier 1 (instead of Tier 0) after a Giga-Drill Finisher keeps multi-wave fights exhilarating rather than punishing you for using your coolest move.

### Modular Mech Loadout (Matching the Cutaway Sheet)

| Hardpoint Slot | Sheet Landmark | Example Modules (Launch Target: 2–3 per slot) |
| :--- | :--- | :--- |
| **Right Rotary Shoulder Drum** | Detachable boxy pauldron + forearm gauntlet | *Pioneer Auger Drill* (balanced combo/mining), *Pile-Bunker Hammer* (slow, massive stagger), *Twin-Disk Rip Saw* (bleed/multi-hit Spiral builder) |
| **Left Rotary Shoulder Drum** | Symmetrical circular black-fill socket | *Scrap Bumper Shield* (forgiving parry window), *Tether Drill-Hook* (grapple pull/zip), *Slag Rivet Cannon* (close-range shotgun blast to keep combos alive) |
| **Cylindrical Back Pod** | Vertical spine reactor + conical booster nozzle | *Twin-Jet Overbooster* (longer dodge dash + aerial lunge), *Hop-Jet Pack* (short vertical slam leap), *Wasteland Cargo Rack* (+40% ore/scrap carry capacity) |
| **Forehead Spiral Core** | Giant circular lens above the sculpted brow | *Pathfinder Lens* (wide cavern headlamp + reveals hidden ore), *Ignition Coil* (starts runs closer to Tier 1), *Dynamo Ring* (parries restore HP slivers) |
| **Cosmetics & Canopy** | Top dome shell & chassis trim | *Faceted Dome / Riveted Tin / Open Visor* styles, unlocked faction paints, hand-painted Haven decals |

---

## 5. Cozy Scrap-Haven Base Builder

### Setting & Shared-Scale Layout
Your settlement sits inside a **sunken post-apocalyptic crater** sheltered from dust storms, initially lit only by cavern shafts and a sputtering hearth. Clearing each biome's Warden lets your pocket-mech literally **drill through a collapsed rubble bulkhead** at the crater rim, opening new terraced flat build districts—and letting progressively more blue sky flood into your home.

Because the pocket-mech stands at **human height (~1.95 m)**, there is no jarring "tiny camp vs. giant hangar" split: you can stomp right down a 2-tile-wide lantern-lit street, park neatly outside the noodle stall, and pop your dome open to grab lunch and chat with neighbors.

### Building Mechanics
- **Snap Grid:** Crisp **1 m × 1 m** flat buildable tiles per terrace (zero tedious terrain sculpting or physics-pile clutter).
- **Rotation & Ghost Preview:** 90° snap default with optional 45° diagonal angle for cozy rugs, benches, and lanterns; translucent blueprint hologram tinted teal (valid) or amber-red (blocked).
- **Tactile Pop-In:** Placing a station triggers a quick springy scale bounce, dust puff, wrench-clink chord, and sparks—making base editing feel immediately rewarding.

### Functional Stations

| Station | Assigned Survivor Role | Purpose |
| :--- | :--- | :--- |
| **Spiral Hearth** | Hearthkeeper / Elder | Central glowing camp reactor & bonfire. Upgrading expands population cap, lights up deeper crater rings, and raises baseline comfort. |
| **Mech Garage & Rotary Arm Rack** | Lead Mechanic | Displays your unlocked arms/back pods hanging cleanly on wall racks beside an open parking pad; repair hull, swap shoulder drums, paint decals, tune Spiral Cores. |
| **Hydro-Dome Greenhouse** | Botanist | Salvaged glass-and-pipe planters growing glowing wasteland crops (*Cave Glow-Carrots*, *Spiral Peppers*, *Ironbark Greens*). |
| **Canteen / Noodle Stall** | Camp Chef | Steam-lit counter with stools where you cook simple 1–2 ingredient pre-run meals with tangible combat buffs. |
| **Scrap Refinery** | Scavenger / Smelter | Converts expedition junk and raw ore into *Refined Alloy*, *Spiral Glass*, and *Painted Plating* for upgrades and decor. |
| **Lookout Radio Tower** | Scout / DJ | Tunes into wasteland distress signals (unlocking survivor rescue runs), toggles optional expedition modifiers, and blasts camp radio music. |

### Cozy Props & Comfort Radius
String lights, patched woven rugs, wooden benches, potted desert cacti, wind-chimes made of gears, hanging toolboards, a salvaged jukebox, steaming tea tables, and miniature Warden trophy stands. Every cozy decoration projects a **Cozy Comfort Radius**; overlapping decor around stations and paths raises **Haven Morale** (with gentle diminishing returns so players are encouraged to build diverse little vignettes rather than spamming 50 identical chairs).

---

## 6. The Synergy Matrix ("Heart Fuels Steel")

| Cozy Haven Activity | Immediate Combat Payoff | Combat Expedition Outcome | Haven Growth Payoff |
| :--- | :--- | :--- | :--- |
| **Decorating for High Haven Morale** | Higher **starting Spiral charge** + noticeably slower Spiral decay between rooms | **Clearing New Ruins & Bosses** | Unlocks rare decor blueprints, Warden trophy stands, and new crater lighting |
| **Cooking at the Canteen** | Active 1-run meal buff: e.g., *Spicy Drill Ramen* (+20% Spiral gain), *Hearty Root Stew* (grants 1-time **Cockpit Second Wind** revive at 35% HP), *Mint Rust Tea* (faster dash recharge) | **Mining Spiral Ore & Salvaging Junk** | Feeds the Refinery, Greenhouse upgrades, and higher-tier module crafting |
| **Harvesting Hydro-Dome Crops** | Fresh high-grade ingredients improve meal duration and buff strength | **Drilling Open Biome Bulkheads** | Physically expands Haven buildable terraces and opens the crater roof toward blue sky |
| **Befriending & Gifting Villagers** | Unlocks **Co-Pilot Cheer Perks**—at Spiral Tier 2/3, a campmate radios in with a portrait callout triggering an energy shield, repair pulse, stagger shockwave, or loot magnet—plus custom paint decals | **Rescuing Stranded Survivors** | Populates empty stations, adds autonomous cozy life around camp, unlocks new recipes and side quests |

---

## 7. World Progression, Biomes & Enemies (Solo-Scoped 3-Act Arc)

Designed to stay genuinely buildable by a solo developer: **3 distinct vertical biomes**, **5–6 modular Beast-Frame chassis**, and **3 Biome Wardens**.

### Vertical Biomes (Digging Upward to the Sky)
1. **Act 1 — The Sunken Burrows:** Dim underground limestone tunnels laced with bioluminescent moss, rusted mining rails, and collapsed bunker doors. Your **Forehead Core** beams through dusty volumetric shafts like a headlamp, teaching core combat, mining, and the first rescue loop.
2. **Act 2 — The Rust Canyon:** Breaking above ground into blinding sun-bleached red rock, skeletal highway overpasses, and roaring dust gusts. Wider arenas encourage Drill-Hook zipping, thruster skating, and fighting perched ranged scrap-beasts.
3. **Act 3 — Cloudbreak Spire:** Ascent across a shattered ancient megastructure piercing an endless sea of bright blue clouds. High-tempo vertical arenas, bright daylight cel-shading, and the final showdown to reclaim the surface sky.

### Enemy Roster (Tight Silhouette Diversity)
- **Scavenger Beetle-Rig:** Low ankle-biter rusher; teaches light combos and sweep timing.
- **Shielded Ram-Frame:** Heavy horned faceplate that charges down lanes; rewards timed **Parry** or **Bore Thrust** armor break.
- **Riveter Hopper:** Skittering sniper firing glowing bolts from perches; ideal target for **Drill-Hook** pull/zip.
- **Borer Brute:** Oversized industrial quadruped that slams shockwaves and exposes glowing back vents during recovery.
- **Scrap Lantern Mimic:** Disguised supply crate/ore cluster protecting bonus rare alloy—high-risk push-your-luck ambush.
- **3 Biome Wardens:** Multi-phase giant face-chassis guardians (*Burrow Tyrant*, *Canyon Dreadnought*, *Spire Sovereign*) whose weak points invite Grapple zipping and climax in a dramatic **Giga-Drill Finisher** execution.

---

## 8. Visual Direction & Audio Pillars

### Visual Direction (Faithful to the Sheet, Friendly to Solo Dev)
- **No Photorealism Trap:** Stylized Gainax/Trigger-inspired cel shading built on chunky, clean faceted silhouettes, trim sheets, and hand-painted decals rather than high-frequency realistic scans.
- **Signature `BLACK FILL` Contrast:** Joint axles, recessed rotary shoulder drums, cockpit undersides, and under-chin hollows use crisp unlit pure-black shadow fills paired with tapered ink outlines and sharp dark ground contact shadows beneath stubby feet.
- **Color Storytelling:**
  - *Underground Burrows:* Slate indigo, warm rust metal, electric cyan moss.
  - *Rust Canyon:* Sunlit terracotta, bone cream, cobalt sky accents.
  - *Haven Sanctuary:* Honey amber lanterns, faded canvas cream, teal hydroponic glass, weathered ochre steel, steadily brightened by sky openings as you progress.

### Audio Identity
- **Combat Foley:** Crisp metallic *whirrs*, pneumatic canopy hiss/slam, punchy sub-bass anvil clangs on Steel Will Clashes, crunching crystalline Spiral Ore shatters.
- **Cozy Base Ambience:** Gentle hearth crackle, distant wind whistling past scrap chimes, simmering broth steam, soft wrench taps, warm acoustic/lo-fi radio tracks.
- **Reactive Spiral Score:** Single cohesive combat arrangement split into **4 synced stems** (*Dormant Percussive Pulse* → *Spark Bass* → *Blazing Brass/Drums* → *Overdrive Lead Melody*) crossfading dynamically with your live Spiral Tier.
