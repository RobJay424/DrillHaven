// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Math/Color.h"
#include "Math/IntPoint.h"
#include "Misc/Guid.h"
#include "UObject/PrimaryAssetId.h"
#include "DrillHavenTypes.generated.h"

/** Momentum tier driven by USpiralComponent (0..300 scale). */
UENUM(BlueprintType)
enum class ESpiralTier : uint8
{
	Dormant   = 0 UMETA(DisplayName = "Dormant"),
	Spark     = 1 UMETA(DisplayName = "Spark"),
	Blazing   = 2 UMETA(DisplayName = "Blazing"),
	Overdrive = 3 UMETA(DisplayName = "Overdrive")
};

/** Attachment slot on the pocket-mech chassis. */
UENUM(BlueprintType)
enum class EMechSlotType : uint8
{
	RightShoulderDrum = 0 UMETA(DisplayName = "Right Shoulder Drum"),
	LeftShoulderDrum  = 1 UMETA(DisplayName = "Left Shoulder Drum"),
	BackPod           = 2 UMETA(DisplayName = "Back Pod"),
	ForeheadCore      = 3 UMETA(DisplayName = "Forehead Core"),
	CanopyDome        = 4 UMETA(DisplayName = "Canopy Dome")
};

/** Facial expression state driven on the mech's visor/face material. */
UENUM(BlueprintType)
enum class EMechFaceMood : uint8
{
	Calm           = 0 UMETA(DisplayName = "Calm"),
	Happy          = 1 UMETA(DisplayName = "Happy"),
	CombatGlare    = 2 UMETA(DisplayName = "Combat Glare"),
	OverdriveShout = 3 UMETA(DisplayName = "Overdrive Shout")
};

/** Placement category for cozy scrap-haven buildings. */
UENUM(BlueprintType)
enum class EBuildingCategory : uint8
{
	FunctionalStation = 0 UMETA(DisplayName = "Functional Station"),
	CozyDecor         = 1 UMETA(DisplayName = "Cozy Decor"),
	Pathway           = 2 UMETA(DisplayName = "Pathway"),
	CropPlot          = 3 UMETA(DisplayName = "Crop Plot")
};

/** Single crafting or building ingredient requirement. */
USTRUCT(BlueprintType)
struct FItemCost
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Item", meta = (AllowedTypes = "Item"))
	FPrimaryAssetId ItemId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Item", meta = (ClampMin = "1"))
	int32 Quantity = 1;
};

/** Persistent or temporary expedition inventory stack. */
USTRUCT(BlueprintType)
struct FInventorySlot
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory", meta = (AllowedTypes = "Item"))
	FPrimaryAssetId ItemId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Inventory", meta = (ClampMin = "0"))
	int32 Quantity = 0;
};

/**
 * Serialized placement record for a building in the Haven crater.
 * FootprintSize stores the unrotated base grid footprint; UHavenGridSubsystem
 * computes occupied cells using GetRotatedFootprint(FootprintSize, RotationSteps45).
 */
USTRUCT(BlueprintType)
struct FPlacedBuildingRecord
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haven")
	FGuid InstanceId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haven", meta = (AllowedTypes = "Building"))
	FPrimaryAssetId BuildingAssetId;

	/** Minimum-corner grid cell of the building footprint. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haven")
	FIntPoint GridOrigin = FIntPoint(0, 0);

	/** Unrotated base footprint measured in grid tiles. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haven")
	FIntPoint FootprintSize = FIntPoint(1, 1);

	/** Rotation in 45-degree increments [0..7]. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haven", meta = (ClampMin = "0", ClampMax = "7"))
	int32 RotationSteps45 = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Haven")
	float WorldZ = 0.f;
};

/** Equipped modular parts and paint scheme for the pocket-mech. */
USTRUCT(BlueprintType)
struct FMechLoadout
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mech", meta = (AllowedTypes = "MechPart"))
	FPrimaryAssetId RightArmId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mech", meta = (AllowedTypes = "MechPart"))
	FPrimaryAssetId LeftArmId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mech", meta = (AllowedTypes = "MechPart"))
	FPrimaryAssetId BackPodId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mech", meta = (AllowedTypes = "MechPart"))
	FPrimaryAssetId ForeheadCoreId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mech", meta = (AllowedTypes = "MechPart"))
	FPrimaryAssetId CanopyId;

	/** Default rust-red chassis paint. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mech|Paint")
	FLinearColor PrimaryPaint = FLinearColor(0.76f, 0.24f, 0.16f, 1.f);

	/** Default weathered-ochre accent paint. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Mech|Paint")
	FLinearColor AccentPaint = FLinearColor(0.88f, 0.68f, 0.24f, 1.f);
};

/** Runtime buff granted by eating a cooked Haven meal before an expedition. */
USTRUCT(BlueprintType)
struct FActiveMealBuff
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Meal", meta = (AllowedTypes = "MealRecipe"))
	FPrimaryAssetId MealRecipeId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Meal", meta = (ClampMin = "0.1"))
	float SpiralGainMultiplier = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Meal", meta = (ClampMin = "0.1"))
	float DashCooldownMultiplier = 1.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Meal", meta = (ClampMin = "0.0"))
	float BonusMaxHealth = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Meal")
	bool bHasCockpitSecondWind = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Meal")
	bool bSecondWindConsumed = false;
};

/** Persistent recruitment and friendship bond state for a Haven villager. */
USTRUCT(BlueprintType)
struct FVillagerProgress
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Villager", meta = (AllowedTypes = "Villager"))
	FPrimaryAssetId VillagerId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Villager")
	bool bRecruited = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Villager", meta = (ClampMin = "0"))
	int32 BondPoints = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Villager", meta = (ClampMin = "0"))
	int32 BondLevel = 0;
};
