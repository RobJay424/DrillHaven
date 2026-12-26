# DRILLHAVEN

A *Gurren Lagann*-inspired third-person **pocket-mech action-brawler** and **cozy scrap-haven settlement builder** built in **Unreal Engine 5** (Blueprints-first with a lean C++ foundation).

## Quick Start (Existing UE 5.9 `DrillHaven` Project)

Close Unreal Editor and your IDE, then run inside your local `DrillHaven` project root:

```bash
git init -b main
git remote add origin https://github.com/RobJay424/DrillHaven.git
git pull origin main
git lfs install
```

Next, open your existing `Source/DrillHaven/DrillHaven.Build.cs` (comparing with [`Source/DrillHaven/DrillHaven.Build.cs.reference`](Source/DrillHaven/DrillHaven.Build.cs.reference)) and add:

1. `PublicIncludePaths.AddRange(new string[] { ModuleDirectory });`
2. `"GameplayTags"` inside `PublicDependencyModuleNames`

Then right-click `DrillHaven.uproject` → **Generate Visual Studio project files** (or refresh in Rider), build **`DrillHavenEditor`**, and follow [`README_SETUP.md`](README_SETUP.md) for Asset Manager setup and your first Data Assets.

## Documentation & Visual Lookbook

- **[Milestone 0 Setup Guide](README_SETUP.md)** — Zero-conflict UE 5.4–5.9+ integration, Asset Manager config, Native Gameplay Tags, and Blueprint wiring checklist
- **[Game Design Document (GDD)](docs/game_design_document.md)** — High concept, Spiral escalation loop, pocket-mech moveset, cozy crater base builder, and "Heart Fuels Steel" synergy matrix
- **[UE5 Technical Architecture & Solo Roadmap](docs/ue5_architecture_and_roadmap.md)** — Blueprints-first + light C++ split, modular rotary-arm rigging, cel + `M_InkFill_Black` shader plan, Smart Object villagers, and 6-milestone roadmap
- **[Concept Art Lookbook](docs/concept_art_lookbook.md)** — Three stylized concept art plates, sampled hex palette swatches, and UE5 Milestone 3 translation notes

## C++ Foundation (`Source/DrillHaven/`)

- `Core/` — Native Gameplay Tags (`DrillHavenTags`), `USpiralSaveGame`, persistent `UHavenManagerSubsystem`
- `Data/` — Shared `BlueprintType` enums/structs (`DrillHavenTypes.h`) + `UPrimaryDataAsset` classes (`Item`, `Building`, `MechPart`, `MealRecipe`, `Villager`)
- `Haven/` — `UHavenGridSubsystem` (100 cm tile snapping, 45° conservative footprints, diminishing-returns Haven Morale)
- `Combat/` — `USpiralComponent` (`0..300` Spiral escalation + Giga-Drill Aftershock) and `UHealthPostureComponent` (Health, Posture, Stagger, Cockpit Second Wind)
