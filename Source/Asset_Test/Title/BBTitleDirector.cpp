#include "Title/BBTitleDirector.h"

#include "Title/BBTitleWidget.h"
#include "Title/BBOpeningCutscene.h"
#include "Prologue/PrologueMessageWidget.h"
#include "Story/BBStorySubsystem.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Sound/SoundWave.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Engine/GameInstance.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "UObject/ConstructorHelpers.h"

ABBTitleDirector::ABBTitleDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	// 2026-12-06: the same muffled LAST ENCORE loop as the lobby (was EDM Detection Mode's intro).
	static ConstructorHelpers::FObjectFinder<USoundBase> MusicFinder(TEXT("/Game/BeatBreaker/Audio/Music/SW_Lobby_LastEncoreLoop.SW_Lobby_LastEncoreLoop"));
	if (MusicFinder.Succeeded())
	{
		TitleMusic = MusicFinder.Object;
	}
	static ConstructorHelpers::FObjectFinder<USoundBase> NotifyFinder(TEXT("/Game/BeatBreaker/Prologue/Audio/S_MessageReceived.S_MessageReceived"));
	if (NotifyFinder.Succeeded())
	{
		NotifySound = NotifyFinder.Object;
	}
}

void ABBTitleDirector::SetStoryHUDHidden(bool bHide) const
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UBBStorySubsystem* Story = GI->GetSubsystem<UBBStorySubsystem>())
		{
			Story->SetHUDHidden(bHide);
		}
	}
}

void ABBTitleDirector::BeginPlay()
{
	Super::BeginPlay();
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!bShowTitle || !PC)
	{
		StartPlay();
		return;
	}
	State = EBBTitleState::Title;
	SetStoryHUDHidden(true);
	if (APawn* Pawn = PC->GetPawn())
	{
		Pawn->DisableInput(PC);
	}
	PC->SetIgnoreMoveInput(true);
	PC->SetIgnoreLookInput(true);
	if (TitleCamera)
	{
		CameraHome = TitleCamera->GetActorLocation();
		CameraHomeRot = TitleCamera->GetActorRotation();
		if (UCameraComponent* Cam = TitleCamera->GetCameraComponent())
		{
			BaseFOV = Cam->FieldOfView;
			BaseExposure = Cam->PostProcessSettings.bOverride_AutoExposureBias ? Cam->PostProcessSettings.AutoExposureBias : 0.f;
			Cam->PostProcessSettings.bOverride_AutoExposureBias = true;
		}
		PC->SetViewTarget(TitleCamera);
	}
	if (const USoundWave* Wave = Cast<USoundWave>(TitleMusic))
	{
		// A looping wave that is the whole loop: let the audio engine loop it (no seam), only the beat clock wraps.
		bNativeLoop = Wave->bLooping && LoopStart <= 0.01f;
	}
	if (PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 2.0f, FLinearColor::Black, false, false);
	}
	TitleWidget = CreateWidget<UBBTitleWidget>(PC, UBBTitleWidget::StaticClass());
	if (TitleWidget)
	{
		TitleWidget->Director = this;
		TitleWidget->AddToViewport(50);
	}
	if (TitleMusic)
	{
		Music = UGameplayStatics::SpawnSound2D(this, TitleMusic, MusicVolume, 1.f, LoopStart, nullptr, false, false);
		if (Music)
		{
			Music->FadeIn(1.5f, 1.f, LoopStart);
		}
	}
}

void ABBTitleDirector::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Music)
	{
		Music->Stop();
	}
	SetStoryHUDHidden(false);
	Super::EndPlay(EndPlayReason);
}

FString ABBTitleDirector::GetStateName() const
{
	switch (State)
	{
	case EBBTitleState::Title: return TEXT("Title");
	case EBBTitleState::FadeOut: return TEXT("FadeOut");
	case EBBTitleState::Phone: return TEXT("Phone");
	case EBBTitleState::Cutscene: return TEXT("Cutscene");
	case EBBTitleState::Done: return TEXT("Done");
	default: return TEXT("Off");
	}
}

void ABBTitleDirector::BeginGame()
{
	if (State != EBBTitleState::Title)
	{
		return;
	}
	State = EBBTitleState::FadeOut;
	StateTime = 0.f;
	bNotified = false;
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (PC && PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeOutTime, FLinearColor::Black, false, true);
	}
	if (TitleWidget)
	{
		TitleWidget->FadeOut(FadeOutTime * 0.6f);
	}
	if (Music)
	{
		Music->FadeOut(FadeOutTime, 0.f);
	}
}

void ABBTitleDirector::SkipToPlay()
{
	if (State == EBBTitleState::Done || State == EBBTitleState::Off)
	{
		return;
	}
	if (Phone)
	{
		Phone->RemoveFromParent();
		Phone = nullptr;
	}
	if (OpeningCutscene && OpeningCutscene->IsRunning())
	{
		OpeningCutscene->Abort();
	}
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StopCameraFade();
		}
	}
	StartPlay();
}

void ABBTitleDirector::StartPlay()
{
	State = EBBTitleState::Done;
	if (TitleWidget)
	{
		TitleWidget->RemoveFromParent();
		TitleWidget = nullptr;
	}
	if (Music)
	{
		Music->Stop();
	}
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (PC)
	{
		PC->ResetIgnoreMoveInput();
		PC->ResetIgnoreLookInput();
		PC->bShowMouseCursor = false;
		PC->SetInputMode(FInputModeGameOnly());
		if (APawn* Pawn = PC->GetPawn())
		{
			Pawn->EnableInput(PC);
			if (PC->GetViewTarget() != Pawn)
			{
				PC->SetViewTarget(Pawn);
			}
		}
	}
	SetStoryHUDHidden(false);
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UBBStorySubsystem* Story = GI->GetSubsystem<UBBStorySubsystem>())
		{
			Story->SetFlag(DoneFlag);
		}
	}
	SetActorTickEnabled(false);
}

void ABBTitleDirector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	StateTime += DeltaSeconds;
	Clock += DeltaSeconds;
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);

	// Beat clock (keeps running while the screen fades out, so the motion does not freeze).
	int32 BarIndex = 0;
	if (Music && (State == EBBTitleState::Title || State == EBBTitleState::FadeOut))
	{
		MusicClock += DeltaSeconds;
		const float Len = FMath::Max(LoopEnd - LoopStart, 1.f);
		if (MusicClock >= Len)
		{
			MusicClock -= Len;
			LastBeat = -1;
			if (!bNativeLoop && State == EBBTitleState::Title)
			{
				Music->Play(LoopStart + MusicClock);
			}
		}
		if (MusicBPM > 0.f)
		{
			const float BeatLen = 60.f / MusicBPM;
			const float Beats = (LoopStart + MusicClock - FirstBeat) / BeatLen;
			const int32 Index = FMath::FloorToInt(Beats);
			BarIndex = FMath::FloorToInt(Index / 4.f);
			if (Index != LastBeat && Index >= 0)
			{
				LastBeat = Index;
				Kick = FMath::Max(Kick, (Index % 4) == 0 ? 1.f : 0.45f);
			}
			if (TitleWidget)
			{
				TitleWidget->SetBeat(Beats - Index, Index);
			}
		}
	}
	Kick *= FMath::Exp(-DeltaSeconds * 7.f);

	if (TitleCamera && (State == EBBTitleState::Title || State == EBBTitleState::FadeOut))
	{
		// Slow drift + hand-held sway (incommensurate sines, so it never looks mechanical) + a push on every beat.
		const float S = FMath::Sin(Clock * 0.11f);
		const float C = FMath::Sin(Clock * 0.07f + 1.3f);
		const FRotator Sway(
			CameraSway.X * (0.7f * FMath::Sin(Clock * 1.31f) + 0.3f * FMath::Sin(Clock * 2.9f + 0.4f)),
			CameraSway.Y * (0.7f * FMath::Sin(Clock * 0.83f + 1.1f) + 0.3f * FMath::Sin(Clock * 2.3f)),
			CameraSway.Z * (0.8f * FMath::Sin(Clock * 0.57f + 2.0f) + 0.2f * FMath::Sin(Clock * 1.9f)));
		const FRotator Rot = CameraHomeRot + Sway + FRotator(0.f, 0.f, BeatRoll * Kick * ((BarIndex % 2) ? 1.f : -1.f));
		TitleCamera->SetActorLocationAndRotation(
			CameraHome + FVector(CameraDrift.X * C, CameraDrift.Y * S, CameraDrift.Z * C) + CameraHomeRot.Vector() * (BeatPush * Kick), Rot);
		if (UCameraComponent* Cam = TitleCamera->GetCameraComponent())
		{
			Cam->SetFieldOfView(BaseFOV - BeatFOVKick * Kick);
			Cam->PostProcessSettings.AutoExposureBias = BaseExposure + BeatExposureKick * Kick;
		}
	}

	if (State == EBBTitleState::FadeOut)
	{
		if (!bNotified && StateTime >= NotifyAt)
		{
			bNotified = true;
			if (NotifySound)
			{
				UGameplayStatics::PlaySound2D(this, NotifySound, 0.6f);
			}
		}
		if (StateTime >= FadeOutTime + 0.5f)
		{
			if (TitleWidget)
			{
				TitleWidget->RemoveFromParent();
				TitleWidget = nullptr;
			}
			if (bUseOpeningCutscene)
			{
				if (!OpeningCutscene)
				{
					FActorSpawnParameters P;
					P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
					OpeningCutscene = GetWorld()->SpawnActor<ABBOpeningCutscene>(GetActorLocation(), FRotator::ZeroRotator, P);
				}
				if (OpeningCutscene)
				{
					State = EBBTitleState::Cutscene;
					StateTime = 0.f;
					TWeakObjectPtr<ABBTitleDirector> WeakThis(this);
					OpeningCutscene->OnFinished = [WeakThis]()
					{
						if (WeakThis.IsValid() && WeakThis->State == EBBTitleState::Cutscene)
						{
							WeakThis->StartPlay();
						}
					};
					OpeningCutscene->Play();
					return;
				}
			}
			State = EBBTitleState::Phone;
			StateTime = 0.f;
			bPhoneClosing = false;
			if (PC)
			{
				Phone = CreateWidget<UPrologueMessageWidget>(PC, UPrologueMessageWidget::StaticClass());
				if (Phone)
				{
					Phone->bPlayNotify = false;
					Phone->bShowOwnObjective = false;
					Phone->AddToViewport(60);
				}
			}
			if (!Phone)
			{
				StartPlay();
			}
		}
		return;
	}

	if (State == EBBTitleState::Phone && Phone)
	{
		const FString PhoneState = Phone->GetSequenceState();
		if (!bPhoneClosing && (PhoneState == TEXT("Closing") || PhoneState == TEXT("Complete")))
		{
			// The phone fades away: behind it the player stands far from the venue, looking at it.
			bPhoneClosing = true;
			if (PC)
			{
				if (APawn* Pawn = PC->GetPawn())
				{
					PC->SetViewTarget(Pawn);
					PC->SetControlRotation(Pawn->GetActorRotation() + FRotator(-4.f, 0.f, 0.f));
				}
				if (PC->PlayerCameraManager)
				{
					PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, FadeInTime, FLinearColor::Black, false, false);
				}
			}
		}
		if (PhoneState == TEXT("Complete"))
		{
			Phone->RemoveFromParent();
			Phone = nullptr;
			StartPlay();
		}
	}
}
