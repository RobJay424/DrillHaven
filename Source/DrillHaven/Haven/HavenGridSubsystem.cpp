// Copyright (c) DrillHaven. All Rights Reserved.

#include "Haven/HavenGridSubsystem.h"

#include "Math/UnrealMathUtility.h"

FIntPoint UHavenGridSubsystem::WorldToGridCell(const FVector& WorldLocation) const
{
	const float SafeTileSize = FMath::Max(1.f, TileSizeCm);
	return FIntPoint(
		FMath::FloorToInt(WorldLocation.X / SafeTileSize),
		FMath::FloorToInt(WorldLocation.Y / SafeTileSize));
}

FVector UHavenGridSubsystem::GridCellToWorldCenter(const FIntPoint& Cell, float WorldZ) const
{
	const float SafeTileSize = FMath::Max(1.f, TileSizeCm);
	return FVector(
		(static_cast<float>(Cell.X) + 0.5f) * SafeTileSize,
		(static_cast<float>(Cell.Y) + 0.5f) * SafeTileSize,
		WorldZ);
}

FVector UHavenGridSubsystem::SnapToHavenGrid(const FVector& WorldLocation, const FIntPoint& FootprintSize, int32 RotationSteps45) const
{
	const float SafeTileSize = FMath::Max(1.f, TileSizeCm);
	const FIntPoint OriginCell = WorldToGridCell(WorldLocation);
	const FIntPoint Rotated = GetRotatedFootprint(FootprintSize, RotationSteps45);

	return FVector(
		(static_cast<float>(OriginCell.X) + static_cast<float>(Rotated.X) * 0.5f) * SafeTileSize,
		(static_cast<float>(OriginCell.Y) + static_cast<float>(Rotated.Y) * 0.5f) * SafeTileSize,
		WorldLocation.Z);
}

FIntPoint UHavenGridSubsystem::GetRotatedFootprint(const FIntPoint& BaseFootprint, int32 RotationSteps45) const
{
	const FIntPoint Clamped = ClampFootprint(BaseFootprint);
	const int32 Step = NormalizeRotationSteps45(RotationSteps45);

	if (Step == 0 || Step == 4)
	{
		return Clamped;
	}

	if (Step == 2 || Step == 6)
	{
		return FIntPoint(Clamped.Y, Clamped.X);
	}

	// Conservative axis-aligned bounding square for 45-degree diagonal placements.
	const int32 DiagTiles = FMath::Max(1, FMath::CeilToInt(static_cast<float>(Clamped.X + Clamped.Y) * UE_INV_SQRT_2));
	return FIntPoint(DiagTiles, DiagTiles);
}

bool UHavenGridSubsystem::CanPlaceBuilding(
	const FIntPoint& GridOrigin,
	const FIntPoint& BaseFootprint,
	int32 RotationSteps45,
	const FGuid& IgnoredInstanceId) const
{
	const FIntPoint Rotated = GetRotatedFootprint(BaseFootprint, RotationSteps45);

	for (int32 Dy = 0; Dy < Rotated.Y; ++Dy)
	{
		for (int32 Dx = 0; Dx < Rotated.X; ++Dx)
		{
			const FIntPoint Cell(GridOrigin.X + Dx, GridOrigin.Y + Dy);
			if (const FGuid* Occupant = CellOccupancy.Find(Cell))
			{
				if (!IgnoredInstanceId.IsValid() || *Occupant != IgnoredInstanceId)
				{
					return false;
				}
			}
		}
	}

	return true;
}

bool UHavenGridSubsystem::TryRegisterBuilding(
	const FPrimaryAssetId& BuildingAssetId,
	const FIntPoint& GridOrigin,
	const FIntPoint& BaseFootprint,
	int32 RotationSteps45,
	float WorldZ,
	FPlacedBuildingRecord& OutRecord)
{
	if (!BuildingAssetId.IsValid())
	{
		return false;
	}

	const FIntPoint ClampedBase = ClampFootprint(BaseFootprint);
	const int32 NormalizedStep = NormalizeRotationSteps45(RotationSteps45);
	if (!CanPlaceBuilding(GridOrigin, ClampedBase, NormalizedStep, FGuid()))
	{
		return false;
	}

	const FGuid NewId = FGuid::NewGuid();
	const FIntPoint Rotated = GetRotatedFootprint(ClampedBase, NormalizedStep);

	OutRecord.InstanceId = NewId;
	OutRecord.BuildingAssetId = BuildingAssetId;
	OutRecord.GridOrigin = GridOrigin;
	OutRecord.FootprintSize = ClampedBase;
	OutRecord.RotationSteps45 = NormalizedStep;
	OutRecord.WorldZ = WorldZ;

	RecordsById.Add(NewId, OutRecord);
	MarkCells(GridOrigin, Rotated, NewId);
	return true;
}

bool UHavenGridSubsystem::UnregisterBuilding(const FGuid& InstanceId)
{
	if (!InstanceId.IsValid())
	{
		return false;
	}

	FPlacedBuildingRecord RemovedRecord;
	if (!RecordsById.RemoveAndCopyValue(InstanceId, RemovedRecord))
	{
		return false;
	}

	const FIntPoint Rotated = GetRotatedFootprint(RemovedRecord.FootprintSize, RemovedRecord.RotationSteps45);
	for (int32 Dy = 0; Dy < Rotated.Y; ++Dy)
	{
		for (int32 Dx = 0; Dx < Rotated.X; ++Dx)
		{
			const FIntPoint Cell(RemovedRecord.GridOrigin.X + Dx, RemovedRecord.GridOrigin.Y + Dy);
			if (const FGuid* Occupant = CellOccupancy.Find(Cell))
			{
				if (*Occupant == InstanceId)
				{
					CellOccupancy.Remove(Cell);
				}
			}
		}
	}

	return true;
}

void UHavenGridSubsystem::RebuildFromRecords(const TArray<FPlacedBuildingRecord>& Records)
{
	ClearGrid();

	for (const FPlacedBuildingRecord& Record : Records)
	{
		if (!Record.InstanceId.IsValid() || !Record.BuildingAssetId.IsValid())
		{
			UE_LOG(LogTemp, Warning, TEXT("UHavenGridSubsystem::RebuildFromRecords skipped invalid building record."));
			continue;
		}

		if (RecordsById.Contains(Record.InstanceId))
		{
			UE_LOG(LogTemp, Warning, TEXT("UHavenGridSubsystem::RebuildFromRecords skipped duplicate InstanceId %s."), *Record.InstanceId.ToString());
			continue;
		}

		FPlacedBuildingRecord Sanitized = Record;
		Sanitized.FootprintSize = ClampFootprint(Record.FootprintSize);
		Sanitized.RotationSteps45 = NormalizeRotationSteps45(Record.RotationSteps45);

		if (!CanPlaceBuilding(Sanitized.GridOrigin, Sanitized.FootprintSize, Sanitized.RotationSteps45, FGuid()))
		{
			UE_LOG(LogTemp, Warning, TEXT("UHavenGridSubsystem::RebuildFromRecords skipped overlapping building %s."), *Sanitized.InstanceId.ToString());
			continue;
		}

		const FIntPoint Rotated = GetRotatedFootprint(Sanitized.FootprintSize, Sanitized.RotationSteps45);
		RecordsById.Add(Sanitized.InstanceId, Sanitized);
		MarkCells(Sanitized.GridOrigin, Rotated, Sanitized.InstanceId);
	}
}

void UHavenGridSubsystem::ClearGrid()
{
	CellOccupancy.Empty();
	RecordsById.Empty();
}

float UHavenGridSubsystem::ComputeHavenMorale(const TMap<FPrimaryAssetId, float>& ComfortValueByBuildingId) const
{
	TMap<FPrimaryAssetId, int32> InstanceCounts;
	float TotalMorale = 0.f;
	const float SafeDecay = FMath::Max(0.f, DuplicateComfortDecay);

	for (const TPair<FGuid, FPlacedBuildingRecord>& Pair : RecordsById)
	{
		const FPrimaryAssetId& AssetId = Pair.Value.BuildingAssetId;
		const float* BaseComfortPtr = ComfortValueByBuildingId.Find(AssetId);
		if (!BaseComfortPtr || *BaseComfortPtr <= 0.f)
		{
			continue;
		}

		int32& Count = InstanceCounts.FindOrAdd(AssetId);
		const float DiminishingFactor = 1.f / (1.f + SafeDecay * static_cast<float>(Count));
		TotalMorale += (*BaseComfortPtr) * DiminishingFactor;
		++Count;
	}

	return TotalMorale;
}

int32 UHavenGridSubsystem::NormalizeRotationSteps45(int32 RotationSteps45)
{
	return ((RotationSteps45 % 8) + 8) % 8;
}

FIntPoint UHavenGridSubsystem::ClampFootprint(const FIntPoint& BaseFootprint)
{
	return FIntPoint(FMath::Max(1, BaseFootprint.X), FMath::Max(1, BaseFootprint.Y));
}

void UHavenGridSubsystem::MarkCells(const FIntPoint& GridOrigin, const FIntPoint& RotatedFootprint, const FGuid& InstanceId)
{
	for (int32 Dy = 0; Dy < RotatedFootprint.Y; ++Dy)
	{
		for (int32 Dx = 0; Dx < RotatedFootprint.X; ++Dx)
		{
			CellOccupancy.Add(FIntPoint(GridOrigin.X + Dx, GridOrigin.Y + Dy), InstanceId);
		}
	}
}
