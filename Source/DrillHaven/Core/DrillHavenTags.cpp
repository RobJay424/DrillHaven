// Copyright (c) DrillHaven. All Rights Reserved.

#include "Core/DrillHavenTags.h"

namespace DrillHavenTags
{
	// Combat states
	UE_DEFINE_GAMEPLAY_TAG(State_Combat_IFrames, "State.Combat.IFrames");
	UE_DEFINE_GAMEPLAY_TAG(State_Combat_ParryWindow, "State.Combat.ParryWindow");
	UE_DEFINE_GAMEPLAY_TAG(State_Combat_Staggered, "State.Combat.Staggered");
	UE_DEFINE_GAMEPLAY_TAG(State_Combat_ComboWindow, "State.Combat.ComboWindow");
	UE_DEFINE_GAMEPLAY_TAG(State_Combat_GigaDrill, "State.Combat.GigaDrill");

	// Pocket-mech states
	UE_DEFINE_GAMEPLAY_TAG(State_Mech_CanopyClosed, "State.Mech.CanopyClosed");
	UE_DEFINE_GAMEPLAY_TAG(State_Mech_Overdrive, "State.Mech.Overdrive");
	UE_DEFINE_GAMEPLAY_TAG(State_Mech_HeadlampOn, "State.Mech.HeadlampOn");

	// Haven villager activities
	UE_DEFINE_GAMEPLAY_TAG(Haven_Activity_Cook, "Haven.Activity.Cook");
	UE_DEFINE_GAMEPLAY_TAG(Haven_Activity_Farm, "Haven.Activity.Farm");
	UE_DEFINE_GAMEPLAY_TAG(Haven_Activity_Relax, "Haven.Activity.Relax");
	UE_DEFINE_GAMEPLAY_TAG(Haven_Activity_Tinker, "Haven.Activity.Tinker");
	UE_DEFINE_GAMEPLAY_TAG(Haven_Activity_AdmireMech, "Haven.Activity.AdmireMech");

	// Modular mech attachment slots
	UE_DEFINE_GAMEPLAY_TAG(Mech_Slot_RightArm, "Mech.Slot.RightArm");
	UE_DEFINE_GAMEPLAY_TAG(Mech_Slot_LeftArm, "Mech.Slot.LeftArm");
	UE_DEFINE_GAMEPLAY_TAG(Mech_Slot_BackPod, "Mech.Slot.BackPod");
	UE_DEFINE_GAMEPLAY_TAG(Mech_Slot_ForeheadCore, "Mech.Slot.ForeheadCore");
	UE_DEFINE_GAMEPLAY_TAG(Mech_Slot_Canopy, "Mech.Slot.Canopy");
}
