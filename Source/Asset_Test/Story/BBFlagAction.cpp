// [AI: Claude, ChatGPT] 시작 - 플래그에 따른 조명·액터·음악·화면 페이드 변경과 상태 복원 코드 초안 생성 후 팀원이 수정
#include "Story/BBFlagAction.h"

#include "Story/BBStorySubsystem.h"
#include "Animation/AnimationAsset.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/LightComponent.h"
#include "Engine/GameInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogBBFlagAction, Log, All);

namespace
{
	// Brightness each light had before any action touched it. Shared by all actions, so the order of
	// BeginPlay does not matter when several actions switch the same light on and off.
	TMap<TWeakObjectPtr<ULightComponent>, float>& OriginalIntensity()
	{
		static TMap<TWeakObjectPtr<ULightComponent>, float> Map;
		return Map;
	}

	// (2026-12-13) Runtime tag: an action whose flag was already set on this load has shown the actor.
	const FName& StoryShownTag()
	{
		static const FName Tag(TEXT("BBStoryShown"));
		return Tag;
	}
}

void ABBFlagAction::SnapActorToFloor(AActor* Actor)
{
	UWorld* World = Actor ? Actor->GetWorld() : nullptr;
	USkeletalMeshComponent* Mesh = Actor ? Actor->FindComponentByClass<USkeletalMeshComponent>() : nullptr;
	if (!World || !Mesh || !Mesh->GetSkeletalMeshAsset())
	{
		return;
	}
	const FVector Loc = Actor->GetActorLocation();
	FCollisionQueryParams Params(SCENE_QUERY_STAT(BBSnapFloor), false, Actor);
	if (APawn* Pawn = UGameplayStatics::GetPlayerPawn(Actor, 0))
	{
		Params.AddIgnoredActor(Pawn);
	}
	FHitResult Hit;
	if (!World->LineTraceSingleByChannel(Hit, Loc + FVector(0.f, 0.f, 120.f), Loc - FVector(0.f, 0.f, 400.f), ECC_Visibility, Params))
	{
		return;
	}
	// Sole of the mesh = bottom of its imported (ref pose) bounds, in world space.
	const FBoxSphereBounds B = Mesh->GetSkeletalMeshAsset()->GetImportedBounds();
	const float SoleZ = Mesh->GetComponentTransform().TransformPosition(FVector(0.f, 0.f, B.Origin.Z - B.BoxExtent.Z)).Z;
	const float Delta = Hit.ImpactPoint.Z + 0.5f - SoleZ;
	if (FMath::Abs(Delta) > 0.5f && FMath::Abs(Delta) < 300.f)
	{
		Actor->SetActorLocation(Loc + FVector(0.f, 0.f, Delta), false, nullptr, ETeleportType::TeleportPhysics);
	}
}

ABBFlagAction::ABBFlagAction()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

UBBStorySubsystem* ABBFlagAction::GetStory() const
{
	return GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
}

void ABBFlagAction::BeginPlay()
{
	Super::BeginPlay();

	// Remember how bright the lights are meant to be before anything changes them.
	for (const TArray<TObjectPtr<AActor>>* List : { &LightsOn, &LightsOff })
	{
		for (AActor* Actor : *List)
		{
			if (ULightComponent* Light = Actor ? Actor->FindComponentByClass<ULightComponent>() : nullptr)
			{
				if (!OriginalIntensity().Contains(Light))
				{
					OriginalIntensity().Add(Light, Light->Intensity);
				}
				StoredIntensity.Add(Light, OriginalIntensity()[Light]);
			}
		}
	}

	UBBStorySubsystem* Story = GetStory();
	if (Story && !TriggerFlag.IsNone() && Story->HasFlag(TriggerFlag))
	{
		ApplyEndStateInstantly();
		return;
	}

	// Start state: what this action reveals is hidden / dark.
	// (2026-12-13 fix) ...unless an action whose flag is already set has shown it on this load (BeginPlay order is arbitrary:
	// after a level load / F9, Act_ReunionFreeKane hid Kane's sticks again right after Act_StageCast had shown them).
	for (AActor* Actor : ShowActors)
	{
		if (Actor && !Actor->Tags.Contains(StoryShownTag()))
		{
			SetActorShown(Actor, false);
		}
	}
	for (AActor* Actor : LightsOn)
	{
		if (ULightComponent* Light = Actor ? Actor->FindComponentByClass<ULightComponent>() : nullptr)
		{
			Light->SetIntensity(0.f);
		}
	}

	if (Story)
	{
		Story->OnFlagChanged.AddUObject(this, &ABBFlagAction::OnStoryFlagChanged);
	}
}

void ABBFlagAction::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->OnFlagChanged.RemoveAll(this);
	}
	GetWorldTimerManager().ClearAllTimersForObject(this);
	Super::EndPlay(EndPlayReason);
}

void ABBFlagAction::OnStoryFlagChanged(FName Flag)
{
	UBBStorySubsystem* Story = GetStory();
	if (!Story)
	{
		return;
	}
	if (!MusicStopFlag.IsNone() && Flag == MusicStopFlag && Story->HasFlag(MusicStopFlag) && MusicComponent)
	{
		MusicComponent->FadeOut(2.f, 0.f);
		MusicComponent = nullptr;
		Story->StopBeatClock(BeatClockId, 2.f);   // beats still count while the music fades (finishing moves)
	}
	if (!PlayerAnimStopFlag.IsNone() && Flag == PlayerAnimStopFlag && Story->HasFlag(PlayerAnimStopFlag))
	{
		StopPlayerAnim();
	}
	if (bScheduled || Flag != TriggerFlag || !Story->HasFlag(TriggerFlag))
	{
		return;
	}
	bScheduled = true;
	if (Delay > 0.f)
	{
		GetWorldTimerManager().SetTimer(RunTimer, this, &ABBFlagAction::Run, Delay, false);
	}
	else
	{
		Run();
	}
}

void ABBFlagAction::SetActorShown(AActor* Actor, bool bShown)
{
	if (!Actor)
	{
		return;
	}
	Actor->SetActorHiddenInGame(!bShown);
	Actor->SetActorEnableCollision(bShown);
}

float ABBFlagAction::GetStoredIntensity(ULightComponent* Light) const
{
	const float* Found = StoredIntensity.Find(Light);
	return Found ? *Found : (Light ? Light->Intensity : 0.f);
}

void ABBFlagAction::Run()
{
	bRan = true;
	UE_LOG(LogBBFlagAction, Display, TEXT("STORY action %s (flag %s)"), *GetActorNameOrLabel(), *TriggerFlag.ToString());

	for (AActor* Actor : ShowActors)
	{
		SetActorShown(Actor, true);
	}
	for (AActor* Actor : HideActors)
	{
		SetActorShown(Actor, false);
	}
	if (MoveActor && MoveTarget)
	{
		MoveActor->SetActorLocationAndRotation(MoveTarget->GetActorLocation(), MoveTarget->GetActorRotation(), false, nullptr, ETeleportType::TeleportPhysics);
		if (bSnapToFloor)
		{
			SnapActorToFloor(MoveActor);
		}
	}
	if (PlayerTarget)
	{
		APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
		if (APawn* Pawn = PC ? PC->GetPawn() : nullptr)
		{
			const FRotator Rot(0.f, PlayerTarget->GetActorRotation().Yaw, 0.f);
			Pawn->TeleportTo(PlayerTarget->GetActorLocation(), Rot);
			PC->SetControlRotation(FRotator(PlayerViewYawOffset != 0.f ? -8.f : 0.f, Rot.Yaw + PlayerViewYawOffset, 0.f));
		}
	}
	// Music (and its beat clock) first, so the animations below can line up with the beat.
	if (Music)
	{
		MusicComponent = UGameplayStatics::CreateSound2D(this, Music, MusicVolume, 1.f, MusicStartTime, nullptr, false, false);
		if (MusicComponent)
		{
			MusicComponent->bOverridePriority = true;   // music never gives its voice to effect bursts
			MusicComponent->Priority = 100.f;
			MusicComponent->Play(MusicStartTime);
		}
		if (UBBStorySubsystem* Story = GetStory(); Story && MusicBPM > 0.f)
		{
			BeatClockId = Story->StartBeatClock(MusicBPM, MusicFirstBeat, MusicStartTime, BeatLabel, bShowBeatGuide);
		}
	}

	PlayActorAnim();
	StartPlayerAnim();

	// Lights: each one fades in turn.
	Fades.Reset();
	FadeClock = 0.f;
	int32 Index = 0;
	for (AActor* Actor : LightsOn)
	{
		if (ULightComponent* Light = Actor ? Actor->FindComponentByClass<ULightComponent>() : nullptr)
		{
			Fades.Add({ Light, Light->Intensity, GetStoredIntensity(Light), LightStagger * Index++ });
		}
	}
	Index = 0;
	for (AActor* Actor : LightsOff)
	{
		if (ULightComponent* Light = Actor ? Actor->FindComponentByClass<ULightComponent>() : nullptr)
		{
			Fades.Add({ Light, Light->Intensity, 0.f, LightStagger * Index++ });
		}
	}
	LookClock = -1.f;
	if (LookTarget)
	{
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		{
			LookFrom = PC->GetControlRotation();
			LookClock = 0.f;
		}
	}
	SetActorTickEnabled(Fades.Num() > 0 || LookClock >= 0.f);

	if (ScreenFade != EBBScreenFade::None)
	{
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0); PC && PC->PlayerCameraManager)
		{
			const bool bToBlack = ScreenFade == EBBScreenFade::ToBlack;
			PC->PlayerCameraManager->StartCameraFade(bToBlack ? 0.f : 1.f, bToBlack ? 1.f : 0.f, FMath::Max(FadeTime, 0.01f), FLinearColor::Black, false, bToBlack);
		}
	}

	if (bClearObjective)
	{
		if (UBBStorySubsystem* Story = GetStory())
		{
			Story->SetObjective(FString());
		}
	}

	if (!OpenLevel.IsNone())
	{
		GetWorldTimerManager().SetTimer(LevelTimer, this, &ABBFlagAction::DoOpenLevel, FMath::Max(OpenLevelDelay, 0.01f), false);
	}

	if (Lines.Num() > 0 || FlagsToSet.Num() > 0 || !Objective.IsEmpty())
	{
		if (LinesDelay > 0.f)
		{
			GetWorldTimerManager().SetTimer(LinesTimer, this, &ABBFlagAction::RunLines, LinesDelay, false);
		}
		else
		{
			RunLines();
		}
	}
}

void ABBFlagAction::DoOpenLevel()
{
	UE_LOG(LogBBFlagAction, Display, TEXT("STORY open level %s"), *OpenLevel.ToString());
	UGameplayStatics::OpenLevel(this, OpenLevel);
}

void ABBFlagAction::RunLines()
{
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->PlayLines(Lines, bLockPlayer, FlagsToSet, Objective);
	}
}

void ABBFlagAction::ApplyEndStateInstantly()
{
	bRan = true;
	bScheduled = true;
	for (AActor* Actor : ShowActors)
	{
		SetActorShown(Actor, true);
		if (Actor)
		{
			Actor->Tags.AddUnique(StoryShownTag());
		}
	}
	for (AActor* Actor : HideActors)
	{
		SetActorShown(Actor, false);
		if (Actor)
		{
			Actor->Tags.Remove(StoryShownTag());
		}
	}
	if (MoveActor && MoveTarget)
	{
		MoveActor->SetActorLocationAndRotation(MoveTarget->GetActorLocation(), MoveTarget->GetActorRotation(), false, nullptr, ETeleportType::TeleportPhysics);
		if (bSnapToFloor)
		{
			SnapActorToFloor(MoveActor);
		}
	}
	for (AActor* Actor : LightsOff)
	{
		if (ULightComponent* Light = Actor ? Actor->FindComponentByClass<ULightComponent>() : nullptr)
		{
			Light->SetIntensity(0.f);
		}
	}
	// LightsOn keep their level brightness.
	if (bActorAnimLoop)
	{
		PlayActorAnim();
	}
}

namespace
{
	/** Plays Anim on Mesh; with a running beat clock and Beats > 0 the anim is time-stretched and phased so HitTime falls on a beat. */
	void PlayOnBeat(UBBStorySubsystem* Story, USkeletalMeshComponent* Mesh, UAnimationAsset* Anim, bool bLoop, float Beats, float HitTime)
	{
		Mesh->PlayAnimation(Anim, bLoop);
		if (!Story || !Story->IsBeatClockRunning() || Beats <= 0.f)
		{
			return;
		}
		const float Length = Anim->GetPlayLength();
		const float Rate = Length / (Beats * Story->GetBeatLength());
		Mesh->SetPlayRate(Rate);
		// Short cycles (up to a bar) put the hit on the downbeat; long ones (a whole dance loop) on any beat.
		const int32 Every = Beats <= 4.f ? FMath::Max(1, FMath::RoundToInt(Beats)) : 1;
		const double Lead = Story->GetTimeToBeat(Every, 0.0);
		float Pos = HitTime - Rate * static_cast<float>(Lead);
		Pos = FMath::Fmod(Pos, Length);
		if (Pos < 0.f)
		{
			Pos += Length;
		}
		Mesh->SetPosition(Pos, false);
		UE_LOG(LogBBFlagAction, Display, TEXT("BEAT anim %s: rate %.3f, start %.3f s, hit on beat in %.3f s"), *Anim->GetName(), Rate, Pos, Lead);
	}
}

void ABBFlagAction::PlayActorAnim()
{
	if (!AnimActor || !ActorAnim)
	{
		return;
	}
	if (USkeletalMeshComponent* Mesh = AnimActor->FindComponentByClass<USkeletalMeshComponent>())
	{
		PlayOnBeat(GetStory(), Mesh, ActorAnim, bActorAnimLoop, ActorAnimBeats, ActorAnimHitTime);
	}
}

void ABBFlagAction::StartPlayerAnim()
{
	ACharacter* Character = PlayerAnim ? UGameplayStatics::GetPlayerCharacter(this, 0) : nullptr;
	if (!Character || !Character->GetMesh())
	{
		return;
	}
	if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
	{
		Move->StopMovementImmediately();
		Move->DisableMovement();
	}
	bPlayerAnimPlaying = true;
	UBBStorySubsystem* Story = GetStory();
	if (bPlayerAnimOnBeat && !bPlayerAnimLoop && Story && Story->IsBeatClockRunning())
	{
		// Wait so that the strike (PlayerAnimHitTime) comes exactly on a beat.
		const float Rate = PlayerAnimBeats > 0.f ? PlayerAnim->GetPlayLength() / (PlayerAnimBeats * Story->GetBeatLength()) : 1.f;
		const float Windup = PlayerAnimHitTime / Rate;
		const float Wait = static_cast<float>(Story->GetTimeToBeat(1, Windup)) - Windup;
		if (Wait > 0.01f)
		{
			GetWorldTimerManager().SetTimer(PlayerAnimTimer, this, &ABBFlagAction::DoPlayerAnim, Wait, false);
			UE_LOG(LogBBFlagAction, Display, TEXT("BEAT player anim waits %.3f s for the beat"), Wait);
			return;
		}
	}
	DoPlayerAnim();
}

void ABBFlagAction::DoPlayerAnim()
{
	ACharacter* Character = UGameplayStatics::GetPlayerCharacter(this, 0);
	if (!bPlayerAnimPlaying || !Character || !Character->GetMesh())
	{
		return;
	}
	UBBStorySubsystem* Story = GetStory();
	USkeletalMeshComponent* Mesh = Character->GetMesh();
	if (bPlayerAnimLoop)
	{
		PlayOnBeat(Story, Mesh, PlayerAnim, true, PlayerAnimBeats, PlayerAnimHitTime);
		return;
	}
	Mesh->PlayAnimation(PlayerAnim, false);
	float Rate = 1.f;
	if (PlayerAnimBeats > 0.f && Story && Story->IsBeatClockRunning())
	{
		Rate = PlayerAnim->GetPlayLength() / (PlayerAnimBeats * Story->GetBeatLength());
		Mesh->SetPlayRate(Rate);
	}
	GetWorldTimerManager().SetTimer(PlayerAnimTimer, this, &ABBFlagAction::StopPlayerAnim, FMath::Max(PlayerAnim->GetPlayLength() / Rate, 0.05f), false);
}

void ABBFlagAction::StopPlayerAnim()
{
	if (!bPlayerAnimPlaying)
	{
		return;
	}
	bPlayerAnimPlaying = false;
	GetWorldTimerManager().ClearTimer(PlayerAnimTimer);
	ACharacter* Character = UGameplayStatics::GetPlayerCharacter(this, 0);
	if (!Character)
	{
		return;
	}
	if (USkeletalMeshComponent* Mesh = Character->GetMesh())
	{
		Mesh->SetAnimationMode(EAnimationMode::AnimationBlueprint);  // back to the walk/run anim blueprint
	}
	if (UCharacterMovementComponent* Move = Character->GetCharacterMovement())
	{
		Move->SetMovementMode(MOVE_Walking);
	}
}

bool ABBFlagAction::IsMusicPlaying() const
{
	return MusicComponent && MusicComponent->IsPlaying();
}

void ABBFlagAction::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	FadeClock += DeltaSeconds;
	bool bAllDone = true;
	for (const FLightFade& Fade : Fades)
	{
		ULightComponent* Light = Fade.Light.Get();
		if (!Light)
		{
			continue;
		}
		const float T = FMath::Clamp((FadeClock - Fade.StartTime) / FMath::Max(LightFadeTime, 0.01f), 0.f, 1.f);
		if (T < 1.f)
		{
			bAllDone = false;
		}
		if (FadeClock >= Fade.StartTime)
		{
			Light->SetIntensity(FMath::Lerp(Fade.From, Fade.To, T));
		}
	}
	if (LookClock >= 0.f && LookTarget)
	{
		// Smoothly turn the view to the target (ease in-out), then let go.
		LookClock += DeltaSeconds;
		const float T = FMath::Clamp(LookClock / FMath::Max(LookTime, 0.05f), 0.f, 1.f);
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		{
			const FVector From = PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : (PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : FVector::ZeroVector);
			const FRotator Want = (LookTarget->GetActorLocation() - From).Rotation();
			const float E = FMath::InterpEaseInOut(0.f, 1.f, T, 2.f);
			FRotator R = LookFrom;
			R.Yaw = LookFrom.Yaw + FMath::FindDeltaAngleDegrees(LookFrom.Yaw, Want.Yaw) * E;
			R.Pitch = FMath::Lerp(FRotator::NormalizeAxis(LookFrom.Pitch), Want.Pitch, E);
			R.Roll = 0.f;
			PC->SetControlRotation(R);
		}
		if (T < 1.f)
		{
			bAllDone = false;
		}
		else
		{
			LookClock = -1.f;
		}
	}
	if (bAllDone)
	{
		SetActorTickEnabled(false);
	}
}
// [AI] 끝
