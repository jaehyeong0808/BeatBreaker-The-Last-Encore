#include "Story/BBAreaMusic.h"

#include "Story/BBStorySubsystem.h"
#include "Components/SceneComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

ABBAreaMusic::ABBAreaMusic()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

const FBBAreaMusicEntry* ABBAreaMusic::GetActiveEntry(const UBBStorySubsystem* Story) const
{
	const FBBAreaMusicEntry* Found = nullptr;
	for (const FBBAreaMusicEntry& E : Entries)
	{
		const bool bStarted = E.StartFlag.IsNone() || (Story && Story->HasFlag(E.StartFlag));
		const bool bStopped = !E.StopFlag.IsNone() && Story && Story->HasFlag(E.StopFlag);
		if (bStarted && !bStopped)
		{
			Found = &E;
		}
	}
	return Found && Found->Music ? Found : nullptr;
}

void ABBAreaMusic::BeginPlay()
{
	Super::BeginPlay();
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UBBStorySubsystem* Story = GI->GetSubsystem<UBBStorySubsystem>())
		{
			Story->RegisterAreaMusic(this);
		}
	}
}

void ABBAreaMusic::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UBBStorySubsystem* Story = GI->GetSubsystem<UBBStorySubsystem>())
		{
			Story->UnregisterAreaMusic(this);
		}
	}
	Super::EndPlay(EndPlayReason);
}
