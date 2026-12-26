// Copyright (c) DrillHaven. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "NativeGameplayTags.h"

/**
 * Native Gameplay Tags for DrillHaven.
 * Replaces a heavy GAS setup with lightweight, compile-time-checked state,
 * haven activity, and modular mech slot tags shared between C++ and Blueprints.
 */
namespace DrillHavenTags
{
	// Combat states
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Combat_IFrames);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Combat_ParryWindow);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Combat_Staggered);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Combat_ComboWindow);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Combat_GigaDrill);

	// Pocket-mech states
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Mech_CanopyClosed);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Mech_Overdrive);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(State_Mech_HeadlampOn);

	// Haven villager activities
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Haven_Activity_Cook);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Haven_Activity_Farm);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Haven_Activity_Relax);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Haven_Activity_Tinker);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Haven_Activity_AdmireMech);

	// Modular mech attachment slots
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Mech_Slot_RightArm);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Mech_Slot_LeftArm);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Mech_Slot_BackPod);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Mech_Slot_ForeheadCore);
	UE_DECLARE_GAMEPLAY_TAG_EXTERN(Mech_Slot_Canopy);
}
