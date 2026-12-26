// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Math/IntPoint.h"
#include "UObject/PrimaryAssetId.h"
#include "UObject/SoftObjectPtr.h"
#include "Data/DrillHavenTypes.h"
#include "BuildingDataAsset.generated.h"

class AActor;
class UStaticMesh;

/**
 * Primary Data Asset describing a placeable Haven crater building or decor piece.
 * PrimaryAssetType: "Building".
 */
UCLASS(BlueprintType)
class DRILLHAVEN_API UBuildingDataAsset : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	static FPrimaryAssetType GetAssetType() { return FPrimaryAssetType(TEXT("Building")); }

	virtual FPrimaryAssetId GetPrimaryAssetId() const override
	{
		return FPrimaryAssetId(GetAssetType(), GetFName());
	}

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building")
	FText DisplayName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building", meta = (MultiLine = true))
	FText Description;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building")
	EBuildingCategory Category = EBuildingCategory::CozyDecor;

	/** Unrotated base footprint size in grid tiles (1 tile = 100 cm by default). */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building|Placement", meta = (ClampMin = "1"))
	FIntPoint FootprintSize = FIntPoint(1, 1);

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building|Placement")
	bool bAllow45DegreeRotation = true;

	/** Base Haven Morale contribution before diminishing returns for duplicates. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building|Cozy", meta = (ClampMin = "0.0"))
	float CozyComfortValue = 10.f;

	/** Radius (cm) for cozy aura visuals or villager comfort checks. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building|Cozy", meta = (ClampMin = "0.0"))
	float CozyComfortRadiusCm = 400.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building|Cost")
	TArray<FItemCost> BuildCosts;

	/** Actor Blueprint spawned when placed in the Haven level. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building|Visuals")
	TSoftClassPtr<AActor> BuildingActorClass;

	/** Ghost/hologram static mesh displayed during grid placement preview. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Building|Visuals")
	TSoftObjectPtr<UStaticMesh> PreviewMesh;
};
