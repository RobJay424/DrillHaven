// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameplayTagContainer.h"
#include "UObject/PrimaryAssetId.h"
#include "UObject/SoftObjectPtr.h"
#include "Data/DrillHavenTypes.h"
#include "VillagerDataAsset.generated.h"

class UTexture2D;

/**
 * Primary Data Asset defining a recruitable Haven villager, their preferred
 * SmartObject activity tag, favorite gifts, and expedition cheer perk.
 * PrimaryAssetType: "Villager".
 */
UCLASS(BlueprintType)
class DRILLHAVEN_API UVillagerDataAsset : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	static FPrimaryAssetType GetAssetType() { return FPrimaryAssetType(TEXT("Villager")); }

	virtual FPrimaryAssetId GetPrimaryAssetId() const override
	{
		return FPrimaryAssetId(GetAssetType(), GetFName());
	}

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager")
	FText VillagerName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager")
	FText RoleTitle;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager")
	TSoftObjectPtr<UTexture2D> Portrait;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager|Preferences", meta = (AllowedTypes = "Item"))
	TArray<FPrimaryAssetId> FavoriteItemIds;

	/** Matches Haven.Activity.* native gameplay tags for cozy idle routines. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager|Preferences", meta = (Categories = "Haven.Activity"))
	FGameplayTag PreferredActivityTag;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager|CheerPerk")
	FText CheerPerkName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager|CheerPerk", meta = (MultiLine = true))
	FText CheerPerkDescription;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Villager|CheerPerk")
	ESpiralTier CheerMinSpiralTier = ESpiralTier::Spark;
};
