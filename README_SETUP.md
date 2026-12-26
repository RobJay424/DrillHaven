# DrillHaven — UE 5.4 – 5.9+ Milestone 0 C++ Starter Pack

A lean, drop-in C++ foundation for **DRILLHAVEN** (Gurren Lagann-inspired ~1.95 m pocket-mech action-brawler + cozy scrap-haven settlement builder). Designed for a **Blueprints-first** workflow using custom `USpiralComponent` + Native Gameplay Tags instead of GAS.

---

## Included Files

- `.gitignore` — Clean UE5 ignore rules (`Binaries/`, `DerivedDataCache/`, `Intermediate/`, `Saved/`, IDE files).
- `.gitattributes` — Git LFS rules for UE5 binary assets (`*.uasset`, `*.umap`, `*.fbx`, `*.png`, `*.tga`, `*.wav`, `*.mp3`, `*.ogg`, `*.psd`, `*.exr`, `*.hdr`, `*.blend`), with `docs/concept_art/*.png` exempted so lookbook plates render natively on GitHub.
- `Source/DrillHaven/DrillHaven.Build.cs.reference` — Reference module dependencies (`Core`, `CoreUObject`, `Engine`, `InputCore`, `EnhancedInput`, `GameplayTags`) plus commented Milestones 2–3 plugin lines (`CommonUI`, `StateTreeModule`, `SmartObjectsModule`, `UMG`, `Slate`, `SlateCore`). Kept as `.reference` so pulling into an existing UE 5.9 project never overwrites your template's generated `DrillHaven.Build.cs`.
- `Source/DrillHaven/Core/`
  - `DrillHavenTags.h/.cpp` — Native Gameplay Tags (`State.Combat.*`, `State.Mech.*`, `Haven.Activity.*`, `Mech.Slot.*`).
  - `SpiralSaveGame.h/.cpp` — Persistent `USaveGame` payload (`USpiralSaveGame`).
  - `HavenManagerSubsystem.h/.cpp` — `UGameInstanceSubsystem` surviving `OpenLevel` transitions.
- `Source/DrillHaven/Data/`
  - `DrillHavenTypes.h` — Shared `BlueprintType` enums and structs (`ESpiralTier`, `EMechSlotType`, `EMechFaceMood`, `EBuildingCategory`, `FItemCost`, `FInventorySlot`, `FPlacedBuildingRecord`, `FMechLoadout`, `FActiveMealBuff`, `FVillagerProgress`).
  - `ItemDataAsset.h` (`UItemDataAsset` — `"Item"`)
  - `BuildingDataAsset.h` (`UBuildingDataAsset` — `"Building"`)
  - `MechPartDataAsset.h` (`UMechPartDataAsset` — `"MechPart"`)
  - `MealRecipeDataAsset.h` (`UMealRecipeDataAsset` — `"MealRecipe"`)
  - `VillagerDataAsset.h` (`UVillagerDataAsset` — `"Villager"`)
- `Source/DrillHaven/Haven/`
  - `HavenGridSubsystem.h/.cpp` — Per-world `UWorldSubsystem` grid occupancy (100 cm tiles, 45° conservative footprint snapping, diminishing-returns Haven Morale).
- `Source/DrillHaven/Combat/`
  - `SpiralComponent.h/.cpp` — Custom `0..300` Spiral meter (`Dormant` → `Spark` → `Blazing` → `Overdrive`), Giga-Drill Break / Aftershock (`100.f`), normalized `0.0..3.0` output for MetaSounds, optional `UMaterialParameterCollection` updates.
  - `HealthPostureComponent.h/.cpp` — Health, Posture, Stagger, Recovery, and one-time Cockpit Second Wind revive (`35%` Max Health).

---

## 1. Create the Base UE 5.4 – 5.9+ Project

1. Launch **Unreal Engine 5.9** (or 5.4+).
2. Create a new **Games → Third Person** project:
   - **Project Defaults:** `C++` (not Blueprint-only).
   - **Project Name:** `DrillHaven` (exact spelling so the module export macro is `DRILLHAVEN_API`).
3. Close Unreal Editor once the project finishes its initial build.

---

## 2. Pull / Drop In the Starter Pack (Zero Conflicts)

1. Pull this repo into your existing `DrillHaven` folder (alongside `DrillHaven.uproject`), or copy its contents in.
   - Your UE 5.9 generated `DrillHaven.uproject`, `Source/DrillHaven.Target.cs`, `Source/DrillHavenEditor.Target.cs`, `Source/DrillHaven/DrillHaven.h`, `Source/DrillHaven/DrillHaven.cpp`, and `Source/DrillHaven/DrillHaven.Build.cs` are **all kept intact**.
2. Open your existing `Source/DrillHaven/DrillHaven.Build.cs` (compare against `Source/DrillHaven/DrillHaven.Build.cs.reference`) and add just **two things** inside the `DrillHaven(ReadOnlyTargetRules Target)` constructor:
   - Add `PublicIncludePaths.AddRange(new string[] { ModuleDirectory });` so subfolder includes (`"Data/DrillHavenTypes.h"`, `"Core/DrillHavenTags.h"`) resolve cleanly.
   - Add `"GameplayTags"` to `PublicDependencyModuleNames`.
3. Right-click `DrillHaven.uproject` and select **Generate Visual Studio project files** (or regenerate project files in Rider / Xcode / command line).
   - On Windows: `GenerateProjectFiles.bat` / right-click `.uproject`.
   - On macOS/Linux: run `GenerateProjectFiles` from your UE engine install directory.
4. Open the generated solution/workspace and build target **`DrillHavenEditor` (`Development Editor`)**.
5. Open `DrillHaven.uproject` in Unreal Editor.

---

## 3. Configure the Asset Manager (Required for Primary Asset IDs)

In Unreal Editor open **Edit → Project Settings → Game → Asset Manager → Primary Asset Types to Scan**, and add these 5 entries:

| Primary Asset Type | Asset Base Class | Directories | Has Blueprint Classes | Is Editor Only |
|---|---|---|---|---|
| `Item` | `ItemDataAsset` | `/Game/Data/Items` | Unchecked | Unchecked |
| `Building` | `BuildingDataAsset` | `/Game/Data/Buildings` | Unchecked | Unchecked |
| `MechPart` | `MechPartDataAsset` | `/Game/Data/MechParts` | Unchecked | Unchecked |
| `MealRecipe` | `MealRecipeDataAsset` | `/Game/Data/Meals` | Unchecked | Unchecked |
| `Villager` | `VillagerDataAsset` | `/Game/Data/Villagers` | Unchecked | Unchecked |

Tip: Set **Rules → Cook Rule** to **Always Cook** on each entry once you start packaging builds so unreferenced Data Assets are still discovered by `AssetManager`.

Create matching folders in the Content Browser:
- `Content/Data/Items`
- `Content/Data/Buildings`
- `Content/Data/MechParts`
- `Content/Data/Meals`
- `Content/Data/Villagers`

Note: Soft asset references (`TSoftObjectPtr` / `TSoftClassPtr`) on `UItemDataAsset`, `UBuildingDataAsset`, `UMechPartDataAsset`, and `UVillagerDataAsset` keep startup memory light. In Blueprints, resolve them with **Async Load Asset** (preferred) or **Load Asset Blocking**.

---

## 4. Verify Native Gameplay Tags

Open **Edit → Project Settings → Project → Gameplay Tags → Manage Gameplay Tags** and confirm these C++ tags appear as native (read-only):

- `State.Combat.IFrames`, `State.Combat.ParryWindow`, `State.Combat.Staggered`, `State.Combat.ComboWindow`, `State.Combat.GigaDrill`
- `State.Mech.CanopyClosed`, `State.Mech.Overdrive`, `State.Mech.HeadlampOn`
- `Haven.Activity.Cook`, `Haven.Activity.Farm`, `Haven.Activity.Relax`, `Haven.Activity.Tinker`, `Haven.Activity.AdmireMech`
- `Mech.Slot.RightArm`, `Mech.Slot.LeftArm`, `Mech.Slot.BackPod`, `Mech.Slot.ForeheadCore`, `Mech.Slot.Canopy`

---

## 5. Create Your First Data Assets & Blueprints

1. **Create Data Assets** (**Right-click in Content Browser → Miscellaneous → Data Asset**):
   - `Content/Data/Items/DA_Item_ScrapBolt` (`ItemDataAsset`)
   - `Content/Data/Buildings/DA_Building_RamenStall` (`BuildingDataAsset`)
   - `Content/Data/MechParts/DA_Part_PioneerAuger` (`MechPartDataAsset`, `SlotType = RightShoulderDrum`)
   - `Content/Data/Meals/DA_Meal_SpiritRamen` (`MealRecipeDataAsset`, enable `bGrantsCockpitSecondWind`)
   - `Content/Data/Villagers/DA_Villager_Mechanic` (`UVillagerDataAsset`, `PreferredActivityTag = Haven.Activity.Tinker`)
2. **Create `MPC_Spiral`** (`Content/Materials/MPC_Spiral`, Material Parameter Collection):
   - Add two **Scalar Parameters**:
     - `SpiralValue` (default `0.0`)
     - `SpiralTier` (default `0.0`)
3. **Wire Player Pocket-Mech Blueprint (`BP_DrillHavenMech`)**:
   - Add **`SpiralComponent`** → assign `SpiralMPC` to `MPC_Spiral`.
   - Add **`HealthPostureComponent`** → keep `bReadMealBuffFromHaven = true`.
   - Bind Blueprint events: `OnSpiralTierChanged` (snap dome canopy closed when `ShouldLockCanopy()` is true), `OnGigaDrillTriggered`, `OnSecondWindTriggered`, `OnPostureBroken`, `OnCombatDeath`.
   - Add these exact skeletal mesh sockets for modular parts (matches `UMechPartDataAsset::GetDefaultSocketNameForSlot`):
     - `Socket_ShoulderDrum_R`
     - `Socket_ShoulderDrum_L`
     - `Socket_BackCore`
     - `Socket_ForeheadCore`
     - `Socket_Canopy`
4. **Wire Enemy Blueprints (e.g., `BP_Enemy_RamFrame`)**:
   - Add **`HealthPostureComponent`** and **uncheck `bReadMealBuffFromHaven`** so enemies never inherit the player's meal buff or Cockpit Second Wind.
5. **Grid & Morale Flow (Haven Level)**:
   - On placement confirmation, call `UHavenGridSubsystem::TryRegisterBuilding` → pass `OutRecord` to `UHavenManagerSubsystem::RegisterPlacedBuilding` → call `UHavenGridSubsystem::ComputeHavenMorale` → pass the result to `UHavenManagerSubsystem::SetHavenMorale`.
   - On Haven level `BeginPlay`, call `UHavenGridSubsystem::RebuildFromRecords(UHavenManagerSubsystem::GetPlacedBuildings())` and respawn actor Blueprints from each record.
   - Note: `FPlacedBuildingRecord::FootprintSize` stores the **unrotated** base tile footprint; `GetRotatedFootprint` automatically computes axis-aligned bounds for 45° steps.
6. **Save Slots**:
   - `SaveHavenToSlot`, `LoadHavenFromSlot`, and `DoesSaveExist` accept an empty `SlotName` to automatically use `DefaultSaveSlotName` (`"DrillHaven_Slot0"`).

---

## 6. Unlocking Milestones 2–3 Modules Later

When ready to add UI widgets, villager routines, and smart objects:
1. Enable plugins in **Edit → Plugins**: `Common UI`, `StateTree`, `Smart Objects`.
2. Uncomment the matching module names in `Source/DrillHaven/DrillHaven.Build.cs`:
   - `"CommonUI"`, `"StateTreeModule"`, `"SmartObjectsModule"`, `"UMG"`, `"Slate"`, `"SlateCore"`.
3. Regenerate project files and rebuild `DrillHavenEditor`.
