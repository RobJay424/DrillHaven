// Copyright (c) DrillHaven. All Rights Reserved.

#include "Combat/SpiralComponent.h"

#include "Core/HavenManagerSubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"

USpiralComponent::USpiralComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void USpiralComponent::BeginPlay()
{
	Super::BeginPlay();

	if (bAutoInitializeOnBeginPlay)
	{
		InitializeFromHavenSubsystem();
	}
	else
	{
		CurrentTier = EvaluateTier(CurrentSpiral);
		UpdateMaterialParameterCollection();
	}
}

void USpiralComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (CurrentSpiral <= 0.f || BaseDecayRatePerSecond <= 0.f)
	{
		return;
	}

	TimeSinceLastGain += DeltaTime;
	if (TimeSinceLastGain < DecayDelaySeconds)
	{
		return;
	}

	const float DecayAmount = BaseDecayRatePerSecond * CachedDecayMultiplier * DeltaTime;
	SetSpiralInternal(CurrentSpiral - DecayAmount);
}

void USpiralComponent::InitializeFromHavenSubsystem()
{
	float StartingSpiral = 0.f;
	CachedSpiralGainMultiplier = 1.f;
	CachedDecayMultiplier = 1.f;
	TimeSinceLastGain = 0.f;

	if (UWorld* World = GetWorld())
	{
		if (UGameInstance* GameInstance = World->GetGameInstance())
		{
			if (const UHavenManagerSubsystem* HavenSubsystem = GameInstance->GetSubsystem<UHavenManagerSubsystem>())
			{
				const FActiveMealBuff MealBuff = HavenSubsystem->GetActiveMealBuff();
				CachedSpiralGainMultiplier = FMath::Max(0.1f, MealBuff.SpiralGainMultiplier);
				CachedDecayMultiplier = FMath::Max(0.f, HavenSubsystem->GetSpiralDecayMultiplier());
				StartingSpiral = HavenSubsystem->GetStartingSpiralBonus();
			}
		}
	}

	SetSpiralInternal(StartingSpiral, true);
	UpdateMaterialParameterCollection();
}

void USpiralComponent::AddSpiral(float RawAmount)
{
	if (RawAmount <= 0.f)
	{
		return;
	}

	TimeSinceLastGain = 0.f;
	const float ScaledAmount = RawAmount * CachedSpiralGainMultiplier;
	SetSpiralInternal(CurrentSpiral + ScaledAmount);
}

bool USpiralComponent::CanTriggerGigaDrill() const
{
	return CurrentSpiral >= OverdriveThreshold;
}

bool USpiralComponent::ConsumeGigaDrill()
{
	if (!CanTriggerGigaDrill())
	{
		return false;
	}

	TimeSinceLastGain = 0.f;
	const float AftershockTarget = FMath::Clamp(GigaDrillAftershockValue, 0.f, MaxSpiral);
	SetSpiralInternal(AftershockTarget, true);
	OnGigaDrillTriggered.Broadcast();
	return true;
}

float USpiralComponent::GetNormalizedSpiral() const
{
	return FMath::Clamp(CurrentSpiral / 100.f, 0.f, MaxSpiral / 100.f);
}

bool USpiralComponent::ShouldLockCanopy() const
{
	return CurrentTier >= ESpiralTier::Spark;
}

ESpiralTier USpiralComponent::EvaluateTier(float SpiralValue) const
{
	if (SpiralValue >= OverdriveThreshold)
	{
		return ESpiralTier::Overdrive;
	}
	if (SpiralValue >= BlazingThreshold)
	{
		return ESpiralTier::Blazing;
	}
	if (SpiralValue >= SparkThreshold)
	{
		return ESpiralTier::Spark;
	}
	return ESpiralTier::Dormant;
}

void USpiralComponent::SetSpiralInternal(float NewValue, bool bForceBroadcast)
{
	const float Clamped = FMath::Clamp(NewValue, 0.f, MaxSpiral);
	const bool bValueChanged = !FMath::IsNearlyEqual(CurrentSpiral, Clamped);

	if (!bValueChanged && !bForceBroadcast)
	{
		return;
	}

	const ESpiralTier OldTier = CurrentTier;
	CurrentSpiral = Clamped;
	CurrentTier = EvaluateTier(CurrentSpiral);

	UpdateMaterialParameterCollection();
	OnSpiralValueChanged.Broadcast(CurrentSpiral, GetNormalizedSpiral());

	if (OldTier != CurrentTier)
	{
		OnSpiralTierChanged.Broadcast(OldTier, CurrentTier);
	}
}

void USpiralComponent::UpdateMaterialParameterCollection()
{
	if (!SpiralMPC)
	{
		return;
	}

	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	if (!SpiralValueParamName.IsNone())
	{
		UKismetMaterialLibrary::SetScalarParameterValue(World, SpiralMPC, SpiralValueParamName, CurrentSpiral);
	}

	if (!SpiralTierParamName.IsNone())
	{
		UKismetMaterialLibrary::SetScalarParameterValue(World, SpiralMPC, SpiralTierParamName, static_cast<float>(CurrentTier));
	}
}
