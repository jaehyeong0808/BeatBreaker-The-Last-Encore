// [AI: Claude, ChatGPT] 시작 - 대사·자막·카메라·큐·플래그 데이터 재생(컷씬 재생기) 코드 초안 생성 후 팀원이 수정
#include "Story/BBStorySubsystem.h"

#include "Story/BBInteractSpot.h"
#include "Story/BBStoryHUD.h"
#include "Story/BBFlagAction.h"
#include "Story/BBCueAnimInstance.h"
#include "Story/BBAreaMusic.h"
#include "Fight/BBBeatFight.h"
#include "Title/BBTitleDirector.h"
#include "EngineUtils.h"
#include "Sound/SoundMix.h"
#include "Animation/AnimationAsset.h"
#include "Camera/CameraShakeBase.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"
#include "MediaPlayer.h"
#include "MediaSource.h"
#include "MediaTexture.h"
#include "MediaSoundComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogBBStory, Log, All);

void UBBStorySubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UBBStorySubsystem::Tick));
}

void UBBStorySubsystem::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	for (UAudioComponent* C : { AreaComp.Get(), AreaOldComp.Get() })
	{
		if (C)
		{
			C->Stop();
			C->DestroyComponent();
		}
	}
	AreaComp = nullptr;
	AreaOldComp = nullptr;
	if (HUD)
	{
		HUD->RemoveFromParent();
		HUD = nullptr;
	}
	Super::Deinitialize();
}

void UBBStorySubsystem::SetFlag(FName Flag)
{
	if (Flag.IsNone() || Flags.Contains(Flag))
	{
		return;
	}
	Flags.Add(Flag);
	UE_LOG(LogBBStory, Display, TEXT("STORY flag set: %s"), *Flag.ToString());
	OnFlagChanged.Broadcast(Flag);
}

void UBBStorySubsystem::ClearFlag(FName Flag)
{
	if (Flags.Remove(Flag) > 0)
	{
		OnFlagChanged.Broadcast(Flag);
	}
}

bool UBBStorySubsystem::HasFlag(FName Flag) const
{
	return Flags.Contains(Flag);
}

bool UBBStorySubsystem::HasAllFlags(const TArray<FName>& InFlags) const
{
	for (const FName& Flag : InFlags)
	{
		if (!Flag.IsNone() && !Flags.Contains(Flag))
		{
			return false;
		}
	}
	return true;
}

bool UBBStorySubsystem::HasAnyFlag(const TArray<FName>& InFlags) const
{
	for (const FName& Flag : InFlags)
	{
		if (!Flag.IsNone() && Flags.Contains(Flag))
		{
			return true;
		}
	}
	return false;
}

void UBBStorySubsystem::ResetStory()
{
	if (IsInBeatSession())
	{
		EndBeatSession(false);
	}
	bClockRunning = false;
	ObjectiveCue = 0;
	TArray<FName> Old = Flags.Array();
	Flags.Reset();
	for (const FName& Flag : Old)
	{
		OnFlagChanged.Broadcast(Flag);
	}
	SetObjective(FString());
}

void UBBStorySubsystem::SetObjective(const FString& InObjective)
{
	if (Objective == InObjective)
	{
		return;
	}
	Objective = InObjective;
	if (!Objective.IsEmpty())
	{
		++ObjectiveCue;
	}
	UE_LOG(LogBBStory, Display, TEXT("STORY objective: %s"), *Objective);
	if (HUD)
	{
		HUD->SetObjective(Objective, ObjectiveCue, true);
	}
}

void UBBStorySubsystem::PlayLines(const TArray<FBBLine>& Lines, bool bLockPlayer, const TArray<FName>& FlagsWhenDone, const FString& ObjectiveWhenDone)
{
	if (IsPlayingLines())
	{
		// Only one conversation at a time: finish the current one (its results still apply).
		FinishLines();
	}

	PendingFlags = FlagsWhenDone;
	PendingObjective = ObjectiveWhenDone;

	if (Lines.Num() == 0)
	{
		FinishLines();
		return;
	}

	Queue = Lines;
	LineIndex = 0;
	// Lines during a fight never freeze the player (short shouts like "다음 박자에 온다!").
	bLockDuringLines = bLockPlayer && !bFightActive;
	if (bLockDuringLines)
	{
		SetPlayerLocked(true);
	}
	ShowCurrentLine();
}

FString UBBStorySubsystem::GetCurrentLineText() const
{
	return Queue.IsValidIndex(LineIndex) ? Queue[LineIndex].Text : FString();
}

void UBBStorySubsystem::ShowCurrentLine()
{
	if (!Queue.IsValidIndex(LineIndex))
	{
		return;
	}
	const FBBLine& Line = Queue[LineIndex];
	LineTime = 0.f;
	// Negative duration: wait for the player (record screens, things that must be read).
	LineDuration = Line.Duration < 0.f ? -1.f : Line.Duration > 0.f ? Line.Duration : FMath::Clamp(1.4f + Line.Text.Len() * 0.085f, 2.2f, 7.5f);
	if (Line.Voice && LineDuration > 0.f)
	{
		LineDuration = FMath::Max(LineDuration, Line.Voice->GetDuration() + 0.35f);
	}
	UE_LOG(LogBBStory, Display, TEXT("STORY line [%s] %s"), *Line.Speaker, *Line.Text);
	ApplyLinePresentation(Line);
	if (HUD)
	{
		HUD->ShowLine(Line);
	}
	OnLineShown.Broadcast(Line);
}

// ---------------- Cutscene presentation ----------------

void UBBStorySubsystem::ApplyLinePresentation(const FBBLine& Line)
{
	if (!SndRadioIn)
	{
		SndRadioIn = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_RadioIn.SW_BB_RadioIn"));
		SndRadioOut = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_RadioOut.SW_BB_RadioOut"));
		SndRadioStatic = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_RadioStatic.SW_BB_RadioStatic"));
		SndFlashback = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_Flashback.SW_BB_Flashback"));
		IdleAnim = LoadObject<UAnimationAsset>(nullptr, TEXT("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo.MM_Idle_Mixamo"));
		WalkAnim = LoadObject<UAnimationAsset>(nullptr, TEXT("/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Walk_Fwd_Mixamo.MF_Unarmed_Walk_Fwd_Mixamo"));
	}
	APlayerController* PC = GetPC();

	// Letterbox bars for cutscene lines.
	if (bCinematic != Line.bCinematic)
	{
		bCinematic = Line.bCinematic;
		if (HUD)
		{
			HUD->SetCinematic(bCinematic);
		}
	}
	QueueCues(Line);

	// (2026-12-13) full-screen movie
	if (Line.Movie)
	{
		StartMovie(Line);
	}
	else if (bMovieActive)
	{
		StopMovie();
	}

	// Flashback first (the white flash covers the camera cut).
	SetFlashback(Line.bFlashback);

	// Camera.
	if (PC && !bFightActive)
	{
		if (Line.Shot)
		{
			if (PC->GetViewTarget() != Line.Shot)
			{
				PC->SetViewTargetWithBlend(Line.Shot, Line.ShotBlend, VTBlend_EaseInOut, 2.f);
			}
			bShotActive = true;
			// Hide the player part way through the blend, once the camera is about to pass him.
			SetPlayerHiddenForShot(Line.bHidePlayer, Line.bHidePlayer ? Line.ShotBlend * 0.35f : 0.f);
		}
		else if (Line.bPlayerView && bShotActive && PC->GetPawn())
		{
			PC->SetViewTargetWithBlend(PC->GetPawn(), FMath::Max(Line.ShotBlend, 0.f), VTBlend_EaseInOut, 2.f);
			bShotActive = false;
			SetPlayerHiddenForShot(false, 0.f);
		}
	}

	// Gesture / turn of a stand-in (stand-in meshes face +Y: actor yaw = facing - 90).
	if (Line.AnimActor)
	{
		if (Line.FaceTarget)
		{
			const FVector D = Line.FaceTarget->GetActorLocation() - Line.AnimActor->GetActorLocation();
			if (!D.IsNearlyZero())
			{
				Line.AnimActor->SetActorRotation(FRotator(0.f, D.Rotation().Yaw - 90.f, 0.f));
			}
		}
		if (USkeletalMeshComponent* Mesh = Line.AnimActor->FindComponentByClass<USkeletalMeshComponent>())
		{
			if (Line.Anim)
			{
				UBBCueAnimInstance::Play(Mesh, Line.Anim, false);
				GestureRestores.RemoveAll([Mesh](const FGestureRestore& R) { return R.Mesh.Get() == Mesh; });
				GestureRestores.Add({ Mesh, GetClockNow() + FMath::Max(Line.Anim->GetPlayLength() - UBBCueAnimInstance::DefaultBlend, 0.05f) });
			}
		}
	}

	// Walkie-talkie: squelch in / out, static bed under the line, band-limited voice.
	const bool bRadio = Line.Style == EBBLineStyle::Radio;
	if (bRadio)
	{
		const bool bNewSpeaker = bRadioOpen && Queue.IsValidIndex(LineIndex - 1) && Queue[LineIndex - 1].Speaker != Line.Speaker;
		if (bNewSpeaker && SndRadioOut)
		{
			UGameplayStatics::PlaySound2D(this, SndRadioOut, 0.5f);
		}
		if ((!bRadioOpen || bNewSpeaker) && SndRadioIn)
		{
			UGameplayStatics::PlaySound2D(this, SndRadioIn, 0.6f);
		}
		if (!bRadioOpen && SndRadioStatic)
		{
			RadioStatic = UGameplayStatics::CreateSound2D(this, SndRadioStatic, 0.13f, 1.f, 0.f, nullptr, false, false);
			if (RadioStatic)
			{
				RadioStatic->FadeIn(0.15f, 0.13f);
			}
		}
		bRadioOpen = true;
	}
	else if (bRadioOpen)
	{
		StopRadio(true);
	}

	if (VoiceComp)
	{
		VoiceComp->Stop();
		VoiceComp = nullptr;
	}
	if (Line.Voice)
	{
		VoiceComp = UGameplayStatics::CreateSound2D(this, Line.Voice, 1.f, 1.f, 0.f, nullptr, false, true);
		if (VoiceComp)
		{
			if (bRadio)
			{
				VoiceComp->SetHighPassFilterEnabled(true);
				VoiceComp->SetHighPassFilterFrequency(480.f);
				VoiceComp->SetLowPassFilterEnabled(true);
				VoiceComp->SetLowPassFilterFrequency(2900.f);
			}
			else if (Line.Style == EBBLineStyle::PastRecord || Line.Style == EBBLineStyle::LiveLink || Line.Style == EBBLineStyle::RecentMemo)
			{
				VoiceComp->SetHighPassFilterEnabled(true);
				VoiceComp->SetHighPassFilterFrequency(220.f);
				VoiceComp->SetLowPassFilterEnabled(true);
				VoiceComp->SetLowPassFilterFrequency(Line.Style == EBBLineStyle::PastRecord ? 3400.f : 6500.f);
			}
			VoiceComp->Play();
		}
	}
}

void UBBStorySubsystem::StopRadio(bool bPlayOut)
{
	if (!bRadioOpen)
	{
		return;
	}
	bRadioOpen = false;
	if (bPlayOut && SndRadioOut)
	{
		UGameplayStatics::PlaySound2D(this, SndRadioOut, 0.55f);
	}
	if (RadioStatic)
	{
		RadioStatic->FadeOut(0.2f, 0.f);
		RadioStatic = nullptr;
	}
}

void UBBStorySubsystem::SetFlashback(bool bOn)
{
	if (bOn == bInFlashback)
	{
		return;
	}
	bInFlashback = bOn;
	const UGameInstance* GI = GetGameInstance();
	UWorld* World = GI ? GI->GetWorld() : nullptr;
	if (World)
	{
		TArray<AActor*> Actors;
		UGameplayStatics::GetAllActorsWithTag(World, FName(TEXT("BBFlashback")), Actors);
		for (AActor* A : Actors)
		{
			A->SetActorHiddenInGame(!bOn);
		}
		// Present-day actors that would stand in the flashback's way (and Leon himself). Only the ones this
		// flashback hid are shown again, so actors the story hid stay hidden.
		if (bOn)
		{
			FlashbackHidden.Reset();
			TArray<AActor*> Present;
			UGameplayStatics::GetAllActorsWithTag(World, FName(TEXT("BBHideInFlashback")), Present);
			if (APawn* Pawn = UGameplayStatics::GetPlayerPawn(World, 0))
			{
				Present.AddUnique(Pawn);
			}
			for (AActor* A : Present)
			{
				if (A && !A->IsHidden())
				{
					A->SetActorHiddenInGame(true);
					FlashbackHidden.Add(A);
				}
			}
		}
		else
		{
			for (const TWeakObjectPtr<AActor>& A : FlashbackHidden)
			{
				if (A.IsValid())
				{
					A->SetActorHiddenInGame(false);
				}
			}
			FlashbackHidden.Reset();
		}
		// (2026-12-12) Flashback effects (collapse rig, crowd, warning lights: ABBFxMover and friends) are shown one by
		// one by the lines' cues, and all go away with the memory.
		// Only on the way out: the first flashback line's cues (delay 0) show them in the same frame the memory starts.
		if (!bOn)
		{
			TArray<AActor*> Fx;
			UGameplayStatics::GetAllActorsWithTag(World, FName(TEXT("BBFlashbackFx")), Fx);
			for (AActor* A : Fx)
			{
				A->SetActorHiddenInGame(true);
			}
		}
	}
	if (SndFlashback)
	{
		UGameplayStatics::PlaySound2D(this, SndFlashback, bOn ? 0.7f : 0.45f, bOn ? 1.f : 1.25f);
	}
	if (HUD)
	{
		HUD->SetFlashback(bOn);
	}
	UE_LOG(LogBBStory, Display, TEXT("STORY flashback %s"), bOn ? TEXT("on") : TEXT("off"));
}

void UBBStorySubsystem::SetPlayerHiddenForShot(bool bHide, float Delay)
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	World->GetTimerManager().ClearTimer(HidePlayerTimer);
	if (bHide == bPlayerHiddenForShot)
	{
		return;
	}
	TWeakObjectPtr<UBBStorySubsystem> WeakThis(this);
	auto Apply = [WeakThis, bHide]()
	{
		UBBStorySubsystem* Self = WeakThis.Get();
		if (!Self)
		{
			return;
		}
		if (APlayerController* PC = Self->GetPC())
		{
			if (APawn* Pawn = PC->GetPawn())
			{
				Pawn->SetActorHiddenInGame(bHide);
			}
		}
		Self->bPlayerHiddenForShot = bHide;
	};
	if (bHide && Delay > 0.f)
	{
		World->GetTimerManager().SetTimer(HidePlayerTimer, FTimerDelegate::CreateLambda(Apply), Delay, false);
	}
	else
	{
		Apply();
	}
}

void UBBStorySubsystem::StartMovie(const FBBLine& Line)
{
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!World || !Line.Movie)
	{
		return;
	}
	if (bMovieActive)
	{
		StopMovie();
	}
	if (!MoviePlayer)
	{
		MoviePlayer = NewObject<UMediaPlayer>(this);
		MoviePlayer->SetLooping(false);
	}
	// started by TickMovie once it is open (after the seek), so a cut-in start never flashes the first frames
	MoviePlayer->PlayOnOpen = false;
	if (!MovieTexture)
	{
		MovieTexture = NewObject<UMediaTexture>(this);
		MovieTexture->AutoClear = true;
		MovieTexture->ClearColor = FLinearColor::Black;
		MovieTexture->SetMediaPlayer(MoviePlayer);
		MovieTexture->UpdateResource();
	}
	if (APlayerController* PC = GetPC())
	{
		MovieSound = NewObject<UMediaSoundComponent>(PC);
		MovieSound->bIsUISound = true;
		MovieSound->SetMediaPlayer(MoviePlayer);
		MovieSound->RegisterComponentWithWorld(World);
		MovieSound->Start();
	}
	MovieSeekTo = FMath::Max(Line.MovieStart, 0.f);
	bMovieActive = true;
	bMovieStarted = false;
	bMovieSeen = false;
	bMovieSeekPending = false;
	MovieSeekTries = 0;
	MovieLineIndex = LineIndex;
	const bool bOpened = MoviePlayer->OpenSource(Line.Movie);
	UE_LOG(LogBBStory, Display, TEXT("MOVIE open %s from %.2f s: %d"), *Line.Movie->GetName(), MovieSeekTo, bOpened ? 1 : 0);
	if (HUD)
	{
		HUD->ShowMovie(MovieTexture);
	}
}

void UBBStorySubsystem::StopMovie()
{
	if (MoviePlayer)
	{
		MoviePlayer->Close();
	}
	if (MovieSound)
	{
		MovieSound->Stop();
		MovieSound->DestroyComponent();
		MovieSound = nullptr;
	}
	if (HUD)
	{
		HUD->HideMovie();
	}
	bMovieActive = false;
	bMovieStarted = false;
	bMovieSeen = false;
	MovieLineIndex = -1;
}

float UBBStorySubsystem::GetMovieTime() const
{
	return (bMovieActive && MoviePlayer) ? static_cast<float>(MoviePlayer->GetTime().GetTotalSeconds()) : -1.f;
}

void UBBStorySubsystem::TickMovie()
{
	if (!bMovieActive || !MoviePlayer)
	{
		return;
	}
	if (!bMovieStarted)
	{
		if (MoviePlayer->IsReady())
		{
			if (MovieSeekTo > 0.f)
			{
				MoviePlayer->Seek(FTimespan::FromSeconds(MovieSeekTo));
				bMovieSeekPending = true;
				MovieSeekClock = FPlatformTime::Seconds();
				MovieSeekTries = 1;
			}
			MoviePlayer->Play();
			bMovieStarted = true;
		}
		return;
	}
	if (MoviePlayer->IsPlaying())
	{
		bMovieSeen = true;
		// (2026-12-13 fix) After the opening of the ending (17.95 s into the video) the WMF player often kept "playing" with its
		// time stuck at 0 and a black picture for the whole line. Once it plays, check that the seek got there; if not, seek again.
		if (bMovieSeekPending)
		{
			const double T = MoviePlayer->GetTime().GetTotalSeconds();
			if (T >= MovieSeekTo - 0.5)
			{
				bMovieSeekPending = false;
			}
			else if (FPlatformTime::Seconds() - MovieSeekClock > 0.6)
			{
				if (MovieSeekTries >= 6)
				{
					UE_LOG(LogBBStory, Warning, TEXT("MOVIE seek to %.2f s did not take (time %.2f), playing on"), MovieSeekTo, T);
					bMovieSeekPending = false;
				}
				else
				{
					UE_LOG(LogBBStory, Display, TEXT("MOVIE time %.2f, seeking again to %.2f s (try %d)"), T, MovieSeekTo, MovieSeekTries + 1);
					MoviePlayer->Seek(FTimespan::FromSeconds(MovieSeekTo));
					MovieSeekClock = FPlatformTime::Seconds();
					++MovieSeekTries;
				}
			}
		}
		return;
	}
	// it played and stopped by itself (end reached): the line is over
	if (bMovieSeen && !MoviePlayer->IsPreparing() && !MoviePlayer->IsBuffering() && IsPlayingLines() && LineIndex == MovieLineIndex)
	{
		UE_LOG(LogBBStory, Display, TEXT("MOVIE ended"));
		AdvanceLine();
	}
}

void UBBStorySubsystem::EndLinePresentation(bool bConversationOver)
{
	if (bMovieActive)
	{
		StopMovie();
	}
	SetFlashback(false);
	StopRadio(true);
	if (VoiceComp)
	{
		VoiceComp->FadeOut(0.2f, 0.f);
		VoiceComp = nullptr;
	}
	if (bConversationOver)
	{
		SetPlayerHiddenForShot(false, 0.f);
		if (bCinematic)
		{
			bCinematic = false;
			if (HUD)
			{
				HUD->SetCinematic(false);
			}
		}
	}
	if (bConversationOver && bShotActive)
	{
		bShotActive = false;
		if (APlayerController* PC = GetPC())
		{
			if (PC->GetPawn())
			{
				PC->SetViewTargetWithBlend(PC->GetPawn(), 0.5f, VTBlend_EaseInOut, 2.f);
			}
		}
	}
}

void UBBStorySubsystem::TickPresentation(float DeltaSeconds)
{
	const double Now = GetClockNow();
	for (int32 i = GestureRestores.Num() - 1; i >= 0; --i)
	{
		FGestureRestore& R = GestureRestores[i];
		if (!R.Mesh.IsValid())
		{
			GestureRestores.RemoveAt(i);
			continue;
		}
		if (Now >= R.At)
		{
			if (R.HoldPos >= 0.f)
			{
				UBBCueAnimInstance::Hold(R.Mesh.Get(), R.HoldPos);
			}
			else if (IdleAnim)
			{
				UBBCueAnimInstance::Play(R.Mesh.Get(), IdleAnim, true);
			}
			GestureRestores.RemoveAt(i);
		}
	}
	TickCues();
}

// ---------------- Cutscene cues ----------------

namespace
{
	/** Actor yaw that makes a stand-in (mesh facing +Y) look at Target. */
	bool YawToFace(const AActor* Actor, const AActor* Target, float& OutYaw)
	{
		if (!Actor || !Target)
		{
			return false;
		}
		const FVector D = Target->GetActorLocation() - Actor->GetActorLocation();
		if (D.Size2D() < 1.f)
		{
			return false;
		}
		OutYaw = D.Rotation().Yaw - 90.f;
		return true;
	}

	float Ease(float T)
	{
		T = FMath::Clamp(T, 0.f, 1.f);
		return T * T * (3.f - 2.f * T);
	}
}

void UBBStorySubsystem::QueueCues(const FBBLine& Line)
{
	const double Now = GetClockNow();
	for (const FBBCue& Cue : Line.Cues)
	{
		FRunningCue& R = RunningCues.AddDefaulted_GetRef();
		R.Cue = Cue;
		R.StartAt = Now + FMath::Max(Cue.Delay, 0.f);
		if (Cue.Delay <= 0.f)
		{
			StartCue(R);   // same frame as the camera cut: no pop
		}
	}
}

void UBBStorySubsystem::PlayCueAnim(const FBBCue& Cue, bool bJumpToEnd)
{
	USkeletalMeshComponent* Mesh = Cue.Actor ? Cue.Actor->FindComponentByClass<USkeletalMeshComponent>() : nullptr;
	if (!Mesh)
	{
		return;
	}
	GestureRestores.RemoveAll([Mesh](const FGestureRestore& G) { return G.Mesh.Get() == Mesh; });
	// (2026-12-12 v2) Every switch cross-fades (UBBCueAnimInstance); skipping (bJumpToEnd) snaps.
	if (!Cue.Anim)
	{
		if (IdleAnim)
		{
			UBBCueAnimInstance::Play(Mesh, IdleAnim, true, 1.f, 0.f, bJumpToEnd ? 0.f : UBBCueAnimInstance::DefaultBlend);
		}
		return;
	}
	const float Length = Cue.Anim->GetPlayLength();
	const float EndPos = Cue.AnimEnd > 0.f ? FMath::Min(Cue.AnimEnd, Length) : Length;
	const float Rate = FMath::Max(Cue.PlayRate, 0.01f);
	if (bJumpToEnd)
	{
		if (Cue.bLoop)
		{
			UBBCueAnimInstance::Play(Mesh, Cue.Anim, true, Rate, 0.f, 0.f);
		}
		else if (Cue.bHold)
		{
			UBBCueAnimInstance::Play(Mesh, Cue.Anim, false, 1.f, 0.f, 0.f);
			UBBCueAnimInstance::Hold(Mesh, FMath::Max(EndPos - 0.02f, 0.f));
		}
		else if (IdleAnim)
		{
			UBBCueAnimInstance::Play(Mesh, IdleAnim, true, 1.f, 0.f, 0.f);
		}
		return;
	}
	UBBCueAnimInstance::Play(Mesh, Cue.Anim, Cue.bLoop, Rate, FMath::Min(FMath::Max(Cue.AnimStart, 0.f), Length));
	if (!Cue.bLoop)
	{
		const float Dur = FMath::Max(EndPos - Cue.AnimStart, 0.05f) / Rate;
		FGestureRestore G;
		G.Mesh = Mesh;
		// Not held: start blending back to idle a little before the gesture ends, so its tail fades into idle.
		G.At = GetClockNow() + (Cue.bHold ? Dur : FMath::Max(Dur - UBBCueAnimInstance::DefaultBlend * 0.8f, 0.05f));
		G.HoldPos = Cue.bHold ? FMath::Max(EndPos - 0.02f, 0.f) : -1.f;
		GestureRestores.Add(G);
	}
}

void UBBStorySubsystem::StartCue(FRunningCue& R)
{
	R.bStarted = true;
	const FBBCue& Cue = R.Cue;
	if (Cue.Show)
	{
		Cue.Show->SetActorHiddenInGame(false);
	}
	if (Cue.Hide)
	{
		Cue.Hide->SetActorHiddenInGame(true);
	}
	if (Cue.Sound)
	{
		if (Cue.Actor)
		{
			UGameplayStatics::PlaySoundAtLocation(Cue.Actor, Cue.Sound, Cue.Actor->GetActorLocation(), Cue.SoundVolume);
		}
		else
		{
			UGameplayStatics::PlaySound2D(this, Cue.Sound, Cue.SoundVolume);
		}
	}
	if (Cue.Actor)
	{
		if (Cue.MoveTo && Cue.MoveTime > 0.f)
		{
			R.bMoving = true;
			R.MoveStart = GetClockNow();
			R.From = Cue.Actor->GetActorLocation();
			R.FromYaw = Cue.Actor->GetActorRotation().Yaw;
			if (USkeletalMeshComponent* Mesh = Cue.Actor->FindComponentByClass<USkeletalMeshComponent>())
			{
				GestureRestores.RemoveAll([Mesh](const FGestureRestore& G) { return G.Mesh.Get() == Mesh; });
				if (UAnimationAsset* Walk = Cue.MoveAnim ? Cue.MoveAnim.Get() : WalkAnim.Get())
				{
					// (2026-12-13) Feet speed = travel speed: with MoveAnimSpeed (cm/s of the walk at rate 1) the walk plays faster or
					// slower so the steps match the distance covered (a long stride that barely moves looked like sliding).
					float Rate = 1.f;
					if (Cue.MoveAnimSpeed > 1.f)
					{
						const float Dist = FVector::Dist2D(R.From, Cue.MoveTo->GetActorLocation());
						const float Ramp = FMath::Clamp(0.35f / Cue.MoveTime, 0.f, 0.5f);
						const float Cruise = Dist / (Cue.MoveTime * (1.f - Ramp));   // speed between the ease-in and ease-out
						Rate = FMath::Clamp(Cruise / Cue.MoveAnimSpeed, 0.35f, 1.6f);
					}
					UBBCueAnimInstance::Play(Mesh, Walk, true, Rate, 0.f, 0.25f);
				}
			}
		}
		else
		{
			if (Cue.MoveTo)
			{
				Cue.Actor->SetActorLocationAndRotation(Cue.MoveTo->GetActorLocation(), FRotator(0.f, Cue.MoveTo->GetActorRotation().Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
				if (Cue.bSnapToFloor)
				{
					ABBFlagAction::SnapActorToFloor(Cue.Actor);
				}
			}
			float Yaw = 0.f;
			if (YawToFace(Cue.Actor, Cue.FaceTarget, Yaw))
			{
				if (Cue.TurnTime > 0.f)
				{
					R.bTurning = true;
					R.TurnStart = GetClockNow();
					R.TurnFromYaw = Cue.Actor->GetActorRotation().Yaw;
					R.TurnToYaw = Yaw;
				}
				else
				{
					Cue.Actor->SetActorRotation(FRotator(0.f, Yaw, 0.f));
				}
			}
			if (Cue.Anim)
			{
				PlayCueAnim(Cue, false);
			}
		}
	}
	if (!Cue.SetFlag.IsNone())
	{
		SetFlag(Cue.SetFlag);   // last: it can start other actions
	}
}

void UBBStorySubsystem::EndCueMove(FRunningCue& R)
{
	R.bMoving = false;
	const FBBCue& Cue = R.Cue;
	if (!Cue.Actor || !Cue.MoveTo)
	{
		return;
	}
	// Chained moves (walk to A, then on to B): when the next move of the same actor has already started (frame timing),
	// arriving here must not snap back to A or switch the walk to idle — that made the actor glide in the idle pose.
	for (const FRunningCue& Other : RunningCues)
	{
		if (&Other != &R && Other.bMoving && Other.Cue.Actor == Cue.Actor)
		{
			return;
		}
	}
	Cue.Actor->SetActorLocationAndRotation(Cue.MoveTo->GetActorLocation(), FRotator(0.f, Cue.MoveTo->GetActorRotation().Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
	if (Cue.bSnapToFloor)
	{
		ABBFlagAction::SnapActorToFloor(Cue.Actor);
	}
	float Yaw = 0.f;
	if (YawToFace(Cue.Actor, Cue.FaceTarget, Yaw))
	{
		R.bTurning = true;
		R.TurnStart = GetClockNow();
		R.TurnFromYaw = Cue.Actor->GetActorRotation().Yaw;
		R.TurnToYaw = Yaw;
	}
	PlayCueAnim(Cue, false);   // Anim, or idle without one
}

void UBBStorySubsystem::TickCues()
{
	const double Now = GetClockNow();
	for (int32 i = 0; i < RunningCues.Num(); ++i)
	{
		if (!RunningCues[i].bStarted && Now >= RunningCues[i].StartAt)
		{
			StartCue(RunningCues[i]);   // may add cues (a flag starting another conversation)
		}
		FRunningCue& R = RunningCues[i];
		AActor* Actor = R.Cue.Actor;
		if (!Actor)
		{
			continue;
		}
		if (R.bMoving)
		{
			const float T = static_cast<float>((Now - R.MoveStart) / R.Cue.MoveTime);
			if (T >= 1.f)
			{
				EndCueMove(R);
			}
			else
			{
				// Ease in / out over the first and last 0.35 s, constant speed in between.
				const float Ramp = FMath::Clamp(0.35f / R.Cue.MoveTime, 0.f, 0.5f);
				float S;
				if (T < Ramp)
				{
					S = T * T / (2.f * Ramp * (1.f - Ramp));
				}
				else if (T > 1.f - Ramp)
				{
					const float U = 1.f - T;
					S = 1.f - U * U / (2.f * Ramp * (1.f - Ramp));
				}
				else
				{
					S = (T - Ramp * 0.5f) / (1.f - Ramp);
				}
				const FVector To = R.Cue.MoveTo->GetActorLocation();
				FVector P = FMath::Lerp(R.From, To, S);
				// Face the way of walking, then turn to the mark's yaw over the last part.
				const FVector D = To - R.From;
				const float WalkYaw = R.Cue.bFaceMove && D.Size2D() > 1.f ? D.Rotation().Yaw - 90.f : R.FromYaw;
				const float EndYaw = R.Cue.MoveTo->GetActorRotation().Yaw;
				const float InTurn = Ease(T / 0.18f);
				const float OutTurn = Ease((T - 0.78f) / 0.22f);
				float Yaw = FMath::Lerp(FRotator::NormalizeAxis(R.FromYaw), R.FromYaw + FRotator::NormalizeAxis(WalkYaw - R.FromYaw), InTurn);
				Yaw = Yaw + FRotator::NormalizeAxis(EndYaw - Yaw) * OutTurn;
				Actor->SetActorLocationAndRotation(P, FRotator(0.f, Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
				if (R.Cue.bSnapToFloor)
				{
					ABBFlagAction::SnapActorToFloor(Actor);
				}
			}
		}
		if (R.bTurning)
		{
			const float T = static_cast<float>((Now - R.TurnStart) / FMath::Max(R.Cue.TurnTime, 0.01f));
			const float Yaw = R.TurnFromYaw + FRotator::NormalizeAxis(R.TurnToYaw - R.TurnFromYaw) * Ease(T);
			Actor->SetActorRotation(FRotator(0.f, Yaw, 0.f));
			if (T >= 1.f)
			{
				R.bTurning = false;
			}
		}
	}
	RunningCues.RemoveAll([](const FRunningCue& R) { return R.bStarted && !R.bMoving && !R.bTurning; });
}

void UBBStorySubsystem::CompleteCuesInstantly(const TArray<FBBLine>& RemainingLines)
{
	TArray<FRunningCue> Pending = MoveTemp(RunningCues);
	RunningCues.Reset();
	for (const FBBLine& Line : RemainingLines)
	{
		for (const FBBCue& Cue : Line.Cues)
		{
			FRunningCue& R = Pending.AddDefaulted_GetRef();
			R.Cue = Cue;
		}
	}
	for (FRunningCue& R : Pending)
	{
		const FBBCue& Cue = R.Cue;
		if (!R.bStarted)
		{
			// (2026-12-13 fix) Tab in the archive scene left the screen black: the flashback had already been switched off
			// (EndLinePresentation) and this re-showed the flashback's effects, among them FX_SignalCut, which cuts the
			// picture to black for good. What belongs to a memory is not shown once the memory is over.
			const bool bMemoryOnly = !bInFlashback && Cue.Show
				&& (Cue.Show->ActorHasTag(FName(TEXT("BBFlashbackFx"))) || Cue.Show->ActorHasTag(FName(TEXT("BBFlashback"))));
			if (Cue.Show && !bMemoryOnly)
			{
				Cue.Show->SetActorHiddenInGame(false);
			}
			if (Cue.Hide)
			{
				Cue.Hide->SetActorHiddenInGame(true);
			}
		}
		if (Cue.Actor && (!R.bStarted || R.bMoving || R.bTurning))
		{
			if (Cue.MoveTo && (!R.bStarted || R.bMoving))
			{
				Cue.Actor->SetActorLocationAndRotation(Cue.MoveTo->GetActorLocation(), FRotator(0.f, Cue.MoveTo->GetActorRotation().Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
				if (Cue.bSnapToFloor)
				{
					ABBFlagAction::SnapActorToFloor(Cue.Actor);
				}
			}
			float Yaw = 0.f;
			if (YawToFace(Cue.Actor, Cue.FaceTarget, Yaw))
			{
				Cue.Actor->SetActorRotation(FRotator(0.f, Yaw, 0.f));
			}
			if (!R.bStarted || R.bMoving)
			{
				PlayCueAnim(Cue, true);
			}
		}
		if (!R.bStarted && !Cue.SetFlag.IsNone())
		{
			SetFlag(Cue.SetFlag);
		}
	}
}

void UBBStorySubsystem::SetFightActive(bool bActive)
{
	bFightActive = bActive;
	if (bActive && bLockDuringLines)
	{
		SetPlayerLocked(false);
		bLockDuringLines = false;
	}
	if (bActive)
	{
		EndLinePresentation(true);
	}
}

void UBBStorySubsystem::ShowJudgeOnHUD(EBBBeatJudge Judge, int32 InCombo, float Offset)
{
	Combo = InCombo;
	if (HUD)
	{
		HUD->ShowJudge(Judge, InCombo, Offset);
	}
}

void UBBStorySubsystem::ShowToastOnHUD(const FString& Text)
{
	if (HUD)
	{
		HUD->ShowToast(Text);
	}
}

void UBBStorySubsystem::AdvanceLine()
{
	++LineIndex;
	if (Queue.IsValidIndex(LineIndex))
	{
		ShowCurrentLine();
	}
	else
	{
		FinishLines();
	}
}

void UBBStorySubsystem::FinishLines()
{
	// Lines not reached (Tab): their cues still have to leave the scene in its end state.
	// After the last line (natural end) walks that are still going simply carry on.
	const bool bNaturalEnd = Queue.Num() > 0 && LineIndex >= Queue.Num();
	TArray<FBBLine> Remaining;
	for (int32 i = FMath::Max(LineIndex + 1, 0); i < Queue.Num(); ++i)
	{
		Remaining.Add(Queue[i]);
	}
	Queue.Reset();
	LineIndex = -1;
	EndLinePresentation(true);
	if (HUD)
	{
		HUD->HideLine();
	}
	if (bPlayerLocked)
	{
		SetPlayerLocked(false);
	}
	bLockDuringLines = false;

	// Copy first: setting a flag can start another conversation.
	const TArray<FName> FlagsToSet = MoveTemp(PendingFlags);
	const FString NewObjective = MoveTemp(PendingObjective);
	PendingFlags.Reset();
	PendingObjective.Reset();

	if (!bNaturalEnd)
	{
		CompleteCuesInstantly(Remaining);
	}

	if (!NewObjective.IsEmpty())
	{
		SetObjective(NewObjective);
	}
	for (const FName& Flag : FlagsToSet)
	{
		SetFlag(Flag);
	}
}

void UBBStorySubsystem::DevJumpToRadio()
{
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!World || DevJumpStage != 0)
	{
		return;
	}
	UE_LOG(LogBBStory, Display, TEXT("DEV jump: radio walk (L_E_Backstage)"));

	// Drop whatever runs now (lines, choice, fight, beat clock).
	Queue.Reset();
	LineIndex = -1;
	PendingFlags.Reset();
	PendingObjective.Reset();
	RunningCues.Reset();
	GestureRestores.Reset();
	EndLinePresentation(true);
	if (HUD)
	{
		HUD->HideLine();
	}
	bChoiceOpen = false;
	ChoiceSpot = nullptr;
	if (bPlayerLocked)
	{
		SetPlayerLocked(false);
	}
	bLockDuringLines = false;
	bFightActive = false;
	ResetStory();

	// Everything that happened before the radio walk. Added without broadcasting: nothing in the current world may react,
	// the level is opened fresh and each action / gate / trigger reads the flags on BeginPlay (end state restored).
	// Fights only start on a flag change, so none starts here.
	static const TCHAR* const DevFlags[] = {
		TEXT("gate_inspected"), TEXT("aux_on"), TEXT("rehearsal_done"), TEXT("records_heard"), TEXT("badge_seen"),
		TEXT("kane_defeated"), TEXT("archive_unlocked"), TEXT("records_reviewed"), TEXT("livelink_done") };
	for (const TCHAR* F : DevFlags)
	{
		Flags.Add(FName(F));
	}
	SetHUDHidden(false);
	DevJumpOldWorld = World;
	DevJumpRealStart = FPlatformTime::Seconds();
	DevJumpStage = 1;
	UGameplayStatics::OpenLevel(World, FName(TEXT("L_E_Backstage")));
}

void UBBStorySubsystem::TickDevJump(APlayerController* PC)
{
	if (FPlatformTime::Seconds() - DevJumpRealStart > 60.0)
	{
		UE_LOG(LogBBStory, Warning, TEXT("DEV jump: the level did not come up, given up"));
		DevJumpStage = 0;
		return;
	}
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!World || World == DevJumpOldWorld.Get() || !Pawn || World->GetTimeSeconds() < 0.25f
		|| UWorld::RemovePIEPrefix(World->GetMapName()) != TEXT("L_E_Backstage"))
	{
		return;
	}

	// In the archive, in front of the side door Eve opened.
	AActor* Target = nullptr;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		if (It->ActorHasTag(FName(TEXT("BBDevJumpRadio"))))
		{
			Target = *It;
			break;
		}
	}
	const FVector Loc = Target ? Target->GetActorLocation() : FVector(12900.f, 481.f, 234.f);
	const float Yaw = Target ? Target->GetActorRotation().Yaw : 0.f;
	Pawn->SetActorHiddenInGame(false);
	Pawn->TeleportTo(Loc + FVector(0.f, 0.f, 100.f), FRotator(0.f, Yaw, 0.f));
	PC->ResetIgnoreInputFlags();
	PC->SetInputMode(FInputModeGameOnly());
	PC->bShowMouseCursor = false;
	PC->SetControlRotation(FRotator(-8.f, Yaw, 0.f));
	PC->SetViewTargetWithBlend(Pawn, 0.f);
	if (PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StopCameraFade();
		PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.6f, FLinearColor::Black, false, false);
	}
	// The objective Eve's live link leaves behind.
	for (TActorIterator<ABBFlagAction> It(World); It; ++It)
	{
		if (It->TriggerFlag == FName(TEXT("records_reviewed")) && !It->Objective.IsEmpty())
		{
			SetObjective(It->Objective);
		}
	}
	ShowToastOnHUD(TEXT("DEV  F9  ·  radio walk"));
	UE_LOG(LogBBStory, Display, TEXT("DEV jump: player at %s"), *Loc.ToString());
	DevJumpStage = 0;
}

void UBBStorySubsystem::SetPlayerLocked(bool bLocked)
{
	if (APlayerController* PC = GetPC())
	{
		PC->SetIgnoreMoveInput(bLocked);
		PC->SetIgnoreLookInput(bLocked);
	}
	bPlayerLocked = bLocked;
}

APlayerController* UBBStorySubsystem::GetPC() const
{
	const UGameInstance* GI = GetGameInstance();
	return GI ? GI->GetFirstLocalPlayerController() : nullptr;
}

void UBBStorySubsystem::RegisterSpot(ABBInteractSpot* Spot)
{
	Spots.AddUnique(Spot);
}

void UBBStorySubsystem::UnregisterSpot(ABBInteractSpot* Spot)
{
	Spots.Remove(Spot);
}

void UBBStorySubsystem::SetHUDHidden(bool bHidden)
{
	bHUDHidden = bHidden;
	if (HUD)
	{
		HUD->SetVisibility(bHidden ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	}
}

void UBBStorySubsystem::EnsureHUD()
{
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	APlayerController* PC = GetPC();
	if (!World || !PC || !PC->IsLocalController())
	{
		return;
	}
	if (HUD && HUDWorld.Get() == World && HUD->IsInViewport())
	{
		return;
	}
	HUD = CreateWidget<UBBStoryHUD>(PC, UBBStoryHUD::StaticClass());
	if (!HUD)
	{
		return;
	}
	HUD->AddToViewport(5);
	HUD->SetVisibility(bHUDHidden ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	HUDWorld = World;
	HUD->SetObjective(Objective, ObjectiveCue, false);
	if (Queue.IsValidIndex(LineIndex))
	{
		HUD->ShowLine(Queue[LineIndex]);
	}
	// A new world means a new pawn: re-apply the lock if a conversation is still running.
	if (bPlayerLocked)
	{
		SetPlayerLocked(true);
	}
}

void UBBStorySubsystem::ShowChoice(ABBInteractSpot* Spot, const FString& Question, const FString& Yes, const FString& No)
{
	if (IsPlayingLines() || bChoiceOpen)
	{
		return;
	}
	ChoiceSpot = Spot;
	ChoiceTexts[0] = Question;
	ChoiceTexts[1] = Yes;
	ChoiceTexts[2] = No;
	ChoiceIndex = 0;
	ChoiceTime = 0.f;
	InjectChoice = -1;
	bChoiceOpen = true;
	bPrevToggle = true; // ignore a key that is already held
	bPrevDirect = true;
	SetPlayerLocked(true);
	CurrentPrompt.Reset();
	if (HUD)
	{
		HUD->SetPrompt(FString());
		HUD->ShowChoice(Question, Yes, No, ChoiceIndex);
	}
	UE_LOG(LogBBStory, Display, TEXT("STORY choice: %s"), *Question);
}

void UBBStorySubsystem::CloseChoice(bool bYes)
{
	bChoiceOpen = false;
	if (HUD)
	{
		HUD->HideChoice();
	}
	SetPlayerLocked(false);
	UE_LOG(LogBBStory, Display, TEXT("STORY choice answered: %s"), bYes ? TEXT("yes") : TEXT("no"));
	ABBInteractSpot* Spot = ChoiceSpot.Get();
	ChoiceSpot.Reset();
	if (bYes && Spot)
	{
		Spot->ConfirmUse(this);
	}
}

ABBInteractSpot* UBBStorySubsystem::FindFocusSpot(APlayerController* PC) const
{
	const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return nullptr;
	}
	ABBInteractSpot* Best = nullptr;
	float BestDistSq = TNumericLimits<float>::Max();
	for (const TWeakObjectPtr<ABBInteractSpot>& Weak : Spots)
	{
		ABBInteractSpot* Spot = Weak.Get();
		if (!Spot || Spot->GetWorld() != Pawn->GetWorld() || !Spot->IsPlayerInside() || !Spot->IsAvailable(this))
		{
			continue;
		}
		const float DistSq = FVector::DistSquared(Spot->GetActorLocation(), Pawn->GetActorLocation());
		if (DistSq < BestDistSq)
		{
			BestDistSq = DistSq;
			Best = Spot;
		}
	}
	return Best;
}

void UBBStorySubsystem::RegisterAreaMusic(ABBAreaMusic* Area)
{
	// A level can stream another one in (the lobby and the backstage show the hall): the table of the level that was
	// opened (its persistent level) wins over a streamed level's table.
	ABBAreaMusic* Cur = AreaMusic.Get();
	const bool bCurPersistent = Cur && Cur->GetWorld() == Area->GetWorld() && Cur->GetLevel() == Cur->GetWorld()->PersistentLevel;
	const bool bNewPersistent = Area->GetWorld() && Area->GetLevel() == Area->GetWorld()->PersistentLevel;
	if (!Cur || Cur->GetWorld() != Area->GetWorld() || bNewPersistent || !bCurPersistent)
	{
		AreaMusic = Area;
	}
}

void UBBStorySubsystem::UnregisterAreaMusic(ABBAreaMusic* Area)
{
	if (AreaMusic.Get() == Area)
	{
		AreaMusic = nullptr;
	}
}

FString UBBStorySubsystem::GetAreaMusicDebug() const
{
	if (!AreaComp || !AreaSound || bAreaPaused || AreaFade < 0.05f)
	{
		return FString();
	}
	return FString::Printf(TEXT("%s fade %.2f ducked %d"), *AreaSound->GetName(), AreaFade, bMusicDucked ? 1 : 0);
}

void UBBStorySubsystem::TickMusic(float DeltaSeconds)
{
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!World || !World->IsGameWorld())
	{
		return;
	}
	const float Dt = FMath::Min(DeltaSeconds, 0.1f);

	// ---- which track: the last entry of the level's table whose flags match. No table registered (between two
	// levels while the next one loads): keep what plays, so a track shared by two levels runs on without a dip.
	USoundBase* Want = AreaSound;
	float WantVolume = AreaVolume;
	if (ABBAreaMusic* Area = AreaMusic.Get())
	{
		const FBBAreaMusicEntry* E = Area->GetActiveEntry(this);
		Want = E ? E->Music.Get() : nullptr;
		WantVolume = E ? E->Volume : 0.f;
	}

	// ---- other music on: a fight, a staged action's music (the area track fades out and pauses, then resumes)
	bool bOtherMusic = bFightActive || IsInBeatSession() || bMovieActive;
	if (!bOtherMusic)
	{
		for (TActorIterator<ABBBeatFight> It(World); It && !bOtherMusic; ++It)
		{
			bOtherMusic = It->IsMusicPlaying() || It->IsFightUIVisible();
		}
		for (TActorIterator<ABBFlagAction> It(World); It && !bOtherMusic; ++It)
		{
			bOtherMusic = It->IsMusicPlaying();
		}
		// title menu, opening cutscene and phone (back at the start after the ending the old flags are still set)
		for (TActorIterator<ABBTitleDirector> It(World); It && !bOtherMusic; ++It)
		{
			const FString S = It->GetStateName();
			bOtherMusic = S == TEXT("Title") || S == TEXT("FadeOut") || S == TEXT("Phone") || S == TEXT("Cutscene");
		}
	}

	if (Want != AreaSound)
	{
		// cross-fade: the old track fades out on its own
		if (AreaOldComp)
		{
			AreaOldComp->Stop();
			AreaOldComp->DestroyComponent();
		}
		AreaOldComp = AreaComp;
		AreaOldVolume = AreaVolume;
		AreaOldFade = bAreaPaused ? 0.f : AreaFade;
		AreaComp = nullptr;
		AreaSound = Want;
		AreaFade = 0.f;
		bAreaPaused = false;
		if (Want)
		{
			AreaComp = UGameplayStatics::CreateSound2D(World, Want, 0.001f, 1.f, 0.f, nullptr, /*bPersistAcrossLevelTransition*/ true, /*bAutoDestroy*/ false);
			if (AreaComp)
			{
				AreaComp->bIsMusic = true;
				AreaComp->Play();
			}
			UE_LOG(LogBBStory, Display, TEXT("AREA MUSIC -> %s"), *Want->GetName());
		}
		else
		{
			UE_LOG(LogBBStory, Display, TEXT("AREA MUSIC -> none"));
		}
	}
	AreaVolume = WantVolume;

	if (AreaComp)
	{
		const float Target = bOtherMusic ? 0.f : 1.f;
		// in 3 s, out in 1.5 s
		AreaFade = Target > AreaFade ? FMath::Min(Target, AreaFade + Dt / 3.f) : FMath::Max(Target, AreaFade - Dt / 1.5f);
		if (AreaFade <= 0.f && bOtherMusic)
		{
			if (!bAreaPaused)
			{
				AreaComp->SetPaused(true);
				bAreaPaused = true;
			}
		}
		else
		{
			if (bAreaPaused)
			{
				AreaComp->SetPaused(false);
				bAreaPaused = false;
			}
			if (!AreaComp->IsPlaying())
			{
				AreaComp->Play();
			}
			AreaComp->SetVolumeMultiplier(FMath::Max(0.001f, AreaVolume * AreaFade * AreaFade));
		}
	}
	if (AreaOldComp)
	{
		AreaOldFade -= Dt / 2.5f;
		if (AreaOldFade <= 0.f)
		{
			AreaOldComp->Stop();
			AreaOldComp->DestroyComponent();
			AreaOldComp = nullptr;
		}
		else
		{
			AreaOldComp->SetVolumeMultiplier(FMath::Max(0.001f, AreaOldVolume * AreaOldFade * AreaOldFade));
		}
	}

	// ---- duck every music track (sound class SC_BB_Music) while cutscene subtitles are up, so a voice added later is
	// not covered. Not during fights (the beat must stay loud). Released 0.8 s after the last line (no pumping
	// between two line groups).
	NoLineTime = IsPlayingLines() ? 0.f : NoLineTime + Dt;
	const bool bWantDuck = NoLineTime < 0.8f && !bFightActive && !IsInBeatSession();
	if (bWantDuck != bMusicDucked)
	{
		if (!DuckMix)
		{
			DuckMix = LoadObject<USoundMix>(nullptr, TEXT("/Game/BeatBreaker/Audio/MIX_BB_Dialogue.MIX_BB_Dialogue"));
		}
		if (DuckMix)
		{
			if (bWantDuck)
			{
				UGameplayStatics::PushSoundMixModifier(World, DuckMix);
			}
			else
			{
				UGameplayStatics::PopSoundMixModifier(World, DuckMix);
			}
		}
		bMusicDucked = bWantDuck;
	}
}

bool UBBStorySubsystem::Tick(float DeltaSeconds)
{
	TickMusic(DeltaSeconds);
	EnsureHUD();
	APlayerController* PC = GetPC();
	if (!PC)
	{
		return true;
	}

#if !UE_BUILD_SHIPPING
	{
		const bool bDevDown = PC->IsInputKeyDown(EKeys::F9);
		if (bDevDown && !bPrevDevKey && DevJumpStage == 0)
		{
			DevJumpToRadio();
		}
		bPrevDevKey = bDevDown;
	}
#endif
	if (DevJumpStage > 0)
	{
		TickDevJump(PC);
		return true;
	}

	// Edge-detect keys ourselves so we do not depend on the order of input processing.
	const bool bInteractDown = PC->IsInputKeyDown(EKeys::F);
	const bool bNextDown = PC->IsInputKeyDown(EKeys::Enter) || PC->IsInputKeyDown(EKeys::LeftMouseButton);
	const bool bSkipDown = PC->IsInputKeyDown(EKeys::Tab);
	const bool bInteractPressed = (bInteractDown && !bPrevInteract) || bInjectInteract;
	const bool bNextPressed = (bNextDown && !bPrevNext) || bInteractPressed;
	const bool bSkipPressed = (bSkipDown && !bPrevSkip) || bInjectSkip;
	const bool bAttackDown = PC->IsInputKeyDown(EKeys::LeftMouseButton) || bInteractDown;
	const bool bAttackPressed = (bAttackDown && !bPrevAttack) || bInjectAttack || bInjectInteract;
	bPrevInteract = bInteractDown;
	bPrevNext = bNextDown;
	bPrevSkip = bSkipDown;
	bPrevAttack = bAttackDown;
	bInjectInteract = false;
	bInjectSkip = false;
	bInjectAttack = false;

	if (ClockStopAt >= 0.0 && bClockRunning && GetClockNow() >= ClockStopAt)
	{
		bClockRunning = false;
	}
	TickPresentation(DeltaSeconds);
	TickMovie();

	// Real fight: lines run on their own, the fight actor reads the keys itself.
	if (bFightActive)
	{
		CurrentPrompt.Reset();
		if (HUD)
		{
			HUD->SetPrompt(FString());
		}
		if (IsPlayingLines())
		{
			LineTime += DeltaSeconds;
			if (LineDuration > 0.f && LineTime >= LineDuration)
			{
				AdvanceLine();
			}
		}
		return true;
	}

	// Beat performance: left mouse / F attack, Tab ends it as cleared (test shortcut, like the old stand-in).
	if (IsInBeatSession())
	{
		TickBeat(PC, DeltaSeconds, bAttackPressed, bSkipPressed && !IsPlayingLines());
		if (IsInBeatSession())
		{
			CurrentPrompt.Reset();
			if (HUD)
			{
				HUD->SetPrompt(FString());
			}
			if (IsPlayingLines())
			{
				// Lines during a performance advance on their own: the attack keys belong to the fight.
				LineTime += DeltaSeconds;
				if (LineDuration > 0.f && LineTime >= LineDuration)
				{
					AdvanceLine();
				}
			}
			return true;
		}
	}
	TickBeat(PC, DeltaSeconds, false, false);

	if (bChoiceOpen)
	{
		ChoiceTime += DeltaSeconds;
		const bool bToggleDown = PC->IsInputKeyDown(EKeys::Up) || PC->IsInputKeyDown(EKeys::Down) || PC->IsInputKeyDown(EKeys::Left) || PC->IsInputKeyDown(EKeys::Right)
			|| PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::D);
		const bool bOne = PC->IsInputKeyDown(EKeys::One);
		const bool bTwo = PC->IsInputKeyDown(EKeys::Two);
		const bool bDirectDown = bOne || bTwo;
		const bool bCancel = bSkipPressed; // Tab = second option. Esc is kept for the game menu.
		int32 Picked = InjectChoice;
		InjectChoice = -1;
		if (Picked < 0 && bDirectDown && !bPrevDirect)
		{
			Picked = bOne ? 0 : 1;
		}
		if (bToggleDown && !bPrevToggle)
		{
			ChoiceIndex = 1 - ChoiceIndex;
			if (HUD)
			{
				HUD->ShowChoice(ChoiceTexts[0], ChoiceTexts[1], ChoiceTexts[2], ChoiceIndex);
			}
		}
		bPrevToggle = bToggleDown;
		bPrevDirect = bDirectDown;
		if (Picked < 0 && bCancel)
		{
			Picked = 1;
		}
		if (Picked < 0 && bNextPressed && ChoiceTime > 0.25f)
		{
			Picked = ChoiceIndex;
		}
		if (Picked >= 0)
		{
			CloseChoice(Picked == 0);
		}
		return true;
	}

	if (IsPlayingLines())
	{
		CurrentPrompt.Reset();
		if (HUD)
		{
			HUD->SetPrompt(FString());
		}
		LineTime += DeltaSeconds;
		if (bSkipPressed)
		{
			FinishLines();
		}
		// Cutscene lines keep their timing (walks and cues are staged on it); only Tab leaves them early.
		else if ((bNextPressed && LineTime > 0.2f && !(Queue.IsValidIndex(LineIndex) && Queue[LineIndex].bCinematic && LineDuration > 0.f))
			|| (LineDuration > 0.f && LineTime >= LineDuration))
		{
			AdvanceLine();
		}
		return true;
	}

	ABBInteractSpot* Focus = FindFocusSpot(PC);
	CurrentPrompt = Focus ? Focus->GetPromptText(this) : ExternalPrompt;
	if (HUD)
	{
		HUD->SetPrompt(CurrentPrompt);
	}
	if (Focus && bInteractPressed)
	{
		Focus->Use(this);
	}
	else if (!Focus && bAttackPressed && ShouldShowBeatGuide())
	{
		// Beat guide without a fight (final performance): presses are judged, nothing can be lost.
		OnAttack(PC);
	}
	return true;
}

// ---------------- Beat clock ----------------

double UBBStorySubsystem::GetClockNow() const
{
	const UGameInstance* GI = GetGameInstance();
	const UWorld* World = GI ? GI->GetWorld() : nullptr;
	return World ? World->GetAudioTimeSeconds() : 0.0;
}

int32 UBBStorySubsystem::StartBeatClock(float Bpm, float FirstBeat, float SongTimeAtStart, const FString& Label, bool bShowGuide)
{
	++ClockId;
	bClockRunning = Bpm > 1.f;
	BeatLength = 60.f / FMath::Max(Bpm, 1.f);
	FirstBeatTime = FirstBeat;
	// The track is heard AudioLatency later than the clock time at which it was started.
	ClockSongZero = GetClockNow() - SongTimeAtStart + AudioLatency;
	ClockStopAt = -1.0;
	BeatLabel = Label;
	bBeatGuide = bShowGuide;
	UE_LOG(LogBBStory, Display, TEXT("BEAT clock %d: %.1f BPM, first beat %.3f, track at %.2f (%s)"), ClockId, Bpm, FirstBeat, SongTimeAtStart, *Label);
	return ClockId;
}

void UBBStorySubsystem::StopBeatClock(int32 Id, float Delay)
{
	if (Id != ClockId || !bClockRunning)
	{
		return;
	}
	ClockStopAt = GetClockNow() + FMath::Max(Delay, 0.f);
	if (Delay <= 0.f)
	{
		bClockRunning = false;
	}
}

bool UBBStorySubsystem::IsBeatClockRunning() const
{
	return bClockRunning && (ClockStopAt < 0.0 || GetClockNow() < ClockStopAt);
}

double UBBStorySubsystem::GetBeatPosition() const
{
	return (GetClockNow() - ClockSongZero - FirstBeatTime) / FMath::Max(BeatLength, 0.01f);
}

double UBBStorySubsystem::GetTimeToBeat(int32 Every, double MinLead) const
{
	const double Now = GetBeatPosition();
	const double Earliest = Now + MinLead / FMath::Max(BeatLength, 0.01f);
	const int32 Step = FMath::Max(Every, 1);
	const double Target = FMath::CeilToDouble(Earliest / Step) * Step;
	return (Target - Now) * BeatLength;
}

EBBBeatJudge UBBStorySubsystem::JudgeNow(float& OutOffset) const
{
	OutOffset = 0.f;
	if (!IsBeatClockRunning())
	{
		return EBBBeatJudge::Miss;
	}
	const double Pos = GetBeatPosition();
	OutOffset = static_cast<float>((Pos - FMath::RoundToDouble(Pos)) * BeatLength);
	const float Abs = FMath::Abs(OutOffset);
	return Abs <= 0.06f ? EBBBeatJudge::Perfect : Abs <= 0.12f ? EBBBeatJudge::Good : EBBBeatJudge::Miss;
}

// ---------------- Beat performance ----------------

void UBBStorySubsystem::StartBeatSession(ABBInteractSpot* Spot)
{
	APlayerController* PC = GetPC();
	if (!Spot || IsInBeatSession() || !PC)
	{
		return;
	}
	LoadBeatAssets();
	SessionSpot = Spot;
	SessionPoints = 0.f;
	Combo = 0;
	ChainStep = 0;
	bHalfToastShown = false;
	if (ACharacter* Character = Cast<ACharacter>(PC->GetPawn()))
	{
		if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
		{
			Move->StopMovementImmediately();
			Move->DisableMovement();
		}
		if (AActor* Opponent = Spot->BeatOpponent)
		{
			FVector Dir = Opponent->GetActorLocation() - Character->GetActorLocation();
			Dir.Z = 0.f;
			if (!Dir.IsNearlyZero())
			{
				Character->SetActorRotation(FRotator(0.f, Dir.Rotation().Yaw, 0.f));
				// Camera a little to the side so the opponent is not hidden behind Leon's back.
				PC->SetControlRotation(FRotator(-10.f, Dir.Rotation().Yaw - 16.f, 0.f));
			}
		}
	}
	CurrentPrompt.Reset();
	if (HUD)
	{
		HUD->SetPrompt(FString());
		HUD->ShowToast(Spot->BeatMode == EBBBeatMode::Restore ? TEXT("기록 대조 시작   ·   박자에 맞춰 공격") : TEXT("전투 시작   ·   박자에 맞춰 공격"));
	}
	UE_LOG(LogBBStory, Display, TEXT("BEAT session start: %s goal %.0f"), *Spot->GetActorNameOrLabel(), Spot->BeatGoal);
}

void UBBStorySubsystem::TickBeat(APlayerController* PC, float DeltaSeconds, bool bAttackPressed, bool bSkipPressed)
{
	if (AttackAnimEnd >= 0.0 && GetClockNow() >= AttackAnimEnd)
	{
		StopAttackAnim(PC);
	}
	if (!SessionSpot.IsValid())
	{
		return;
	}
	if (bSkipPressed)
	{
		SessionPoints = SessionSpot->BeatGoal;
		EndBeatSession(true);
		return;
	}
	if (bAttackPressed)
	{
		OnAttack(PC);
	}
}

void UBBStorySubsystem::LoadBeatAssets()
{
	if (bBeatAssetsLoaded)
	{
		return;
	}
	bBeatAssetsLoaded = true;
	HitSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_Hit.SW_BB_Hit"));
	SoftHitSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_HitSoft.SW_BB_HitSoft"));
	HitShake = LoadClass<UCameraShakeBase>(nullptr, TEXT("/Game/Variant_Combat/Blueprints/BP_CameraShake_Hit_Enemy.BP_CameraShake_Hit_Enemy_C"));
}

void UBBStorySubsystem::OnAttack(APlayerController* PC)
{
	LoadBeatAssets();
	float Offset = 0.f;
	const EBBBeatJudge Judge = JudgeNow(Offset);
	const double Now = GetClockNow();
	ChainStep = (Now - LastAttackTime < 1.2) ? (ChainStep % 3) + 1 : 1;
	LastAttackTime = Now;
	Combo = Judge == EBBBeatJudge::Miss ? 0 : Combo + 1;

	ABBInteractSpot* Spot = SessionSpot.Get();
	if (Spot)
	{
		float Points = 0.f;
		if (Spot->BeatMode == EBBBeatMode::Restore)
		{
			Points = Judge == EBBBeatJudge::Perfect ? 4.f : Judge == EBBBeatJudge::Good ? 3.f : 2.f;
		}
		else
		{
			const float Base = ChainStep == 3 ? 15.f : 10.f;
			Points = Base * (Judge == EBBBeatJudge::Perfect ? 1.5f : Judge == EBBBeatJudge::Good ? 1.2f : 1.f);
		}
		SessionPoints = FMath::Min(SessionPoints + Points, Spot->BeatGoal);
		PlayAttackAnim(PC);
	}

	const bool bOnBeat = Judge != EBBBeatJudge::Miss;
	if (USoundBase* Sound = bOnBeat ? HitSound.Get() : SoftHitSound.Get())
	{
		UGameplayStatics::PlaySound2D(this, Sound, bOnBeat ? 0.9f : 0.6f);
	}
	if (Spot && HitShake && PC)
	{
		PC->ClientStartCameraShake(HitShake, Judge == EBBBeatJudge::Perfect ? 0.8f : Judge == EBBBeatJudge::Good ? 0.5f : 0.25f);
	}
	if (HUD)
	{
		HUD->ShowJudge(Judge, Combo, Offset);
	}
	UE_LOG(LogBBStory, Display, TEXT("BEAT %s %+.3f s  combo %d  progress %.0f"),
		Judge == EBBBeatJudge::Perfect ? TEXT("PERFECT") : Judge == EBBBeatJudge::Good ? TEXT("GOOD") : TEXT("MISS"), Offset, Combo, SessionPoints);

	if (Spot && !bHalfToastShown && !Spot->HalfwayToast.IsEmpty() && SessionPoints >= Spot->BeatGoal * 0.5f)
	{
		bHalfToastShown = true;
		if (HUD)
		{
			HUD->ShowToast(Spot->HalfwayToast);
		}
	}
	if (Spot && SessionPoints >= Spot->BeatGoal)
	{
		EndBeatSession(true);
	}
}

void UBBStorySubsystem::PlayAttackAnim(APlayerController* PC)
{
	ABBInteractSpot* Spot = SessionSpot.Get();
	ACharacter* Character = PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr;
	if (!Spot || !Spot->AttackAnim || !Character || !Character->GetMesh())
	{
		return;
	}
	if (AActor* Opponent = Spot->BeatOpponent)
	{
		FVector Dir = Opponent->GetActorLocation() - Character->GetActorLocation();
		Dir.Z = 0.f;
		if (!Dir.IsNearlyZero())
		{
			Character->SetActorRotation(FRotator(0.f, Dir.Rotation().Yaw, 0.f));
		}
	}
	USkeletalMeshComponent* Mesh = Character->GetMesh();
	const float Rate = FMath::Max(Spot->AttackAnimRate, 0.1f);
	const float Length = Spot->AttackAnim->GetPlayLength();
	const float Start = FMath::Clamp(Spot->AttackAnimStart, 0.f, Length);
	Mesh->PlayAnimation(Spot->AttackAnim, false);
	Mesh->SetPlayRate(Rate);
	Mesh->SetPosition(Start, false);
	AttackAnimEnd = GetClockNow() + (Length - Start) / Rate;
}

void UBBStorySubsystem::StopAttackAnim(APlayerController* PC)
{
	if (AttackAnimEnd < 0.0)
	{
		return;
	}
	AttackAnimEnd = -1.0;
	ACharacter* Character = PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr;
	if (Character && Character->GetMesh())
	{
		Character->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	}
}

void UBBStorySubsystem::EndBeatSession(bool bCompleted)
{
	ABBInteractSpot* Spot = SessionSpot.Get();
	SessionSpot.Reset();
	APlayerController* PC = GetPC();
	StopAttackAnim(PC);
	if (ACharacter* Character = PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr)
	{
		if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
		{
			Move->SetMovementMode(MOVE_Walking);
		}
	}
	UE_LOG(LogBBStory, Display, TEXT("BEAT session end (%s)"), bCompleted ? TEXT("cleared") : TEXT("stopped"));
	if (bCompleted && Spot)
	{
		if (HUD)
		{
			HUD->ShowToast(Spot->BeatTitle + (Spot->BeatMode == EBBBeatMode::Restore ? TEXT("   완료") : TEXT("   제압")));
		}
		Spot->FinishBeat(this);
	}
}
// [AI] 끝
