// [AI: Claude, ChatGPT] 시작 - 장면 연출 보조 액터 코드 초안 생성 후 팀원이 수정
#include "Story/BBSceneDirector.h"

#include "Story/BBStorySubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/GameInstance.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

ABBSceneDirector::ABBSceneDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ABBSceneDirector::BeginPlay()
{
	Super::BeginPlay();
	UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
	if (Story && bResetStory && WaitForFlag.IsNone())
	{
		Story->ResetStory();
	}
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (PC && PC->PlayerCameraManager && FadeInTime > 0.f)
	{
		// Came in through a door: the door faded to black, so start black and open up while walking in.
		PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, FadeInTime, FLinearColor::Black, false, false);
	}
	if (AutoWalkTime > 0.f)
	{
		WalkLeft = AutoWalkTime;
		if (PC && PC->GetPawn())
		{
			PC->GetPawn()->DisableInput(PC);
		}
		SetActorTickEnabled(true);
	}
	GetWorldTimerManager().SetTimer(StartTimer, this, &ABBSceneDirector::TryRun, FMath::Max(StartDelay, 0.01f), false);
}

void ABBSceneDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return;
	}
	if (WalkLeft > 0.f)
	{
		WalkLeft -= DeltaSeconds;
		Pawn->AddMovementInput(Pawn->GetActorForwardVector(), 0.6f);
		if (WalkLeft <= 0.f)
		{
			Pawn->EnableInput(PC);
			SetActorTickEnabled(false);
		}
	}
}

void ABBSceneDirector::TryRun()
{
	UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
	if (!WaitForFlag.IsNone() && (!Story || !Story->HasFlag(WaitForFlag)))
	{
		GetWorldTimerManager().SetTimer(StartTimer, this, &ABBSceneDirector::TryRun, 0.2f, false);
		return;
	}
	if (Story && bResetStory && !WaitForFlag.IsNone())
	{
		// Waited for a flag (the title / phone message): start the new game now, keeping that flag.
		Story->ResetStory();
		Story->SetFlag(WaitForFlag);
	}
	Run();
}

void ABBSceneDirector::Run()
{
	if (bRan)
	{
		return;
	}
	bRan = true;
	UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
	if (!Story || (!SkipIfFlag.IsNone() && Story->HasFlag(SkipIfFlag)))
	{
		return;
	}
	for (const FName& Flag : StartFlags)
	{
		Story->SetFlag(Flag);
	}
	Story->PlayLines(StartLines, bLockPlayer, TArray<FName>(), StartObjective);
}
// [AI] 끝
