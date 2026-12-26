// Copyright (c) DrillHaven. All Rights Reserved.

#include "Core/HavenManagerSubsystem.h"

#include "Core/SpiralSaveGame.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	int32 AddToSlotArray(TArray<FInventorySlot>& Slots, const FPrimaryAssetId& ItemId, int32 Quantity)
	{
		if (!ItemId.IsValid() || Quantity <= 0)
		{
			return 0;
		}

		for (FInventorySlot& Slot : Slots)
		{
			if (Slot.ItemId == ItemId)
			{
				Slot.Quantity += Quantity;
				return Slot.Quantity;
			}
		}

		FInventorySlot NewSlot;
		NewSlot.ItemId = ItemId;
		NewSlot.Quantity = Quantity;
		Slots.Add(NewSlot);
		return NewSlot.Quantity;
	}
}

int32 UHavenManagerSubsystem::AddItem(FPrimaryAssetId ItemId, int32 Quantity)
{
	if (!ItemId.IsValid() || Quantity <= 0)
	{
		return GetItemCount(ItemId);
	}

	const int32 NewQuantity = AddToSlotArray(Inventory, ItemId, Quantity);
	OnInventoryChanged.Broadcast(ItemId, NewQuantity);
	return NewQuantity;
}

bool UHavenManagerSubsystem::RemoveItem(FPrimaryAssetId ItemId, int32 Quantity)
{
	if (!ItemId.IsValid() || Quantity <= 0)
	{
		return false;
	}

	for (int32 Index = 0; Index < Inventory.Num(); ++Index)
	{
		if (Inventory[Index].ItemId == ItemId)
		{
			if (Inventory[Index].Quantity < Quantity)
			{
				return false;
			}

			const int32 Remaining = Inventory[Index].Quantity - Quantity;
			if (Remaining <= 0)
			{
				Inventory.RemoveAt(Index);
			}
			else
			{
				Inventory[Index].Quantity = Remaining;
			}

			OnInventoryChanged.Broadcast(ItemId, FMath::Max(0, Remaining));
			return true;
		}
	}

	return false;
}

int32 UHavenManagerSubsystem::GetItemCount(FPrimaryAssetId ItemId) const
{
	if (!ItemId.IsValid())
	{
		return 0;
	}

	for (const FInventorySlot& Slot : Inventory)
	{
		if (Slot.ItemId == ItemId)
		{
			return Slot.Quantity;
		}
	}

	return 0;
}

bool UHavenManagerSubsystem::HasItems(const TArray<FItemCost>& Costs) const
{
	TMap<FPrimaryAssetId, int32> RequiredByItem;
	for (const FItemCost& Cost : Costs)
	{
		if (!Cost.ItemId.IsValid() || Cost.Quantity <= 0)
		{
			continue;
		}

		RequiredByItem.FindOrAdd(Cost.ItemId) += Cost.Quantity;
	}

	for (const TPair<FPrimaryAssetId, int32>& Pair : RequiredByItem)
	{
		if (GetItemCount(Pair.Key) < Pair.Value)
		{
			return false;
		}
	}

	return true;
}

bool UHavenManagerSubsystem::ConsumeItems(const TArray<FItemCost>& Costs)
{
	if (!HasItems(Costs))
	{
		return false;
	}

	TMap<FPrimaryAssetId, int32> RequiredByItem;
	for (const FItemCost& Cost : Costs)
	{
		if (!Cost.ItemId.IsValid() || Cost.Quantity <= 0)
		{
			continue;
		}

		RequiredByItem.FindOrAdd(Cost.ItemId) += Cost.Quantity;
	}

	for (const TPair<FPrimaryAssetId, int32>& Pair : RequiredByItem)
	{
		RemoveItem(Pair.Key, Pair.Value);
	}

	return true;
}

TArray<FInventorySlot> UHavenManagerSubsystem::GetInventory() const
{
	return Inventory;
}

int32 UHavenManagerSubsystem::AddExpeditionSalvage(FPrimaryAssetId ItemId, int32 Quantity)
{
	return AddToSlotArray(ExpeditionLoot, ItemId, Quantity);
}

void UHavenManagerSubsystem::CommitExpeditionLoot()
{
	if (ExpeditionLoot.Num() == 0)
	{
		return;
	}

	const TArray<FInventorySlot> LootCopy = MoveTemp(ExpeditionLoot);
	ExpeditionLoot.Reset();

	for (const FInventorySlot& Slot : LootCopy)
	{
		if (Slot.ItemId.IsValid() && Slot.Quantity > 0)
		{
			AddItem(Slot.ItemId, Slot.Quantity);
		}
	}
}

void UHavenManagerSubsystem::ClearExpeditionLoot()
{
	ExpeditionLoot.Reset();
}

TArray<FInventorySlot> UHavenManagerSubsystem::GetExpeditionLoot() const
{
	return ExpeditionLoot;
}

FMechLoadout UHavenManagerSubsystem::GetMechLoadout() const
{
	return EquippedLoadout;
}

void UHavenManagerSubsystem::SetMechLoadout(const FMechLoadout& NewLoadout)
{
	EquippedLoadout = NewLoadout;
	OnLoadoutChanged.Broadcast(EquippedLoadout);
}

void UHavenManagerSubsystem::ApplyMealBuff(const FActiveMealBuff& NewBuff)
{
	ActiveMealBuff = NewBuff;
	ActiveMealBuff.SpiralGainMultiplier = FMath::Max(0.1f, ActiveMealBuff.SpiralGainMultiplier);
	ActiveMealBuff.DashCooldownMultiplier = FMath::Max(0.1f, ActiveMealBuff.DashCooldownMultiplier);
	ActiveMealBuff.BonusMaxHealth = FMath::Max(0.f, ActiveMealBuff.BonusMaxHealth);
}

FActiveMealBuff UHavenManagerSubsystem::GetActiveMealBuff() const
{
	return ActiveMealBuff;
}

void UHavenManagerSubsystem::ClearMealBuff()
{
	ActiveMealBuff = FActiveMealBuff();
}

void UHavenManagerSubsystem::MarkSecondWindConsumed()
{
	if (ActiveMealBuff.bHasCockpitSecondWind)
	{
		ActiveMealBuff.bSecondWindConsumed = true;
	}
}

TArray<FPlacedBuildingRecord> UHavenManagerSubsystem::GetPlacedBuildings() const
{
	return PlacedBuildings;
}

bool UHavenManagerSubsystem::RegisterPlacedBuilding(const FPlacedBuildingRecord& Record)
{
	if (!Record.InstanceId.IsValid() || !Record.BuildingAssetId.IsValid())
	{
		UE_LOG(LogTemp, Warning, TEXT("UHavenManagerSubsystem::RegisterPlacedBuilding ignored record with invalid InstanceId or BuildingAssetId."));
		return false;
	}

	for (FPlacedBuildingRecord& Existing : PlacedBuildings)
	{
		if (Existing.InstanceId == Record.InstanceId)
		{
			Existing = Record;
			return true;
		}
	}

	PlacedBuildings.Add(Record);
	return true;
}

bool UHavenManagerSubsystem::RemovePlacedBuilding(const FGuid& InstanceId)
{
	if (!InstanceId.IsValid())
	{
		return false;
	}

	for (int32 Index = 0; Index < PlacedBuildings.Num(); ++Index)
	{
		if (PlacedBuildings[Index].InstanceId == InstanceId)
		{
			PlacedBuildings.RemoveAt(Index);
			return true;
		}
	}

	return false;
}

void UHavenManagerSubsystem::SetHavenMorale(float NewMorale)
{
	const float ClampedMorale = FMath::Max(0.f, NewMorale);
	if (!FMath::IsNearlyEqual(HavenMorale, ClampedMorale))
	{
		HavenMorale = ClampedMorale;
		OnMoraleChanged.Broadcast(HavenMorale);
	}
}

float UHavenManagerSubsystem::GetHavenMorale() const
{
	return HavenMorale;
}

float UHavenManagerSubsystem::GetStartingSpiralBonus() const
{
	const float Alpha = FMath::Clamp(HavenMorale / MoraleForMaxBonus, 0.f, 1.f);
	return Alpha * MaxStartingSpiralBonus;
}

float UHavenManagerSubsystem::GetSpiralDecayMultiplier() const
{
	const float Alpha = FMath::Clamp(HavenMorale / MoraleForMaxBonus, 0.f, 1.f);
	return FMath::Lerp(1.f, MinDecayMultiplier, Alpha);
}

void UHavenManagerSubsystem::RecruitVillager(FPrimaryAssetId VillagerId)
{
	if (!VillagerId.IsValid())
	{
		return;
	}

	FVillagerProgress& Progress = FindOrAddVillagerProgress(VillagerId);
	Progress.bRecruited = true;
}

FVillagerProgress UHavenManagerSubsystem::AddVillagerBond(FPrimaryAssetId VillagerId, int32 PointsToAdd)
{
	if (!VillagerId.IsValid())
	{
		return FVillagerProgress();
	}

	FVillagerProgress& Progress = FindOrAddVillagerProgress(VillagerId);
	Progress.BondPoints = FMath::Max(0, Progress.BondPoints + PointsToAdd);
	Progress.BondLevel = Progress.BondPoints / BondPointsPerLevel;
	return Progress;
}

bool UHavenManagerSubsystem::GetVillagerProgress(FPrimaryAssetId VillagerId, FVillagerProgress& OutProgress) const
{
	if (!VillagerId.IsValid())
	{
		return false;
	}

	for (const FVillagerProgress& Entry : VillagerStates)
	{
		if (Entry.VillagerId == VillagerId)
		{
			OutProgress = Entry;
			return true;
		}
	}

	return false;
}

bool UHavenManagerSubsystem::SaveHavenToSlot(const FString& SlotName, int32 UserIndex)
{
	USpiralSaveGame* SaveObj = Cast<USpiralSaveGame>(UGameplayStatics::CreateSaveGameObject(USpiralSaveGame::StaticClass()));
	if (!SaveObj)
	{
		return false;
	}

	SaveObj->SaveVersion = CurrentSaveVersion;
	SaveObj->UnlockedCraterTier = UnlockedCraterTier;
	SaveObj->Inventory = Inventory;
	SaveObj->PlacedBuildings = PlacedBuildings;
	SaveObj->EquippedLoadout = EquippedLoadout;
	SaveObj->UnlockedBlueprints = UnlockedBlueprints;
	SaveObj->VillagerStates = VillagerStates;
	SaveObj->ActiveMealBuff = ActiveMealBuff;
	SaveObj->CachedHavenMorale = HavenMorale;

	return UGameplayStatics::SaveGameToSlot(SaveObj, ResolveSlotName(SlotName), UserIndex);
}

bool UHavenManagerSubsystem::LoadHavenFromSlot(const FString& SlotName, int32 UserIndex)
{
	const FString ResolvedSlot = ResolveSlotName(SlotName);
	if (!UGameplayStatics::DoesSaveGameExist(ResolvedSlot, UserIndex))
	{
		return false;
	}

	USpiralSaveGame* SaveObj = Cast<USpiralSaveGame>(UGameplayStatics::LoadGameFromSlot(ResolvedSlot, UserIndex));
	if (!SaveObj)
	{
		return false;
	}

	UnlockedCraterTier = SaveObj->UnlockedCraterTier;
	Inventory = SaveObj->Inventory;
	ExpeditionLoot.Reset();
	PlacedBuildings = SaveObj->PlacedBuildings;
	EquippedLoadout = SaveObj->EquippedLoadout;
	UnlockedBlueprints = SaveObj->UnlockedBlueprints;
	VillagerStates = SaveObj->VillagerStates;
	ActiveMealBuff = SaveObj->ActiveMealBuff;
	HavenMorale = FMath::Max(0.f, SaveObj->CachedHavenMorale);

	OnInventoryChanged.Broadcast(FPrimaryAssetId(), 0);
	OnMoraleChanged.Broadcast(HavenMorale);
	OnLoadoutChanged.Broadcast(EquippedLoadout);
	return true;
}

bool UHavenManagerSubsystem::DoesSaveExist(const FString& SlotName, int32 UserIndex) const
{
	return UGameplayStatics::DoesSaveGameExist(ResolveSlotName(SlotName), UserIndex);
}

FString UHavenManagerSubsystem::ResolveSlotName(const FString& SlotName) const
{
	return SlotName.IsEmpty() ? DefaultSaveSlotName : SlotName;
}

FVillagerProgress& UHavenManagerSubsystem::FindOrAddVillagerProgress(FPrimaryAssetId VillagerId)
{
	for (FVillagerProgress& Entry : VillagerStates)
	{
		if (Entry.VillagerId == VillagerId)
		{
			return Entry;
		}
	}

	FVillagerProgress NewEntry;
	NewEntry.VillagerId = VillagerId;
	const int32 Index = VillagerStates.Add(NewEntry);
	return VillagerStates[Index];
}
