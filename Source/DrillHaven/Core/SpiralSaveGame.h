// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "Data/DrillHavenTypes.h"
#include "SpiralSaveGame.generated.h"

/**
 * Persistent save payload for DrillHaven.
 * Managed and serialized by UHavenManagerSubsystem.
 */
UCLASS()
class DRILLHAVEN_API USpiralSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	USpiralSaveGame();

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	int32 SaveVersion = 1;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	int32 UnlockedCraterTier = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	TArray<FInventorySlot> Inventory;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	TArray<FPlacedBuildingRecord> PlacedBuildings;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	FMechLoadout EquippedLoadout;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	TArray<FPrimaryAssetId> UnlockedBlueprints;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	TArray<FVillagerProgress> VillagerStates;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	FActiveMealBuff ActiveMealBuff;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "DrillHaven|Save")
	float CachedHavenMorale = 0.f;
};
