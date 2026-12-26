// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Data/DrillHavenTypes.h"
#include "HavenManagerSubsystem.generated.h"

class USpiralSaveGame;

/**
 * Broadcast when inventory changes.
 * An invalid ItemId signals a bulk refresh (e.g., after loading a save slot).
 */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnHavenInventoryChanged, FPrimaryAssetId, ItemId, int32, NewQuantity);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnHavenMoraleChanged, float, NewMorale);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnMechLoadoutChanged, const FMechLoadout&, NewLoadout);

/**
 * Persistent game-instance state shared across Haven and Expedition levels.
 * Survives OpenLevel transitions and owns inventory, expedition salvage,
 * mech loadout, active meal buff, placed building records, morale, villagers,
 * and USpiralSaveGame serialization.
 */
UCLASS()
class DRILLHAVEN_API UHavenManagerSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	// -- Delegates --

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Events")
	FOnHavenInventoryChanged OnInventoryChanged;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Events")
	FOnHavenMoraleChanged OnMoraleChanged;

	UPROPERTY(BlueprintAssignable, Category = "DrillHaven|Events")
	FOnMechLoadoutChanged OnLoadoutChanged;

	UPROPERTY(BlueprintReadOnly, Category = "DrillHaven|Save")
	FString DefaultSaveSlotName = TEXT("DrillHaven_Slot0");

	// -- Inventory --

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Inventory")
	int32 AddItem(FPrimaryAssetId ItemId, int32 Quantity = 1);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Inventory")
	bool RemoveItem(FPrimaryAssetId ItemId, int32 Quantity = 1);

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Inventory")
	int32 GetItemCount(FPrimaryAssetId ItemId) const;

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Inventory")
	bool HasItems(const TArray<FItemCost>& Costs) const;

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Inventory")
	bool ConsumeItems(const TArray<FItemCost>& Costs);

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Inventory")
	TArray<FInventorySlot> GetInventory() const;

	// -- Expedition Salvage --

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Expedition")
	int32 AddExpeditionSalvage(FPrimaryAssetId ItemId, int32 Quantity = 1);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Expedition")
	void CommitExpeditionLoot();

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Expedition")
	void ClearExpeditionLoot();

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Expedition")
	TArray<FInventorySlot> GetExpeditionLoot() const;

	// -- Mech Loadout --

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Mech")
	FMechLoadout GetMechLoadout() const;

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Mech")
	void SetMechLoadout(const FMechLoadout& NewLoadout);

	// -- Meal Buffs --

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Meal")
	void ApplyMealBuff(const FActiveMealBuff& NewBuff);

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Meal")
	FActiveMealBuff GetActiveMealBuff() const;

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Meal")
	void ClearMealBuff();

	/** Records that Cockpit Second Wind has fired so it cannot trigger again across level reloads. */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Meal")
	void MarkSecondWindConsumed();

	// -- Haven Buildings & Morale --

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Haven")
	TArray<FPlacedBuildingRecord> GetPlacedBuildings() const;

	/**
	 * Upserts a building record keyed by InstanceId.
	 * Pass records created by UHavenGridSubsystem::TryRegisterBuilding so IDs stay in sync.
	 */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Haven")
	bool RegisterPlacedBuilding(const FPlacedBuildingRecord& Record);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Haven")
	bool RemovePlacedBuilding(const FGuid& InstanceId);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Haven")
	void SetHavenMorale(float NewMorale);

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Haven")
	float GetHavenMorale() const;

	/** Starting Spiral bonus awarded at the beginning of combat/expeditions based on Haven morale. */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Haven")
	float GetStartingSpiralBonus() const;

	/** Multiplier applied to Spiral decay rate (higher morale slows decay down to 0.5x). */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Haven")
	float GetSpiralDecayMultiplier() const;

	// -- Villagers --

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Villagers")
	void RecruitVillager(FPrimaryAssetId VillagerId);

	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Villagers")
	FVillagerProgress AddVillagerBond(FPrimaryAssetId VillagerId, int32 PointsToAdd);

	UFUNCTION(BlueprintPure, Category = "DrillHaven|Villagers")
	bool GetVillagerProgress(FPrimaryAssetId VillagerId, FVillagerProgress& OutProgress) const;

	// -- Save / Load --

	/** Leave SlotName empty to use DefaultSaveSlotName ("DrillHaven_Slot0"). */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Save", meta = (AdvancedDisplay = "UserIndex"))
	bool SaveHavenToSlot(const FString& SlotName, int32 UserIndex = 0);

	/** Leave SlotName empty to use DefaultSaveSlotName ("DrillHaven_Slot0"). */
	UFUNCTION(BlueprintCallable, Category = "DrillHaven|Save", meta = (AdvancedDisplay = "UserIndex"))
	bool LoadHavenFromSlot(const FString& SlotName, int32 UserIndex = 0);

	/** Leave SlotName empty to use DefaultSaveSlotName ("DrillHaven_Slot0"). */
	UFUNCTION(BlueprintPure, Category = "DrillHaven|Save", meta = (AdvancedDisplay = "UserIndex"))
	bool DoesSaveExist(const FString& SlotName, int32 UserIndex = 0) const;

private:
	static constexpr int32 CurrentSaveVersion = 1;
	static constexpr int32 BondPointsPerLevel = 100;
	static constexpr float MoraleForMaxBonus = 200.f;
	static constexpr float MaxStartingSpiralBonus = 100.f;
	static constexpr float MinDecayMultiplier = 0.5f;

	FString ResolveSlotName(const FString& SlotName) const;
	FVillagerProgress& FindOrAddVillagerProgress(FPrimaryAssetId VillagerId);

	UPROPERTY()
	int32 UnlockedCraterTier = 0;

	UPROPERTY()
	TArray<FInventorySlot> Inventory;

	UPROPERTY()
	TArray<FInventorySlot> ExpeditionLoot;

	UPROPERTY()
	TArray<FPlacedBuildingRecord> PlacedBuildings;

	UPROPERTY()
	FMechLoadout EquippedLoadout;

	UPROPERTY()
	TArray<FPrimaryAssetId> UnlockedBlueprints;

	UPROPERTY()
	TArray<FVillagerProgress> VillagerStates;

	UPROPERTY()
	FActiveMealBuff ActiveMealBuff;

	UPROPERTY()
	float HavenMorale = 0.f;
};
