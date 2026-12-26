// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Data/DrillHavenTypes.h"
#include "SpiralComponent.generated.h"

class UMaterialParameterCollection;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnSpiralValueChanged, float, NewSpiral, float, NormalizedSpiral);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnSpiralTierChanged, ESpiralTier, OldTier, ESpiralTier, NewTier);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnGigaDrillTriggered);

/**
 * Custom lightweight momentum/energy component for DrillHaven (replaces GAS).
 * Tracks Spiral from 0..300 across four tiers (Dormant, Spark, Blazing, Overdrive),
 * applies meal & Haven morale modifiers, drives an optional MPC for shaders,
 * and exposes normalized 0.0..3.0 output for MetaSounds.
 */
UCLASS(ClassGroup = (DrillHaven), meta = (BlueprintSpawnableComponent))
class DRILLHAVEN_API USpiralComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	USpiralComponent();

	// -- Events --

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Spiral|Events")
	FOnSpiralValueChanged OnSpiralValueChanged;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Spiral|Events")
	FOnSpiralTierChanged OnSpiralTierChanged;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Spiral|Events")
	FOnGigaDrillTriggered OnGigaDrillTriggered;

	// -- Configuration --

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config", meta = (ClampMin = "1.0"))
	float MaxSpiral = 300.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config", meta = (ClampMin = "0.0"))
	float SparkThreshold = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config", meta = (ClampMin = "0.0"))
	float BlazingThreshold = 200.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config", meta = (ClampMin = "0.0"))
	float OverdriveThreshold = 300.f;

	/** Spiral level dropped to after triggering Giga-Drill (Spark tier Aftershock). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config", meta = (ClampMin = "0.0"))
	float GigaDrillAftershockValue = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config", meta = (ClampMin = "0.0"))
	float DecayDelaySeconds = 4.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config", meta = (ClampMin = "0.0"))
	float BaseDecayRatePerSecond = 8.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Config")
	bool bAutoInitializeOnBeginPlay = true;

	// -- Visuals (Optional MPC) --

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Visuals")
	TObjectPtr<UMaterialParameterCollection> SpiralMPC = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Visuals")
	FName SpiralValueParamName = TEXT("SpiralValue");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Spiral|Visuals")
	FName SpiralTierParamName = TEXT("SpiralTier");

	// -- Runtime API --

	/** Pulls starting Spiral bonus, morale decay multiplier, and meal gain multiplier from UHavenManagerSubsystem. */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Spiral")
	void InitializeFromHavenSubsystem();

	/** Adds Spiral scaled by the cached meal buff multiplier and resets the decay grace timer. */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Spiral")
	void AddSpiral(float RawAmount);

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Spiral")
	bool CanTriggerGigaDrill() const;

	/** Consumes Overdrive to fire Giga-Drill Break and drops to GigaDrillAftershockValue (100.f / Spark). */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Spiral")
	bool ConsumeGigaDrill();

	/** Returns Spiral scaled to 0.0..3.0 (1.0 per tier) for MetaSounds and VFX curves. */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Spiral")
	float GetNormalizedSpiral() const;

	/** Returns true when Spiral energy is at Spark tier or higher (dome canopy snaps shut). */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Spiral")
	bool ShouldLockCanopy() const;

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Spiral")
	float GetCurrentSpiral() const { return CurrentSpiral; }

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Spiral")
	ESpiralTier GetCurrentTier() const { return CurrentTier; }

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Spiral")
	float CurrentSpiral = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Spiral")
	ESpiralTier CurrentTier = ESpiralTier::Dormant;

private:
	ESpiralTier EvaluateTier(float SpiralValue) const;
	void SetSpiralInternal(float NewValue, bool bForceBroadcast = false);
	void UpdateMaterialParameterCollection();

	float TimeSinceLastGain = 0.f;
	float CachedSpiralGainMultiplier = 1.f;
	float CachedDecayMultiplier = 1.f;
};
