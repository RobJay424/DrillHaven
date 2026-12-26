// Copyright (c) DrillHaven. All Rights Reserved.

#include "Combat/HealthPostureComponent.h"

#include "Core/HavenManagerSubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

UHealthPostureComponent::UHealthPostureComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UHealthPostureComponent::BeginPlay()
{
	Super::BeginPlay();

	if (bAutoInitializeOnBeginPlay)
	{
		InitializeFromHavenSubsystem();
	}
	else
	{
		MaxHealth = FMath::Max(1.f, BaseMaxHealth);
		CurrentHealth = FMath::Clamp(CurrentHealth, 0.f, MaxHealth);
	}
}

void UHealthPostureComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (bIsDead)
	{
		return;
	}

	if (bIsStaggered)
	{
		StaggerTimeRemaining -= DeltaTime;
		if (StaggerTimeRemaining <= 0.f)
		{
			bIsStaggered = false;
			StaggerTimeRemaining = 0.f;
			CurrentPosture = 0.f;
			TimeSincePostureHit = 0.f;
			OnPostureChanged.Broadcast(CurrentPosture, MaxPosture);
			OnPostureRecovered.Broadcast();
		}
		return;
	}

	if (CurrentPosture > 0.f && PostureRecoveryRatePerSecond > 0.f)
	{
		TimeSincePostureHit += DeltaTime;
		if (TimeSincePostureHit >= PostureRecoveryDelaySeconds)
		{
			const float NewPosture = FMath::Max(0.f, CurrentPosture - PostureRecoveryRatePerSecond * DeltaTime);
			if (!FMath::IsNearlyEqual(CurrentPosture, NewPosture))
			{
				CurrentPosture = NewPosture;
				OnPostureChanged.Broadcast(CurrentPosture, MaxPosture);
			}
		}
	}
}

void UHealthPostureComponent::InitializeFromHavenSubsystem()
{
	float BonusMaxHP = 0.f;
	bHasSecondWind = false;
	bSecondWindConsumed = false;

	if (bReadMealBuffFromHaven)
	{
		if (UWorld* World = GetWorld())
		{
			if (UGameInstance* GameInstance = World->GetGameInstance())
			{
				if (const UHavenManagerSubsystem* HavenSubsystem = GameInstance->GetSubsystem<UHavenManagerSubsystem>())
				{
					const FActiveMealBuff MealBuff = HavenSubsystem->GetActiveMealBuff();
					BonusMaxHP = FMath::Max(0.f, MealBuff.BonusMaxHealth);
					bHasSecondWind = MealBuff.bHasCockpitSecondWind;
					bSecondWindConsumed = MealBuff.bSecondWindConsumed;
				}
			}
		}
	}

	MaxHealth = FMath::Max(1.f, BaseMaxHealth + BonusMaxHP);
	CurrentHealth = MaxHealth;
	CurrentPosture = 0.f;
	bIsStaggered = false;
	bIsDead = false;
	TimeSincePostureHit = 0.f;
	StaggerTimeRemaining = 0.f;

	OnHealthChanged.Broadcast(CurrentHealth, MaxHealth);
	OnPostureChanged.Broadcast(CurrentPosture, MaxPosture);
}

void UHealthPostureComponent::ApplyCombatDamage(float HealthDamage, float PostureDamage)
{
	if (bIsDead || (HealthDamage <= 0.f && PostureDamage <= 0.f))
	{
		return;
	}

	if (HealthDamage > 0.f)
	{
		CurrentHealth = FMath::Max(0.f, CurrentHealth - HealthDamage);

		if (CurrentHealth <= 0.f)
		{
			if (CanTriggerSecondWind())
			{
				bSecondWindConsumed = true;
				if (bReadMealBuffFromHaven)
				{
					if (UWorld* World = GetWorld())
					{
						if (UGameInstance* GameInstance = World->GetGameInstance())
						{
							if (UHavenManagerSubsystem* HavenSubsystem = GameInstance->GetSubsystem<UHavenManagerSubsystem>())
							{
								HavenSubsystem->MarkSecondWindConsumed();
							}
						}
					}
				}

				CurrentHealth = FMath::Clamp(MaxHealth * SecondWindReviveFraction, 1.f, MaxHealth);
				CurrentPosture = 0.f;
				bIsStaggered = false;
				TimeSincePostureHit = 0.f;
				StaggerTimeRemaining = 0.f;

				OnHealthChanged.Broadcast(CurrentHealth, MaxHealth);
				OnPostureChanged.Broadcast(CurrentPosture, MaxPosture);
				OnSecondWindTriggered.Broadcast();
				return;
			}

			bIsDead = true;
			OnHealthChanged.Broadcast(CurrentHealth, MaxHealth);
			OnCombatDeath.Broadcast();
			return;
		}

		OnHealthChanged.Broadcast(CurrentHealth, MaxHealth);
	}

	if (PostureDamage > 0.f && !bIsStaggered)
	{
		TimeSincePostureHit = 0.f;
		const float SafeMaxPosture = FMath::Max(1.f, MaxPosture);
		CurrentPosture = FMath::Clamp(CurrentPosture + PostureDamage, 0.f, SafeMaxPosture);
		OnPostureChanged.Broadcast(CurrentPosture, SafeMaxPosture);

		if (CurrentPosture >= SafeMaxPosture)
		{
			bIsStaggered = true;
			StaggerTimeRemaining = FMath::Max(0.1f, StaggerDurationSeconds);
			OnPostureBroken.Broadcast();
		}
	}
}

void UHealthPostureComponent::Heal(float Amount)
{
	if (bIsDead || Amount <= 0.f)
	{
		return;
	}

	const float NewHealth = FMath::Clamp(CurrentHealth + Amount, 0.f, MaxHealth);
	if (!FMath::IsNearlyEqual(CurrentHealth, NewHealth))
	{
		CurrentHealth = NewHealth;
		OnHealthChanged.Broadcast(CurrentHealth, MaxHealth);
	}
}

void UHealthPostureComponent::ResetPosture()
{
	const bool bWasActive = bIsStaggered || CurrentPosture > 0.f;
	bIsStaggered = false;
	StaggerTimeRemaining = 0.f;
	CurrentPosture = 0.f;
	TimeSincePostureHit = 0.f;

	if (bWasActive)
	{
		OnPostureChanged.Broadcast(CurrentPosture, MaxPosture);
	}
}

float UHealthPostureComponent::GetHealthPercent() const
{
	return MaxHealth > 0.f ? FMath::Clamp(CurrentHealth / MaxHealth, 0.f, 1.f) : 0.f;
}

float UHealthPostureComponent::GetPosturePercent() const
{
	return MaxPosture > 0.f ? FMath::Clamp(CurrentPosture / MaxPosture, 0.f, 1.f) : 0.f;
}
