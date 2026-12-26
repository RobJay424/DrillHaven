// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Data/DrillHavenTypes.h"
#include "HavenGridSubsystem.generated.h"

/**
 * Per-world cozy Haven grid occupancy and morale calculator.
 * Uses 100 cm tiles and supports 45-degree building rotation via conservative
 * axis-aligned footprint bounds. CellOccupancy and RecordsById are intentionally
 * non-UPROPERTY maps (value types only, no UObject pointers) to avoid UHT map
 * key constraints and keep occupancy invariants encapsulated.
 */
UCLASS()
class DRILLHAVEN_API UHavenGridSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Grid")
	float TileSizeCm = 100.f;

	/** Strength of diminishing returns for duplicate building types: 1 / (1 + Decay * DuplicateIndex). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Morale", meta = (ClampMin = "0.0"))
	float DuplicateComfortDecay = 0.5f;

	// Occupancy map from grid cell coordinates to owning building InstanceId.
	TMap<FIntPoint, FGuid> CellOccupancy;

	// Registered building placement records keyed by InstanceId.
	TMap<FGuid, FPlacedBuildingRecord> RecordsById;

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Grid")
	FIntPoint WorldToGridCell(const FVector& WorldLocation) const;

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Grid")
	FVector GridCellToWorldCenter(const FIntPoint& Cell, float WorldZ = 0.f) const;

	/**
	 * Snaps a world position to the center of the rotated footprint whose min-corner
	 * cell contains WorldLocation.
	 */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Grid")
	FVector SnapToHavenGrid(const FVector& WorldLocation, const FIntPoint& FootprintSize, int32 RotationSteps45) const;

	/**
	 * Computes the axis-aligned occupied tile footprint for a base footprint rotated
	 * in 45-degree increments [0..7]. Diagonal steps (1, 3, 5, 7) use a conservative
	 * bounding square so adjacent buildings cannot clip into rotated corners.
	 */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Grid")
	FIntPoint GetRotatedFootprint(const FIntPoint& BaseFootprint, int32 RotationSteps45) const;

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Grid", meta = (AutoCreateRefTerm = "IgnoredInstanceId"))
	bool CanPlaceBuilding(const FIntPoint& GridOrigin, const FIntPoint& BaseFootprint, int32 RotationSteps45, const FGuid& IgnoredInstanceId) const;

	/**
	 * Validates placement, assigns a new FGuid InstanceId, marks all occupied tiles,
	 * and outputs the record to pass into UHavenManagerSubsystem::RegisterPlacedBuilding.
	 */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Grid")
	bool TryRegisterBuilding(
		const FPrimaryAssetId& BuildingAssetId,
		const FIntPoint& GridOrigin,
		const FIntPoint& BaseFootprint,
		int32 RotationSteps45,
		float WorldZ,
		FPlacedBuildingRecord& OutRecord);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Grid")
	bool UnregisterBuilding(const FGuid& InstanceId);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Grid")
	void RebuildFromRecords(const TArray<FPlacedBuildingRecord>& Records);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Grid")
	void ClearGrid();

	/**
	 * Computes total Haven Morale across all placed buildings with diminishing returns
	 * per duplicate BuildingAssetId to reward cozy architectural variety.
	 */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Morale")
	float ComputeHavenMorale(const TMap<FPrimaryAssetId, float>& ComfortValueByBuildingId) const;

private:
	static int32 NormalizeRotationSteps45(int32 RotationSteps45);
	static FIntPoint ClampFootprint(const FIntPoint& BaseFootprint);
	void MarkCells(const FIntPoint& GridOrigin, const FIntPoint& RotatedFootprint, const FGuid& InstanceId);
};
