#include "Story/BBStoryTrigger.h"

#include "Story/BBStorySubsystem.h"
#include "Components/BoxComponent.h"
#include "Engine/GameInstance.h"
#include "GameFramework/Pawn.h"

ABBStoryTrigger::ABBStoryTrigger()
{
	PrimaryActorTick.bCanEverTick = false;
	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	SetRootComponent(Trigger);
	Trigger->SetCollisionProfileName(TEXT("Trigger"));
	Trigger->SetGenerateOverlapEvents(true);
	Trigger->ShapeColor = FColor(255, 200, 60);
}

void ABBStoryTrigger::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Trigger->SetBoxExtent(TriggerExtent);
}

void ABBStoryTrigger::BeginPlay()
{
	Super::BeginPlay();
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ABBStoryTrigger::OnTriggerBegin);
	if (UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr)
	{
		// If the player is already inside when a required flag gets set, fire then.
		Story->OnFlagChanged.AddUObject(this, &ABBStoryTrigger::OnStoryFlagChanged);
	}
}

void ABBStoryTrigger::OnTriggerBegin(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (const APawn* Pawn = Cast<APawn>(OtherActor); Pawn && Pawn->IsPlayerControlled())
	{
		bPlayerInside = true;
		TryFire();
	}
}

void ABBStoryTrigger::OnStoryFlagChanged(FName)
{
	if (!bPlayerInside)
	{
		return;
	}
	// Still inside?
	TArray<AActor*> Overlapping;
	Trigger->GetOverlappingActors(Overlapping, APawn::StaticClass());
	bPlayerInside = Overlapping.ContainsByPredicate([](const AActor* A) { const APawn* P = Cast<APawn>(A); return P && P->IsPlayerControlled(); });
	if (bPlayerInside)
	{
		TryFire();
	}
}

void ABBStoryTrigger::TryFire()
{
	UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
	if (!Story || (bOnce && bFired) || Story->HasAnyFlag(SkipIfFlags) || !Story->HasAllFlags(RequiredFlags) || Story->IsPlayingLines())
	{
		return;
	}
	bFired = true;
	Story->PlayLines(Lines, bLockPlayer, FlagsToSet, Objective);
}
