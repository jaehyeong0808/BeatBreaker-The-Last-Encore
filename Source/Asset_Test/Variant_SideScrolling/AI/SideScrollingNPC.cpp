// [외부: https://www.unrealengine.com (Unreal Engine 5.7 Third Person 템플릿, Epic Games, Unreal Engine EULA)] 시작 - 프로젝트 생성 시 포함된 템플릿 코드, 수정 없이 사용
// Copyright Epic Games, Inc. All Rights Reserved.


#include "SideScrollingNPC.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "TimerManager.h"

ASideScrollingNPC::ASideScrollingNPC()
{
 	PrimaryActorTick.bCanEverTick = true;

	GetCharacterMovement()->MaxWalkSpeed = 150.0f;
}

void ASideScrollingNPC::EndPlay(EEndPlayReason::Type EndPlayReason)
{
	Super::EndPlay(EndPlayReason);

	// clear the deactivation timer
	GetWorld()->GetTimerManager().ClearTimer(DeactivationTimer);
}

void ASideScrollingNPC::Interaction(AActor* Interactor)
{
	// ignore if this NPC has already been deactivated
	if (bDeactivated)
	{
		return;
	}

	// reset the deactivation flag
	bDeactivated = true;

	// stop character movement immediately
	GetCharacterMovement()->StopMovementImmediately();

	// launch the NPC away from the interactor
	FVector LaunchVector = Interactor->GetActorForwardVector() * LaunchImpulse;
	LaunchVector.Y = 0.0f;
	LaunchVector.Z = LaunchVerticalImpulse;

	LaunchCharacter(LaunchVector, true, true);

	// set up a timer to schedule reactivation
	GetWorld()->GetTimerManager().SetTimer(DeactivationTimer, this, &ASideScrollingNPC::ResetDeactivation, DeactivationTime, false);
}

void ASideScrollingNPC::ResetDeactivation()
{
	// reset the deactivation flag
	bDeactivated = false;
}
// [외부] 끝
