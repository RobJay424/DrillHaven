// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "UObject/PrimaryAssetId.h"
#include "UObject/SoftObjectPtr.h"
#include "Data/DrillHavenTypes.h"
#include "MechPartDataAsset.generated.h"

class USkeletalMesh;
class UStaticMesh;

/**
 * Primary Data Asset describing a modular pocket-mech attachment.
 * Maps EMechSlotType to the chassis skeletal mesh sockets:
 * Socket_ShoulderDrum_R, Socket_ShoulderDrum_L, Socket_BackCore,
 * Socket_ForeheadCore, Socket_Canopy.
 * PrimaryAssetType: "MechPart".
 */
UCLASS(BlueprintType)
class DRILLHAVEN_API UMechPartDataAsset : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	static FPrimaryAssetType GetAssetType() { return FPrimaryAssetType(TEXT("MechPart")); }

	virtual FPrimaryAssetId GetPrimaryAssetId() const override
	{
		return FPrimaryAssetId(GetAssetType(), GetFName());
	}

	/** Returns the canonical chassis socket name for a given attachment slot. */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|MechPart")
	static FName GetDefaultSocketNameForSlot(EMechSlotType InSlotType)
	{
		switch (InSlotType)
		{
		case EMechSlotType::RightShoulderDrum:
			return FName(TEXT("Socket_ShoulderDrum_R"));
		case EMechSlotType::LeftShoulderDrum:
			return FName(TEXT("Socket_ShoulderDrum_L"));
		case EMechSlotType::BackPod:
			return FName(TEXT("Socket_BackCore"));
		case EMechSlotType::ForeheadCore:
			return FName(TEXT("Socket_ForeheadCore"));
		case EMechSlotType::CanopyDome:
			return FName(TEXT("Socket_Canopy"));
		default:
			return NAME_None;
		}
	}

	/** Returns AttachSocketName if explicitly overridden, otherwise the canonical slot socket. */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|MechPart")
	FName GetAttachSocketName() const
	{
		return AttachSocketName.IsNone() ? GetDefaultSocketNameForSlot(SlotType) : AttachSocketName;
	}

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart")
	FText DisplayName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart", meta = (MultiLine = true))
	FText Description;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Attachment")
	EMechSlotType SlotType = EMechSlotType::RightShoulderDrum;

	/** Leave as None to use the canonical socket for SlotType. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Attachment")
	FName AttachSocketName = NAME_None;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Visuals")
	TSoftObjectPtr<UStaticMesh> PartMesh;

	/** Optional animated mesh (e.g., spinning drill or articulated thruster) used instead of PartMesh. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Visuals")
	TSoftObjectPtr<USkeletalMesh> OptionalSkeletalMesh;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Stats")
	float BonusDamage = 0.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Stats")
	float BonusPostureDamage = 0.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Stats", meta = (ClampMin = "0.1"))
	float SpiralGainMultiplier = 1.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Stats")
	float BonusMaxHealth = 0.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Stats", meta = (ClampMin = "0.1"))
	float DashSpeedMultiplier = 1.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "MechPart|Cost")
	TArray<FItemCost> CraftCosts;
};
