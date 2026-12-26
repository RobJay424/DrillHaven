// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "HealthPostureComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnHealthChanged, float, NewHealth, float, MaxHealth);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnPostureChanged, float, NewPosture, float, MaxPosture);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnSecondWindTriggered);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnPostureBroken);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnPostureRecovered);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnCombatDeath);

/**
 * Shared Health, Posture, Stagger, and Cockpit Second Wind component.
 * Used by both the player pocket-mech (bReadMealBuffFromHaven = true) and
 * enemy Beast-Machines (bReadMealBuffFromHaven = false).
 */
UCLASS(ClassGroup = (DrillHaven), meta = (BlueprintSpawnableComponent))
class DRILLHAVEN_API UHealthPostureComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UHealthPostureComponent();

	// -- Events --

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Vitals|Events")
	FOnHealthChanged OnHealthChanged;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Vitals|Events")
	FOnPostureChanged OnPostureChanged;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Vitals|Events")
	FOnSecondWindTriggered OnSecondWindTriggered;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Vitals|Events")
	FOnPostureBroken OnPostureBroken;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Vitals|Events")
	FOnPostureRecovered OnPostureRecovered;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Vitals|Events")
	FOnCombatDeath OnCombatDeath;

	// -- Configuration --

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config", meta = (ClampMin = "1.0"))
	float BaseMaxHealth = 100.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config", meta = (ClampMin = "1.0"))
	float MaxPosture = 100.f;

	/** Fraction of MaxHealth restored when Cockpit Second Wind triggers (default 35%). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config", meta = (ClampMin = "0.05", ClampMax = "1.0"))
	float SecondWindReviveFraction = 0.35f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config", meta = (ClampMin = "0.0"))
	float PostureRecoveryDelaySeconds = 2.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config", meta = (ClampMin = "0.0"))
	float PostureRecoveryRatePerSecond = 25.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config", meta = (ClampMin = "0.1"))
	float StaggerDurationSeconds = 2.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config")
	bool bAutoInitializeOnBeginPlay = true;

	/** Keep true on the player mech; set false on enemies so meal buffs are never inherited. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "DrillHaven|Vitals|Config")
	bool bReadMealBuffFromHaven = true;

	// -- Runtime API --

	/** Resets vitals and applies active meal BonusMaxHealth / Second Wind from UHavenManagerSubsystem when enabled. */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Vitals")
	void InitializeFromHavenSubsystem();

	/** Applies health and posture damage, handling Cockpit Second Wind revive and Posture Break. */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Vitals")
	void ApplyCombatDamage(float HealthDamage, float PostureDamage = 0.f);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Vitals")
	void Heal(float Amount);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Vitals")
	void ResetPosture();

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	float GetHealthPercent() const;

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	float GetPosturePercent() const;

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	bool IsAlive() const { return !bIsDead; }

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	bool IsStaggered() const { return bIsStaggered; }

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	bool CanTriggerSecondWind() const { return bHasSecondWind && !bSecondWindConsumed; }

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	float GetMaxHealth() const { return MaxHealth; }

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	float GetCurrentHealth() const { return CurrentHealth; }

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Vitals")
	float GetCurrentPosture() const { return CurrentPosture; }

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Vitals")
	float MaxHealth = 100.f;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Vitals")
	float CurrentHealth = 100.f;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Vitals")
	float CurrentPosture = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Vitals")
	bool bIsStaggered = false;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Vitals")
	bool bIsDead = false;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Vitals")
	bool bHasSecondWind = false;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Vitals")
	bool bSecondWindConsumed = false;

private:
	float TimeSincePostureHit = 0.f;
	float StaggerTimeRemaining = 0.f;
};
