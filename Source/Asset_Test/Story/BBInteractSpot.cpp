#include "Story/BBInteractSpot.h"

#include "Story/BBStorySubsystem.h"
#include "Components/BoxComponent.h"
#include "Engine/GameInstance.h"
#include "GameFramework/Pawn.h"

ABBInteractSpot::ABBInteractSpot()
{
	PrimaryActorTick.bCanEverTick = false;
	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	SetRootComponent(Trigger);
	Trigger->SetCollisionProfileName(TEXT("Trigger"));
	Trigger->SetGenerateOverlapEvents(true);
	Trigger->ShapeColor = FColor(80, 200, 255);
}

void ABBInteractSpot::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Trigger->SetBoxExtent(TriggerExtent);
}

void ABBInteractSpot::BeginPlay()
{
	Super::BeginPlay();
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ABBInteractSpot::OnTriggerBegin);
	Trigger->OnComponentEndOverlap.AddDynamic(this, &ABBInteractSpot::OnTriggerEnd);
	if (UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr)
	{
		Story->RegisterSpot(this);
	}
	// The player may already stand inside when the level starts.
	TArray<AActor*> Overlapping;
	Trigger->GetOverlappingActors(Overlapping, APawn::StaticClass());
	for (AActor* Actor : Overlapping)
	{
		if (const APawn* Pawn = Cast<APawn>(Actor); Pawn && Pawn->IsPlayerControlled())
		{
			bPlayerInside = true;
		}
	}
}

void ABBInteractSpot::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr)
	{
		Story->UnregisterSpot(this);
	}
	Super::EndPlay(EndPlayReason);
}

void ABBInteractSpot::OnTriggerBegin(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (const APawn* Pawn = Cast<APawn>(OtherActor); Pawn && Pawn->IsPlayerControlled())
	{
		bPlayerInside = true;
	}
}

void ABBInteractSpot::OnTriggerEnd(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32)
{
	if (const APawn* Pawn = Cast<APawn>(OtherActor); Pawn && Pawn->IsPlayerControlled())
	{
		bPlayerInside = false;
	}
}

bool ABBInteractSpot::IsAvailable(const UBBStorySubsystem* Story) const
{
	if (!Story || (bOnce && bUsed) || Story->HasAnyFlag(HideWhenFlags))
	{
		return false;
	}
	if (bHideUntilRequired && !Story->HasAllFlags(RequiredFlags))
	{
		return false;
	}
	return true;
}

FString ABBInteractSpot::GetPromptText(const UBBStorySubsystem* Story) const
{
	if (Story && !Story->HasAllFlags(RequiredFlags) && !LockedPromptText.IsEmpty())
	{
		return LockedPromptText;
	}
	return PromptText;
}

void ABBInteractSpot::Use(UBBStorySubsystem* Story)
{
	if (!Story || !IsAvailable(Story))
	{
		return;
	}
	if (!Story->HasAllFlags(RequiredFlags))
	{
		Story->PlayLines(LockedLines, false, LockedFlagsToSet, LockedObjective);
		return;
	}
	if (!ChoiceQuestion.IsEmpty())
	{
		Story->ShowChoice(this, ChoiceQuestion, ChoiceYes, ChoiceNo);
		return;
	}
	ConfirmUse(Story);
}

void ABBInteractSpot::ConfirmUse(UBBStorySubsystem* Story)
{
	if (!Story || !IsAvailable(Story))
	{
		return;
	}
	if (BeatMode != EBBBeatMode::None)
	{
		Story->StartBeatSession(this);
		return;
	}
	bUsed = true;
	Story->PlayLines(Lines, bLockPlayer, FlagsToSet, Objective);
}

void ABBInteractSpot::FinishBeat(UBBStorySubsystem* Story)
{
	if (!Story)
	{
		return;
	}
	bUsed = true;
	Story->PlayLines(Lines, bLockPlayer, FlagsToSet, Objective);
}
