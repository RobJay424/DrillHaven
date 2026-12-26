// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "UObject/PrimaryAssetId.h"
#include "Data/DrillHavenTypes.h"
#include "MealRecipeDataAsset.generated.h"

/**
 * Primary Data Asset describing a cozy Haven meal cooked before an expedition.
 * Converts directly into an FActiveMealBuff via ToActiveMealBuff().
 * PrimaryAssetType: "MealRecipe".
 */
UCLASS(BlueprintType)
class DRILLHAVEN_API UMealRecipeDataAsset : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	static FPrimaryAssetType GetAssetType() { return FPrimaryAssetType(TEXT("MealRecipe")); }

	virtual FPrimaryAssetId GetPrimaryAssetId() const override
	{
		return FPrimaryAssetId(GetAssetType(), GetFName());
	}

	/** Builds a fresh runtime buff payload from this recipe definition. */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Meal")
	FActiveMealBuff ToActiveMealBuff() const
	{
		FActiveMealBuff Buff;
		Buff.MealRecipeId = GetPrimaryAssetId();
		Buff.SpiralGainMultiplier = SpiralGainMultiplier;
		Buff.DashCooldownMultiplier = DashCooldownMultiplier;
		Buff.BonusMaxHealth = BonusMaxHealth;
		Buff.bHasCockpitSecondWind = bGrantsCockpitSecondWind;
		Buff.bSecondWindConsumed = false;
		return Buff;
	}

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Meal")
	FText DisplayName;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Meal", meta = (MultiLine = true))
	FText Description;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Meal|Cost")
	TArray<FItemCost> Ingredients;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Meal|Buff", meta = (ClampMin = "0.1"))
	float SpiralGainMultiplier = 1.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Meal|Buff", meta = (ClampMin = "0.1"))
	float DashCooldownMultiplier = 1.f;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Meal|Buff", meta = (ClampMin = "0.0"))
	float BonusMaxHealth = 0.f;

	/** If true, grants a one-time revive at 35% Max Health on lethal damage. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Meal|Buff")
	bool bGrantsCockpitSecondWind = false;
};
