// [AI: Claude, ChatGPT] 시작 - 박자 판정·콤보·회피·BREAK 게이지·상대 패턴 등 박자 전투 코드 초안 생성 후 팀원이 수치·동작 수정
#include "Fight/BBBeatFight.h"

#include "Fight/BBFightHUD.h"
#include "Story/BBStorySubsystem.h"
#include "Story/BBSyncScreen.h"
#include "Story/BBCueAnimInstance.h"
#include "Animation/AnimationAsset.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Camera/CameraShakeBase.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/LightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogBBFight, Log, All);

namespace
{
	const FLinearColor Blue(0.15f, 0.55f, 1.f, 1.f);
	const FLinearColor Cyan(0.3f, 0.85f, 1.f, 1.f);
	const FLinearColor Hurt(1.f, 0.08f, 0.05f, 1.f);
	const TCHAR* Sfx = TEXT("/Game/BeatBreaker/Audio/Sfx/");

	template <typename T>
	T* LoadAt(const FString& Path)
	{
		return LoadObject<T>(nullptr, *Path);
	}

	USoundBase* LoadSfx(const TCHAR* Name)
	{
		return LoadAt<USoundBase>(FString(Sfx) + Name + TEXT(".") + Name);
	}

	float Len(const UAnimationAsset* A)
	{
		return A ? A->GetPlayLength() : 0.f;
	}

	FVector Flat(const FVector& V)
	{
		return FVector(V.X, V.Y, 0.f);
	}
}

ABBBeatFight::ABBBeatFight()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = true;

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	auto MakeRing = [this](const TCHAR* Name)
	{
		UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		C->SetupAttachment(Root);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetUsingAbsoluteLocation(true);
		C->SetUsingAbsoluteRotation(true);
		C->SetUsingAbsoluteScale(true);
		C->SetHiddenInGame(true);
		C->SetMobility(EComponentMobility::Movable);
		return C;
	};
	TelegraphRing = MakeRing(TEXT("TelegraphRing"));
	WaveRing = MakeRing(TEXT("WaveRing"));
	ZoneDisc = MakeRing(TEXT("ZoneDisc"));
	PlayerWave = MakeRing(TEXT("PlayerWave"));
	BlastRing = MakeRing(TEXT("BlastRing"));

	HitLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("HitLight"));
	HitLight->SetupAttachment(Root);
	HitLight->SetRelativeLocation(FVector(0.f, 0.f, 420.f));
	HitLight->SetMobility(EComponentMobility::Movable);
	HitLight->SetIntensity(0.f);
	HitLight->SetAttenuationRadius(2400.f);
	HitLight->SetCastShadows(false);
	HitLight->SetIntensityUnits(ELightUnits::Candelas);

	OpponentBlocker = CreateDefaultSubobject<UCapsuleComponent>(TEXT("OpponentBlocker"));
	OpponentBlocker->SetupAttachment(Root);
	OpponentBlocker->SetUsingAbsoluteLocation(true);
	OpponentBlocker->InitCapsuleSize(38.f, 90.f);
	OpponentBlocker->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	OpponentBlocker->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	OpponentBlocker->SetCanEverAffectNavigation(false);
}

UBBStorySubsystem* ABBBeatFight::GetStory() const
{
	const UGameInstance* GI = GetGameInstance();
	return GI ? GI->GetSubsystem<UBBStorySubsystem>() : nullptr;
}

APlayerController* ABBBeatFight::GetPC() const
{
	return UGameplayStatics::GetPlayerController(this, 0);
}

ACharacter* ABBBeatFight::GetPlayer() const
{
	return Cast<ACharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
}

// APlayerController::SetIgnoreMoveInput counts calls (true +1 / false -1). Attacks and dodges used to add a lock each
// while the busy timer removed one, so after the fight Leon stayed frozen. The fight now holds at most one lock.
void ABBBeatFight::LockMove(bool bLock)
{
	APlayerController* PC = GetPC();
	if (!PC || bLock == bMoveLocked)
	{
		return;
	}
	bMoveLocked = bLock;
	PC->SetIgnoreMoveInput(bLock);
}

void ABBBeatFight::LockLook(bool bLock)
{
	APlayerController* PC = GetPC();
	if (!PC || bLock == bLookLocked)
	{
		return;
	}
	bLookLocked = bLock;
	PC->SetIgnoreLookInput(bLock);
}

void ABBBeatFight::BeginPlay()
{
	Super::BeginPlay();
	LoadDefaults();
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->OnFlagChanged.AddUObject(this, &ABBBeatFight::OnStoryFlagChanged);
	}
	OppHome = Opponent ? Opponent->GetActorLocation() : GetActorLocation();
	OppHomeRot = Opponent ? Opponent->GetActorRotation() : FRotator::ZeroRotator;
}

void ABBBeatFight::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->OnFlagChanged.RemoveAll(this);
		if (State != EState::Idle && State != EState::Done)
		{
			Story->SetFightActive(false);
			Story->SetDangerBeats(TArray<int32>());
		}
	}
	if (HUD)
	{
		HUD->RemoveFromParent();
		HUD = nullptr;
	}
	Super::EndPlay(EndPlayReason);
}

void ABBBeatFight::LoadDefaults()
{
	RingMaterial = LoadAt<UMaterialInterface>(TEXT("/Game/BeatBreaker/Materials/M_BB_Ring.M_BB_Ring"));
	FlashMaterial = LoadAt<UMaterialInterface>(TEXT("/Game/BeatBreaker/Materials/M_BB_HitFlash.M_BB_HitFlash"));
	SparkSystem = LoadAt<UNiagaraSystem>(TEXT("/Game/Variant_Combat/VFX/NS_Damage.NS_Damage"));
	UStaticMesh* Plane = LoadAt<UStaticMesh>(TEXT("/Engine/BasicShapes/Plane.Plane"));
	auto Setup = [this, Plane](UStaticMeshComponent* C, TObjectPtr<UMaterialInstanceDynamic>& Mid)
	{
		C->SetStaticMesh(Plane);
		if (RingMaterial)
		{
			Mid = UMaterialInstanceDynamic::Create(RingMaterial, this);
			C->SetMaterial(0, Mid);
		}
	};
	Setup(TelegraphRing, TelegraphMID);
	Setup(WaveRing, WaveMID);
	Setup(ZoneDisc, ZoneMID);
	Setup(PlayerWave, PlayerWaveMID);
	Setup(BlastRing, BlastMID);
	if (FlashMaterial)
	{
		OppFlashMID = UMaterialInstanceDynamic::Create(FlashMaterial, this);
	}
	SndHit = LoadSfx(TEXT("SW_BB_Hit"));
	SndHitSoft = LoadSfx(TEXT("SW_BB_HitSoft"));
	SndPerfect = LoadSfx(TEXT("SW_BB_Perfect"));
	SndHurt = LoadSfx(TEXT("SW_BB_PlayerHurt"));
	SndTelegraph = LoadSfx(TEXT("SW_BB_Telegraph"));
	SndShock = LoadSfx(TEXT("SW_BB_Shockwave"));
	SndDodge = LoadSfx(TEXT("SW_BB_Dodge"));
	SndClick = LoadSfx(TEXT("SW_BB_StickClick"));
	SndBreak = LoadSfx(TEXT("SW_BB_Break"));
	SndTeleport = LoadSfx(TEXT("SW_BB_Teleport"));
	SndEncore = LoadSfx(TEXT("SW_BB_Encore"));
	SndPunchHeavy.Reset();
	SndPunchLight.Reset();
	for (int32 i = 0; i < 5; ++i)
	{
		if (USoundBase* H = LoadSfx(*FString::Printf(TEXT("SW_BB_PunchH_%d"), i)))
		{
			SndPunchHeavy.Add(H);
		}
		if (USoundBase* L = LoadSfx(*FString::Printf(TEXT("SW_BB_PunchL_%d"), i)))
		{
			SndPunchLight.Add(L);
		}
	}
	ShakeHit = LoadClass<UCameraShakeBase>(nullptr, TEXT("/Game/Variant_Combat/Blueprints/BP_CameraShake_Hit_Enemy.BP_CameraShake_Hit_Enemy_C"));
	ShakeHurt = LoadClass<UCameraShakeBase>(nullptr, TEXT("/Game/Variant_Combat/Blueprints/BP_CameraShake_Hit_Player.BP_CameraShake_Hit_Player_C"));
	PlayerIdleFallback = LoadAt<UAnimationAsset>(TEXT("/Game/BeatBreaker/Characters/Anims/Retargeted/MM_Idle_Mixamo.MM_Idle_Mixamo"));
	// (2026-12-07 home) Opponent steps: forward / back / left / right, per skeleton.
	static const TCHAR* StepDirs[4] = { TEXT("Fwd"), TEXT("Bwd"), TEXT("Left"), TEXT("Right") };
	StepsLeonSkel.Reset();
	StepsMannequin.Reset();
	JogsLeonSkel.Reset();
	JogsMannequin.Reset();
	for (int32 i = 0; i < 4; ++i)
	{
		StepsLeonSkel.Add(LoadAt<UAnimationAsset>(*FString::Printf(TEXT("/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Walk_%s_Mixamo.MF_Unarmed_Walk_%s_Mixamo"), StepDirs[i], StepDirs[i])));
		StepsMannequin.Add(LoadAt<UAnimationAsset>(*FString::Printf(TEXT("/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_%s.MF_Unarmed_Walk_%s"), StepDirs[i], StepDirs[i])));
		// (2026-12-08) Jogs for the fast approach (420 cm/s): the walk could only cover ~270 and the feet slid.
		JogsLeonSkel.Add(LoadAt<UAnimationAsset>(*FString::Printf(TEXT("/Game/BeatBreaker/Characters/Anims/Retargeted/MF_Unarmed_Jog_%s_Mixamo.MF_Unarmed_Jog_%s_Mixamo"), StepDirs[i], StepDirs[i])));
		JogsMannequin.Add(LoadAt<UAnimationAsset>(*FString::Printf(TEXT("/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_%s.MF_Unarmed_Jog_%s"), StepDirs[i], StepDirs[i])));
	}
}

void ABBBeatFight::OnStoryFlagChanged(FName Flag)
{
	if (State != EState::Idle || StartFlag.IsNone() || Flag != StartFlag)
	{
		return;
	}
	if (UBBStorySubsystem* Story = GetStory())
	{
		if (Story->HasFlag(StartFlag))
		{
			StartFight();
		}
	}
}

// ---------------- clock / music ----------------

double ABBBeatFight::Clock() const
{
	const UBBStorySubsystem* Story = GetStory();
	return Story ? Story->GetClockNow() : 0.0;
}

double ABBBeatFight::BeatNow() const
{
	const UBBStorySubsystem* Story = GetStory();
	return Story ? Story->GetBeatPosition() : 0.0;
}

float ABBBeatFight::BeatSeconds() const
{
	const FBBFightSection* S = GetSection();
	return S ? 60.f / FMath::Max(S->Bpm, 1.f) : 0.5f;
}

double ABBBeatFight::BeatToClock(double Beat) const
{
	return Clock() + (Beat - BeatNow()) * BeatSeconds();
}

void ABBBeatFight::StartMusicAt(float TrackTime)
{
	const FBBFightSection* S = GetSection();
	UBBStorySubsystem* Story = GetStory();
	if (!S || !Story)
	{
		return;
	}
	if (MusicComp && MusicComp->Sound != S->Music)
	{
		if (OldMusicComp)
		{
			OldMusicComp->Stop();
		}
		OldMusicComp = MusicComp;
		OldMusicComp->FadeOut(0.35f, 0.f);
		MusicComp = nullptr;
	}
	if (S->Music)
	{
		if (!MusicComp)
		{
			MusicComp = UGameplayStatics::CreateSound2D(this, S->Music, S->MusicVolume, 1.f, 0.f, nullptr, false, false);
			if (MusicComp)
			{
				// The R encore fires a burst of one-shots (two punches + break per blow); with the default
				// priority the track could lose its voice for a moment. Keep the music above every effect.
				MusicComp->bOverridePriority = true;
				MusicComp->Priority = 100.f;
			}
		}
		if (MusicComp)
		{
			MusicComp->SetPitchMultiplier(1.f);
			MusicComp->SetVolumeMultiplier(S->MusicVolume);
			MusicComp->Play(TrackTime);
		}
	}
	MusicTrackAtClock = TrackTime;
	MusicClockAt = Clock();
	BeatClockId = Story->StartBeatClock(S->Bpm, S->FirstBeat, TrackTime, BeatLabel, true);
	LastBeatSeen = FMath::FloorToInt(BeatNow());
}

void ABBBeatFight::TickMusic()
{
	const FBBFightSection* S = GetSection();
	if (!S || State == EState::Won || State == EState::Down || State == EState::Retry || State == EState::Done)
	{
		return;
	}
	const double Track = MusicTrackAtClock + (Clock() - MusicClockAt);
	// (2026-12-07 home) Eve: a complete record (100 %) moves on at the next bar - before, it waited for the end of the
	// music loop (up to ~40 s at 100 %) and then the new section showed "복원 0 %", which read like a reset.
	if (Mode == EBBFightMode::Restore && State == EState::Fight && S->Goal > 0.f && SectionPoints >= S->Goal)
	{
		const double B = BeatNow();
		if (RestoreAdvanceBeat < 0.0)
		{
			RestoreAdvanceBeat = FMath::CeilToDouble((B + 1.0) / 4.0) * 4.0;
			RestorePostpones = 0;
			Center(FString::Printf(TEXT("기록 복원  %d / %d  완료"), SectionIndex + 1, Sections.Num()),
				SectionIndex + 1 < Sections.Num() ? TEXT("다음 마디에 다음 기록으로") : TEXT("모든 기록 복원"), S->Color, true);
			Flash(Cyan, 0.3f);
			PlaySfx(SndPerfect, 0.6f, 1.2f);
		}
		else if (B >= RestoreAdvanceBeat)
		{
			// (2026-12-13 fix) In the red section Eve strikes on every bar, so "wait until she is not striking" put the advance
			// off for ever (the record stayed at 100 % and the loop end said "한 번 더"). A strike now delays it at most 2 bars,
			// a break / counter / R at most 6; then the record moves on anyway (BeginSection clears the planned moves).
			const bool bBusy = bBreakActive || bEncoreActive || bCounterQueued;
			const bool bStriking = Moves.ContainsByPredicate([B](const FPlannedMove& M) { return B >= M.StartBeat && B < M.StrikeBeats.Last() + 0.2; });
			if ((bBusy && RestorePostpones < 6) || (bStriking && RestorePostpones < 2))
			{
				// Not in the middle of a break, a counter or a strike: one more bar.
				RestoreAdvanceBeat += 4.0;
				++RestorePostpones;
			}
			else
			{
				RestoreAdvanceBeat = -1.0;
				if (!S->FlagOnDone.IsNone())
				{
					if (UBBStorySubsystem* Story = GetStory())
					{
						Story->SetFlag(S->FlagOnDone);
					}
				}
				TotalPointsDone += S->Goal;
				if (SectionIndex + 1 < Sections.Num())
				{
					BeginSection(SectionIndex + 1, false);
				}
				else
				{
					Win();
				}
				return;
			}
		}
	}
	if (S->LoopEnd > S->LoopStart && Track >= S->LoopEnd)
	{
		// End of a loop: Eve's sections move on only here (the music never jumps in the middle of a phrase).
		// (2026-12-13 fix) A complete record moves on here even if the bar advance above is still waiting (it used to loop).
		if (Mode == EBBFightMode::Restore && State == EState::Fight && SectionPoints >= S->Goal && !bBreakActive && !bEncoreActive)
		{
			RestoreAdvanceBeat = -1.0;
			if (!S->FlagOnDone.IsNone())
			{
				if (UBBStorySubsystem* Story = GetStory())
				{
					Story->SetFlag(S->FlagOnDone);
				}
			}
			TotalPointsDone += S->Goal;
			if (SectionIndex + 1 < Sections.Num())
			{
				BeginSection(SectionIndex + 1, false);
			}
			else
			{
				Win();
			}
			return;
		}
		const double Over = Track - S->LoopEnd;
		const double BeatShift = BeatNow();
		StartMusicAt(S->LoopStart + Over);
		// Planned moves are kept on the beat grid: shift them by the jump in beat numbers.
		const double Shift = BeatNow() - BeatShift;
		for (FPlannedMove& M : Moves)
		{
			M.StartBeat += Shift;
			M.EndBeat += Shift;
			for (double& B : M.StrikeBeats)
			{
				B += Shift;
			}
		}
		OppStanceUntilBeat += Shift;
		EncoreNextBeat += Shift;
		if (RestoreAdvanceBeat >= 0.0)
		{
			RestoreAdvanceBeat += Shift;
		}
		CountStartBeat += Shift;
		// (2026-12-13 fix) A beat break (Q) running over the loop end: its notes stayed on the old beat numbers, which never
		// came again after the jump back, so the break never ended and every input stayed locked (Eve "한 번 더", 2v1 never won).
		BreakStartBeat += Shift;
		for (FBreakNote& N : BreakNotes)
		{
			N.Beat += Shift;
		}
		LastAttackBeat += Shift;
		SetDangerBeats();
		if (Mode == EBBFightMode::Restore && State == EState::Fight && SectionPoints < S->Goal)
		{
			Center(TEXT("한 번 더"), FString::Printf(TEXT("기록 %d / %d   ·   구간 반복"), FMath::RoundToInt(SectionPoints), FMath::RoundToInt(S->Goal)), S->Color, false);
		}
	}
}

// ---------------- flow ----------------

void ABBBeatFight::ResetFightState()
{
	PlayerHP = PlayerMaxHP;
	OppReceiveUntil = -1.0;
	LastDrumHalfBeat = -1000;
	RestoreAdvanceBeat = -1.0;
	PlayerRateSwitchClock = -1.0;
	OppStepAnim = -1;
	PartnerStepAnim = -1;
	OppStepVel = PartnerStepVel = FVector::ZeroVector;
	for (int32 i = 0; i < 3; ++i)
	{
		Cooldown[i] = 0.f;
		SkillFlash[i] = 0.f;
	}
	CooldownMax[1] = FMath::Max(SkillECooldown, 0.5f);
	bEncoreActive = false;
	UltRevealAt = -1.0;
	UltPokeAt = -1.0;
	EncoreClocks.Reset();
	EncoreSeg = 0;
	EncoreEndClock = -1.0;
	EndEncoreCamera(true);
	KnockStart = -1.0;
	bTakedown = false;
	if (TakedownCam)
	{
		APlayerController* PC = GetPC();
		ACharacter* P = GetPlayer();
		if (PC && P && PC->GetViewTarget() == TakedownCam)
		{
			PC->SetViewTargetWithBlend(P, 0.f);
		}
		TakedownCam->Destroy();
		TakedownCam = nullptr;
	}
	if (bBreakActive)
	{
		EndBreak();
	}
	BreakEndClock = -1.0;
	BreakNotes.Reset();
	LastAttackBeat = -100.0;
	Combo = 0;
	ChainStep = 0;
	Moves.Reset();
	PendingHits.Reset();
	PatternIndex = 0;
	EncoreLeft = 0;
	PlayerBusyUntil = -1.0;
	InvulnUntil = -1.0;
	DodgeUntil = -1.0;
	LungeUntil = -1.0;
	DodgePressClock = -10.0;
	EchoStack = 0;
	bCounterQueued = false;
	bCounterStarted = false;
	PendingHurtClock = -1.0;
	GhostUntil = -1.0;
	if (EchoGhost)
	{
		EchoGhost->SetVisibility(false);
		EchoGhost->SetHiddenInGame(true);
	}
	WaveStartClock = -1.0;
	ZoneBlastClock = -1.0;
	PlayerWaveStart = -1.0;
	BlastStart = -1.0;
	HideRing(TelegraphRing);
	HideRing(WaveRing);
	HideRing(ZoneDisc);
	HideRing(PlayerWave);
	HideRing(BlastRing);
	if (bAttackersSwapped)
	{
		SwapAttackers();   // (re)start with the first performer
	}
	PartnerSide = 1.f;
	if (Partner)
	{
		PartnerHipsOffset = FVector::ZeroVector;
		const FVector PS = PartnerStart ? PartnerStart->GetActorLocation() : Partner->GetActorLocation();
		Partner->SetActorLocation(FVector(PS.X, PS.Y, OppHome.Z));
		if (PartnerStart)
		{
			Partner->SetActorRotation(PartnerStart->GetActorRotation());
		}
		Partner->SetActorHiddenInGame(false);
		Partner->CustomTimeDilation = 1.f;
		PlayOnActor(Partner, OpponentIdle, 1.f, true);
	}
	if (ACharacter* P = GetPlayer())
	{
		if (PlayerStart)
		{
			P->SetActorLocationAndRotation(PlayerStart->GetActorLocation() + FVector(0.f, 0.f, 5.f), FRotator(0.f, PlayerStart->GetActorRotation().Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
			if (APlayerController* PC = GetPC())
			{
				PC->SetControlRotation(FRotator(-12.f, PlayerStart->GetActorRotation().Yaw, 0.f));
			}
		}
		if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
		{
			Move->StopMovementImmediately();
			Move->SetMovementMode(MOVE_Walking);
			// Walking stops at ledges during a fight (restored in EndFight); dashes / knockback: HasStageFloor.
			if (State == EState::Idle || State == EState::Done)
			{
				bPlayerLedgeWasAllowed = Move->bCanWalkOffLedges;
			}
			Move->bCanWalkOffLedges = false;
		}
	}
	FindArenaFloor();
	if (Opponent)
	{
		const FVector Start = OpponentStart ? OpponentStart->GetActorLocation() : OppHome;
		OppFloorZ = OppHome.Z;
		OppHipsOffset = FVector::ZeroVector;
		Opponent->SetActorLocation(FVector(Start.X, Start.Y, OppFloorZ));
		if (OpponentStart)
		{
			Opponent->SetActorRotation(OpponentStart->GetActorRotation());
		}
		Opponent->SetActorHiddenInGame(false);
		Opponent->CustomTimeDilation = 1.f;
		OppLastPos = Flat(Opponent->GetActorLocation() - OppHipsOffset);
	}
	if (Partner)
	{
		PartnerLastPos = Flat(Partner->GetActorLocation() - PartnerHipsOffset);
	}
}

void ABBBeatFight::StartFight()
{
	if (State != EState::Idle && State != EState::Done)
	{
		return;
	}
	UBBStorySubsystem* Story = GetStory();
	if (!Story || Sections.Num() == 0)
	{
		return;
	}
	LoadDefaults();
	UE_LOG(LogBBFight, Display, TEXT("FIGHT start: %s (%d sections)"), *GetActorNameOrLabel(), Sections.Num());
	OppHP = OpponentHealth;
	TotalPointsDone = 0.f;
	SectionIndex = 0;
	bWinFlagsSet = false;
	TutStage = -1;
	TutPhase = 1;
	bTutEchoLinesPlayed = false;
	Score = 0;
	for (int32& C : JudgeCounts)
	{
		C = 0;
	}
	MaxCombo = 0;
	JustCount = 0;
	HurtCount = 0;
	Rank.Reset();
	Accuracy = 0.f;
	BreakGauge = 0.f;
	BreakCharges = 0;
	RestoreAdvanceBeat = -1.0;
	ScorePop = 0.f;
	ResetFightState();
	Story->SetFightActive(true);
	if (!Objective.IsEmpty())
	{
		Story->SetObjective(Objective);
	}
	if (APlayerController* PC = GetPC())
	{
		LockMove(true);
		LockLook(true);
		if (!HUD)
		{
			HUD = CreateWidget<UBBFightHUD>(PC, UBBFightHUD::StaticClass());
			if (HUD)
			{
				HUD->Fight = this;
				HUD->AddToViewport(6);
			}
		}
	}
	if (ACharacter* P = GetPlayer())
	{
		PlayOnPlayer(PlayerStance ? PlayerStance.Get() : PlayerIdleFallback.Get(), 1.f, 0.f, -1.0, true);
		PlayerHipsOffset = FVector::ZeroVector;
	}
	PlayOnOpponent(OpponentIdle, 1.f, 0.f, true);
	BeginSection(0, false);
	State = EState::Intro;
	IntroStartBeat = FMath::CeilToDouble(BeatNow() + 0.05);
	LastIntroShot = -1;
	NameCardAge = -1.f;
	if (IntroShots.Num() == 0 || bSkipIntro)
	{
		NameCardAge = 0.f;
		BeginCount(false);
	}
}

void ABBBeatFight::SkipIntro()
{
	bSkipIntro = true;
	if (State == EState::Intro)
	{
		BeginCount(true);
	}
	else if (State == EState::Count)
	{
		CountStartBeat = FMath::CeilToDouble(BeatNow()) - 4.0;
	}
}

void ABBBeatFight::BeginSection(int32 Index, bool bFromRetry)
{
	SectionIndex = FMath::Clamp(Index, 0, Sections.Num() - 1);
	FBBFightSection& S = Sections[SectionIndex];
	SectionPoints = 0.f;
	bSectionGoalToastShown = false;
	bFirstProgressFlagged = false;
	RestoreAdvanceBeat = -1.0;
	PatternIndex = 0;
	Moves.Reset();
	HideRing(TelegraphRing);
	HideRing(ZoneDisc);
	if (State == EState::Fight && !bFromRetry && MusicComp)
	{
		// A section change in the fight jumps in the track (or to another one): cross-fade instead of a hard cut.
		if (OldMusicComp)
		{
			OldMusicComp->Stop();
		}
		OldMusicComp = MusicComp;
		OldMusicComp->FadeOut(0.6f, 0.f);
		MusicComp = nullptr;
	}
	StartMusicAt(S.MusicStart);
	UBBStorySubsystem* Story = GetStory();
	if (Story && !S.FlagOnStart.IsNone() && !bFromRetry)
	{
		Story->SetFlag(S.FlagOnStart);
	}

	// Lights that pulse with this section's beat.
	for (TPair<TWeakObjectPtr<ULightComponent>, float>& L : PulseLights)
	{
		if (L.Key.IsValid())
		{
			L.Key->SetIntensity(L.Value);
		}
	}
	PulseLights.Reset();
	const TArray<TObjectPtr<AActor>>& Src = S.Lights.Num() > 0 ? S.Lights : ArenaLights;
	for (AActor* A : Src)
	{
		if (!A)
		{
			continue;
		}
		TArray<ULightComponent*> Comps;
		A->GetComponents<ULightComponent>(Comps);
		for (ULightComponent* L : Comps)
		{
			PulseLights.Add(TPair<TWeakObjectPtr<ULightComponent>, float>(L, L->Intensity));
		}
	}
	HitLight->SetLightColor(S.Color);

	if (State == EState::Fight && !bFromRetry)
	{
		// Phase change in the middle of the fight: banner, flash, a short breath before the next pattern.
		Center(S.Banner.IsEmpty() ? S.Label : S.Banner, S.Label, S.Color, true);
		Flash(S.Color, 0.6f);
		PlaySfx(SndBreak, 0.8f);
		OppStanceUntilBeat = FMath::CeilToDouble(BeatNow()) + 4.0;
		PlanNextMove(OppStanceUntilBeat);
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT section %d: %s  %.1f BPM from %.2f s"), SectionIndex, *S.Label, S.Bpm, S.MusicStart);
}

void ABBBeatFight::BeginCount(bool bShort)
{
	State = EState::Count;
	LastCountShown = -1;
	// Count 1-2-3-4 on the four beats before a downbeat, control back on the downbeat.
	const double Now = BeatNow();
	double Down = FMath::CeilToDouble((Now + (bShort ? 1.0 : 2.0)) / 4.0) * 4.0;
	if (Down - Now < 4.5)
	{
		Down += 4.0;
	}
	CountStartBeat = Down - 4.0;
	bCountAnimStarted = false;
	bCountWithShot = CountShot != nullptr && !bShort;
	if (APlayerController* PC = GetPC())
	{
		if (bCountWithShot)
		{
			// (2026-12-13) The count is shown: Kane clicks his sticks four times, then the view goes back to Leon on "START".
			PC->SetViewTargetWithBlend(CountShot, 0.f);
		}
		else if (ACharacter* P = GetPlayer())
		{
			PC->SetViewTargetWithBlend(P, 0.45f, VTBlend_EaseInOut, 2.f);
		}
	}
	if (NameCardAge < 0.f)
	{
		NameCardAge = 0.f;
	}
	Center(TEXT("READY"), CountLabel, FLinearColor(0.85f, 0.9f, 1.f, 1.f), false);
}

void ABBBeatFight::TickDrums(double Beat, float Dt)
{
	const FBBFightSection* S = GetSection();
	if (!S || S->DrumLayer <= 0 || !DrumKick)
	{
		return;
	}
	// Half a frame of look-ahead so a hit is never a whole frame late.
	const double Ahead = Beat + 0.5 * Dt / FMath::Max(BeatSeconds(), 0.05f);
	const int32 Half = FMath::FloorToInt(Ahead * 2.0);
	if (Half == LastDrumHalfBeat)
	{
		return;
	}
	LastDrumHalfBeat = Half;
	const float V = S->DrumVolume * (bBreakActive ? 0.6f : 1.f);
	if ((Half & 1) == 0)
	{
		const int32 InBar = ((Half / 2) % 4 + 4) % 4;
		PlaySfx(DrumKick, V);
		if (S->DrumLayer >= 2 && DrumSnare && (InBar == 1 || InBar == 3))
		{
			PlaySfx(DrumSnare, V * 0.8f);
		}
	}
	else if (S->DrumLayer >= 3 && DrumHat)
	{
		PlaySfx(DrumHat, V * 0.45f);
	}
}

void ABBBeatFight::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (State == EState::Idle || State == EState::Done)
	{
		// The practice robot stands in the room before its rehearsal: it must not be walked through (2026-12-11).
		if (State == EState::Idle && bTutorial && Opponent)
		{
			OpponentBlocker->SetWorldLocation(Opponent->GetActorLocation() + FVector(0.f, 0.f, 92.f));
			OpponentBlocker->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		}
		return;
	}
	// Beat pulse for HUD and lights.
	const double Beat = BeatNow();
	const int32 BeatIndex = FMath::FloorToInt(Beat);
	if (BeatIndex != LastBeatSeen)
	{
		LastBeatSeen = BeatIndex;
		BeatPulse = 1.f;
		bDownbeatPulse = (BeatIndex % 4 + 4) % 4 == 0;
	}
	BeatPulse = FMath::Max(0.f, BeatPulse - DeltaSeconds / FMath::Max(BeatSeconds() * 0.8f, 0.1f));
	if (State == EState::Fight)
	{
		TickDrums(Beat, DeltaSeconds);
	}
	CenterAge += DeltaSeconds;
	FlashAge += DeltaSeconds;
	HurtAge += DeltaSeconds;
	if (NameCardAge >= 0.f)
	{
		NameCardAge += DeltaSeconds;
	}
	for (float& F : SkillFlash)
	{
		F = FMath::Max(0.f, F - DeltaSeconds * 2.5f);
	}
	BreakFlash = FMath::Max(0.f, BreakFlash - DeltaSeconds * 1.5f);
	ScorePop = FMath::Max(0.f, ScorePop - DeltaSeconds * 3.f);
	if (bBreakActive || BreakEndClock > 0.0)
	{
		TickBreak(DeltaSeconds);
	}

	TickMusic();
	// (2026-12-13) First record progress of the section (any hit or dodge): story flag, e.g. Eve's first line of the rehearsal.
	if (State == EState::Fight && !bFirstProgressFlagged && SectionPoints > 0.f)
	{
		bFirstProgressFlagged = true;
		const FBBFightSection* FS = GetSection();
		UBBStorySubsystem* Story = GetStory();
		if (FS && Story && !FS->FlagOnFirstProgress.IsNone())
		{
			Story->SetFlag(FS->FlagOnFirstProgress);
		}
	}
	switch (State)
	{
	case EState::Intro: TickIntro(DeltaSeconds); break;
	case EState::Count: TickCount(DeltaSeconds); break;
	case EState::Fight: TickFight(DeltaSeconds); break;
	case EState::Down:
		if (Clock() - DownSince > 1.8)
		{
			State = EState::Retry;
			RetryHint = TEXT("F  다시 시도        Tab  타이틀로 돌아가기");
			bPrevRetry = true;
			bPrevSkip = true;
		}
		break;
	case EState::Retry:
	{
		APlayerController* PC = GetPC();
		const bool bRetry = PC && (PC->IsInputKeyDown(EKeys::F) || PC->IsInputKeyDown(EKeys::Enter));
		const bool bTitle = PC && PC->IsInputKeyDown(EKeys::Tab);
		if ((bRetry && !bPrevRetry) || bInjectAttack)
		{
			bInjectAttack = false;
			Retry();
		}
		else if (bTitle && !bPrevSkip)
		{
			EndFight();
			UGameplayStatics::OpenLevel(this, FName(TEXT("L_A_EntrancePlaza")));
			return;
		}
		bPrevRetry = bRetry;
		bPrevSkip = bTitle;
		break;
	}
	case EState::Won:
	{
		// "공연 평가" result after a second; skippable (Enter / click) after 2.5 s, closes by itself after 6.5 s.
		const double Age = Clock() - WonSince;
		APlayerController* PC = GetPC();
		const bool bSkip = PC && (PC->IsInputKeyDown(EKeys::Enter) || PC->IsInputKeyDown(EKeys::LeftMouseButton) || PC->IsInputKeyDown(EKeys::SpaceBar));
		const bool bSkipPressed = (bSkip && !bPrevConfirm) || bInjectConfirm;
		bPrevConfirm = bSkip;
		bInjectConfirm = false;
		if (Age > 6.5 || (Age > 2.5 && bSkipPressed))
		{
			FinishWin();
		}
		break;
	}
	default: break;
	}
	TickEffects(DeltaSeconds);
	TickLights(DeltaSeconds, Beat);
	TickEchoGhost(DeltaSeconds);
	TutorialTick(DeltaSeconds);

	// Keep hips over the logical positions while one-shot fight anims with travel play.
	if (ACharacter* P = GetPlayer())
	{
		// (Not during the paired takedown: the two bodies move together as authored.)
		if (!bTakedown && P->GetMesh() && P->GetMesh()->GetAnimationMode() == EAnimationMode::AnimationSingleNode)
		{
			LockHips(P->GetMesh(), P, PlayerHipsOffset);
		}
	}
	if (Opponent)
	{
		if (USkeletalMeshComponent* M = Opponent->FindComponentByClass<USkeletalMeshComponent>())
		{
			if (!bTakedown)
			{
				LockHips(M, Opponent, OppHipsOffset);
			}
		}
		OpponentBlocker->SetWorldLocation(OpponentLocation() + FVector(0.f, 0.f, 92.f));
	}
	const bool bStepsFree = !bTakedown && (State == EState::Intro || State == EState::Count || State == EState::Fight);
	if (Opponent)
	{
		TickOpponentSteps(Opponent, OppHipsOffset, OppLastPos, OppStepVel, OppStepAnim, DeltaSeconds, bStepsFree);
	}
	if (Partner)
	{
		if (USkeletalMeshComponent* M = Partner->FindComponentByClass<USkeletalMeshComponent>())
		{
			LockHips(M, Partner, PartnerHipsOffset);
		}
		if (State == EState::Intro || State == EState::Count || State == EState::Fight)
		{
			TickPartner(DeltaSeconds);
		}
		TickOpponentSteps(Partner, PartnerHipsOffset, PartnerLastPos, PartnerStepVel, PartnerStepAnim, DeltaSeconds, bStepsFree);
	}
}

void ABBBeatFight::TickIntro(float Dt)
{
	const double Rel = BeatNow() - IntroStartBeat;
	if (Rel < 0.0)
	{
		return;
	}
	const int32 Shot = FMath::FloorToInt(Rel / FMath::Max(IntroShotBeats, 1));
	if (Shot >= IntroShots.Num())
	{
		BeginCount(false);
		return;
	}
	if (Shot != LastIntroShot)
	{
		LastIntroShot = Shot;
		if (APlayerController* PC = GetPC())
		{
			if (AActor* Cam = IntroShots[Shot])
			{
				PC->SetViewTargetWithBlend(Cam, 0.f);
			}
		}
		if (Shot == 0)
		{
			NameCardAge = 0.f;
			PlaySfx(SndBreak, 0.5f, 0.8f);
			PlayOnOpponent(OpponentTaunt ? OpponentTaunt.Get() : OpponentIdle.Get(), 1.f, 0.f, OpponentTaunt == nullptr);
			Flash(OpponentColor, 0.35f);
		}
		else
		{
			PlaySfx(SndClick, 0.6f, 0.7f);
		}
	}
}

void ABBBeatFight::TickCount(float Dt)
{
	const double Rel = BeatNow() - CountStartBeat;
	// (2026-12-13) The count-in anim starts early so that its hits land on beats 0..3 of the count.
	if (!bCountAnimStarted && CountActor && CountAnim && !bSkipIntro)
	{
		const float BeatSec = FMath::Max(BeatSeconds(), 0.1f);
		const float Rate = FMath::Clamp(CountAnimHitPeriod / BeatSec, 0.3f, 3.f);
		const double LeadBeats = (CountAnimFirstHit / Rate) / BeatSec;
		if (Rel >= -LeadBeats)
		{
			bCountAnimStarted = true;
			if (USkeletalMeshComponent* M = CountActor->FindComponentByClass<USkeletalMeshComponent>())
			{
				const float StartPos = static_cast<float>((Rel + LeadBeats) * BeatSec * Rate);
				UBBCueAnimInstance::Play(M, CountAnim, false, Rate, FMath::Max(StartPos, 0.f), 0.2f);
			}
		}
	}
	if (Rel < 0.0)
	{
		return;
	}
	const int32 N = FMath::FloorToInt(Rel);
	if (N < 4)
	{
		if (N != LastCountShown)
		{
			LastCountShown = N;
			Center(FString::FromInt(N + 1), CountLabel, N == 3 ? FLinearColor(1.f, 0.85f, 0.4f, 1.f) : FLinearColor(0.9f, 0.95f, 1.f, 1.f), true);
			if (CountClick)
			{
				PlaySfx(CountClick, CountClickVolume, 1.f);
			}
			else
			{
				PlaySfx(SndClick, 0.9f, N == 3 ? 1.25f : 1.f);
			}
			if (N == 0)
			{
				PlayOnOpponent(OpponentIdle, 1.f, 0.f, true);
			}
		}
		return;
	}
	// GO: control back on the downbeat.
	State = EState::Fight;
	const FBBFightSection* S = GetSection();
	Center(GoText, S ? S->Label : FString(), S ? S->Color : Cyan, true);
	Flash(S ? S->Color : Cyan, 0.7f);
	PlaySfx(SndBreak, 1.f);
	if (bCountWithShot)
	{
		bCountWithShot = false;
		if (APlayerController* PC = GetPC())
		{
			if (ACharacter* P = GetPlayer())
			{
				PC->SetViewTargetWithBlend(P, 0.35f, VTBlend_EaseInOut, 2.f);
			}
		}
	}
	if (CountActor && CountActorAfter)
	{
		if (USkeletalMeshComponent* M = CountActor->FindComponentByClass<USkeletalMeshComponent>())
		{
			UBBCueAnimInstance::Play(M, CountActorAfter, true, 1.f, 0.f, 0.35f);
		}
	}
	if (APlayerController* PC = GetPC())
	{
		LockMove(false);
		LockLook(false);
		if (ShakeHit)
		{
			PC->ClientStartCameraShake(ShakeHit, 0.6f);
		}
	}
	ReturnPlayerAnim();
	bPrevAttack = bPrevDodge = true;
	bPrevSkill[0] = bPrevSkill[1] = bPrevSkill[2] = true;
	// The opponent holds its stance 4 beats, then starts (흐름: 자세 잡기 4박 뒤 첫 공격).
	OppStanceUntilBeat = CountStartBeat + 8.0;
	if (bTutorial)
	{
		// Practice robot: a retry resumes the step where Leon went down, without its explanation.
		const bool bResume = TutStage >= 0;
		TutorialBegin(FMath::Max(TutStage, 0), !bResume);
	}
	else
	{
		PlanNextMove(OppStanceUntilBeat);
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT go at beat %.2f"), BeatNow());
}

// ---------------- opponent ----------------

FVector ABBBeatFight::OpponentLocation() const
{
	return Opponent ? Opponent->GetActorLocation() - OppHipsOffset : GetActorLocation();
}

FVector ABBBeatFight::OpponentChest() const
{
	return OpponentLocation() + FVector(0.f, 0.f, 125.f);
}

void ABBBeatFight::FindArenaFloor()
{
	// The floor the fight is on: straight down from Leon's start mark (or the arena centre).
	bArenaFloorValid = false;
	bLastSafeValid = false;
	const FVector From = PlayerStart ? PlayerStart->GetActorLocation() : GetActorLocation();
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BBArenaFloor), false, this);
	if (ACharacter* P = GetPlayer())
	{
		Q.AddIgnoredActor(P);
	}
	if (Opponent)
	{
		Q.AddIgnoredActor(Opponent);
	}
	if (Partner)
	{
		Q.AddIgnoredActor(Partner);
	}
	if (GetWorld() && GetWorld()->LineTraceSingleByChannel(Hit, From + FVector(0.f, 0.f, 50.f), From - FVector(0.f, 0.f, 400.f), ECC_Visibility, Q))
	{
		ArenaFloorZ = Hit.ImpactPoint.Z;
		bArenaFloorValid = true;
		// Sanity: the start mark itself must count as floor, otherwise the check is off for this fight.
		bArenaFloorValid = HasStageFloor(From);
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT %s: stage floor z %.1f (%s)"), *GetActorNameOrLabel(), ArenaFloorZ, bArenaFloorValid ? TEXT("edge guard on") : TEXT("edge guard off"));
}

bool ABBBeatFight::HasStageFloor(const FVector& At) const
{
	if (!bArenaFloorValid || !GetWorld())
	{
		return true;
	}
	// Probe a little further out than the point itself (towards the arena edge), so a body never hangs half over a lip.
	const FVector Out = Flat(At) - Flat(GetActorLocation());
	const FVector Probe = Flat(At) + (Out.IsNearlyZero() ? FVector::ZeroVector : Out.GetSafeNormal() * 30.f);
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BBStageFloor), false, this);
	if (ACharacter* P = GetPlayer())
	{
		Q.AddIgnoredActor(P);
	}
	if (Opponent)
	{
		Q.AddIgnoredActor(Opponent);
	}
	if (Partner)
	{
		Q.AddIgnoredActor(Partner);
	}
	if (!GetWorld()->LineTraceSingleByChannel(Hit, FVector(Probe.X, Probe.Y, ArenaFloorZ + 80.f), FVector(Probe.X, Probe.Y, ArenaFloorZ - 60.f), ECC_Visibility, Q))
	{
		return false;
	}
	return Hit.ImpactPoint.Z > ArenaFloorZ - 40.f;
}

FVector ABBBeatFight::PullOntoStage(const FVector& Where) const
{
	// Slide a spot toward the arena centre until it has stage floor under it.
	FVector P = Flat(Where);
	const FVector C = Flat(GetActorLocation());
	for (int32 i = 0; i < 16 && !HasStageFloor(P); ++i)
	{
		const FVector ToC = C - P;
		if (ToC.Size() < 10.f)
		{
			break;
		}
		P += ToC.GetSafeNormal() * FMath::Min(40.f, ToC.Size());
	}
	return P;
}

void ABBBeatFight::SetOpponentLocation(const FVector& Where, bool bSweep)
{
	if (!Opponent)
	{
		return;
	}
	FVector P = Flat(Where);
	const FVector C = Flat(GetActorLocation());
	FVector D = P - C;
	if (D.Size() > ArenaRadius)
	{
		P = C + D.GetSafeNormal() * ArenaRadius;
	}
	P = PullOntoStage(P);
	const FVector From = Flat(Opponent->GetActorLocation() - OppHipsOffset);
	P = bSweep ? SweepOppMove(From, P) : FindFreeOppSpot(P);
	Opponent->SetActorLocation(FVector(P.X, P.Y, OppFloorZ) + OppHipsOffset);
}

FCollisionQueryParams ABBBeatFight::OppMoveQuery() const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BBOppMove), false);
	Q.AddIgnoredActor(this);
	if (Opponent)
	{
		Q.AddIgnoredActor(Opponent);
	}
	if (Partner)
	{
		Q.AddIgnoredActor(Partner);
	}
	if (ACharacter* P = GetPlayer())
	{
		Q.AddIgnoredActor(P);
	}
	return Q;
}

FVector ABBBeatFight::SweepOppMove(const FVector& From, const FVector& To) const
{
	// (2026-12-07) Kane / Eve / the robot have no collision of their own (stand-ins). Their moves are swept with a
	// body-sized capsule on the Pawn channel - the same blockers that stop Leon (walls, the invisible boxes around
	// drums, speakers and other floor props) - lifted 30 cm so steps and cables on the floor do not count.
	// Blocked: slide along the obstacle; already inside something: only moves that lead out are allowed.
	UWorld* W = GetWorld();
	const FVector A(From.X, From.Y, OppFloorZ + 100.f);
	const FVector B(To.X, To.Y, OppFloorZ + 100.f);
	if (!W || FVector::DistSquared2D(A, B) < 0.01f)
	{
		return To;
	}
	const FCollisionShape Shape = FCollisionShape::MakeCapsule(32.f, 70.f);
	const FCollisionQueryParams Q = OppMoveQuery();
	FHitResult H;
	if (!W->SweepSingleByChannel(H, A, B, FQuat::Identity, ECC_Pawn, Shape, Q))
	{
		return To;
	}
	if (H.bStartPenetrating)
	{
		const FVector Out = Flat(H.Normal).GetSafeNormal();
		return FVector::DotProduct(Flat(B - A), Out) > 0.f || Out.IsNearlyZero() ? To : From;
	}
	const FVector N = Flat(H.ImpactNormal).GetSafeNormal();
	const FVector Rem = Flat(B - H.Location);
	const FVector Slide = Rem - N * FVector::DotProduct(Rem, N);
	FVector End = H.Location;
	if (Slide.SizeSquared() > 1.f)
	{
		FHitResult H2;
		const FVector S1 = H.Location + Slide;
		End = W->SweepSingleByChannel(H2, H.Location, S1, FQuat::Identity, ECC_Pawn, Shape, Q) && !H2.bStartPenetrating ? H2.Location : (H2.bStartPenetrating ? H.Location : S1);
	}
	return FVector(End.X, End.Y, To.Z);
}

FVector ABBBeatFight::FindFreeOppSpot(const FVector& Want) const
{
	// A spot for a blink: Want itself if a body fits there, else the nearest free one on rings around it.
	UWorld* W = GetWorld();
	if (!W)
	{
		return Want;
	}
	const FCollisionShape Shape = FCollisionShape::MakeCapsule(32.f, 70.f);
	const FCollisionQueryParams Q = OppMoveQuery();
	auto Free = [&](const FVector& P)
	{
		return !W->OverlapBlockingTestByChannel(FVector(P.X, P.Y, OppFloorZ + 100.f), FQuat::Identity, ECC_Pawn, Shape, Q) && HasStageFloor(P);
	};
	if (Free(Want))
	{
		return Want;
	}
	for (float R = 40.f; R <= 240.f; R += 40.f)
	{
		for (int32 i = 0; i < 12; ++i)
		{
			const FVector P = Want + FRotator(0.f, i * 30.f, 0.f).Vector() * R;
			if (Free(P))
			{
				return P;
			}
		}
	}
	return Want;
}

void ABBBeatFight::PlayOnActor(AActor* Actor, UAnimationAsset* Anim, float Rate, bool bLoop)
{
	if (!Actor || !Anim)
	{
		return;
	}
	if (USkeletalMeshComponent* M = Actor->FindComponentByClass<USkeletalMeshComponent>())
	{
		M->PlayAnimation(Anim, bLoop);
		M->SetPlayRate(Rate);
	}
}

USoundBase* ABBBeatFight::PickPunch(bool bHeavy) const
{
	const TArray<TObjectPtr<USoundBase>>& Set = bHeavy ? SndPunchHeavy : SndPunchLight;
	if (Set.Num() == 0)
	{
		return bHeavy ? SndHit.Get() : SndHitSoft.Get();
	}
	return Set[FMath::RandRange(0, Set.Num() - 1)];
}

void ABBBeatFight::SwapAttackers()
{
	if (!Partner || !Opponent)
	{
		return;
	}
	// The one that just attacked loses its flash overlay and waits; the partner steps in with its own moves.
	if (USkeletalMeshComponent* M = Opponent->FindComponentByClass<USkeletalMeshComponent>())
	{
		M->SetOverlayMaterial(nullptr);
	}
	Swap(Opponent, Partner);
	Swap(OpponentStart, PartnerStart);
	Swap(OppHipsOffset, PartnerHipsOffset);
	Swap(OpponentColor, PartnerColor);
	Swap(OpponentStrike, PartnerStrike);
	Swap(OpponentStrikeHit, PartnerStrikeHit);
	Swap(OpponentStrike2, PartnerStrike2);
	Swap(OpponentStrike2Hit, PartnerStrike2Hit);
	Swap(OpponentSlam, PartnerSlam);
	Swap(OpponentSlamHit, PartnerSlamHit);
	Swap(OpponentReceive, PartnerReceive);
	Swap(OppLastPos, PartnerLastPos);
	Swap(OppStepVel, PartnerStepVel);
	Swap(OppStepAnim, PartnerStepAnim);
	bAttackersSwapped = !bAttackersSwapped;
	OppReceiveUntil = -1.0;
	OppFlash = 0.f;
	if (ACharacter* P = GetPlayer())
	{
		// The one stepping out goes to the side it is already on.
		const FVector ToNew = Flat(OpponentLocation() - P->GetActorLocation());
		const FVector ToOld = Flat(Partner->GetActorLocation() - PartnerHipsOffset - P->GetActorLocation());
		PartnerSide = FVector::CrossProduct(ToNew, ToOld).Z >= 0.f ? 1.f : -1.f;
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT 2v1: %s attacks"), *Opponent->GetActorNameOrLabel());
}

void ABBBeatFight::TickPartner(float Dt)
{
	ACharacter* P = GetPlayer();
	if (!Partner || !P || !Opponent)
	{
		return;
	}
	// Waiting performer: idle stance, faces Leon and circles to his side (about 110 degrees from the attacker),
	// so the next blow comes from another direction and both stay readable on screen.
	const FVector PPos = Flat(P->GetActorLocation());
	const FVector Cur = Flat(Partner->GetActorLocation() - PartnerHipsOffset);
	FVector ToAtt = Flat(OpponentLocation()) - PPos;
	if (ToAtt.IsNearlyZero())
	{
		ToAtt = FVector::ForwardVector;
	}
	const FVector Want = PPos + ToAtt.GetSafeNormal().RotateAngleAxis(110.f * PartnerSide, FVector::UpVector) * PartnerFlankDistance;
	FVector Goal = Want;
	const FVector C = Flat(GetActorLocation());
	if ((Goal - C).Size() > ArenaRadius)
	{
		Goal = C + (Goal - C).GetSafeNormal() * ArenaRadius;
	}
	Goal = PullOntoStage(Goal);
	const FVector D = Goal - Cur;
	if (D.Size() > 25.f)
	{
		const FVector Step = D.GetSafeNormal() * FMath::Min(OpponentSpeed * 0.6f * Dt, D.Size());
		const FVector To = SweepOppMove(Cur, Cur + Step);
		Partner->SetActorLocation(FVector(To.X, To.Y, OppFloorZ) + PartnerHipsOffset);
	}
	const FVector Face = PPos - Flat(Partner->GetActorLocation() - PartnerHipsOffset);
	if (!Face.IsNearlyZero())
	{
		const float WantYaw = Face.Rotation().Yaw - 90.f;   // stand-in meshes face +Y
		Partner->SetActorRotation(FRotator(0.f, FMath::FixedTurn(Partner->GetActorRotation().Yaw, WantYaw, 360.f * Dt), 0.f));
	}
}

void ABBBeatFight::FaceOpponentToPlayer(float Dt, float Speed)
{
	ACharacter* P = GetPlayer();
	if (!Opponent || !P)
	{
		return;
	}
	const FVector D = Flat(P->GetActorLocation() - OpponentLocation());
	if (D.IsNearlyZero())
	{
		return;
	}
	// Stand-in meshes face +Y: actor yaw = facing - 90.
	const float Want = D.Rotation().Yaw - 90.f;
	const FRotator Cur = Opponent->GetActorRotation();
	const float Yaw = Speed <= 0.f ? Want : FMath::FixedTurn(Cur.Yaw, Want, Speed * Dt);
	Opponent->SetActorRotation(FRotator(0.f, Yaw, 0.f));
}

void ABBBeatFight::PlanNextMove(double FromBeat)
{
	const FBBFightSection* S = GetSection();
	if (!S || S->Pattern.Num() == 0)
	{
		return;
	}
	const int32 Count = S->Pattern.Num();
	const int32 Idx = PatternIndex % Count;
	const bool bLast = Idx == Count - 1;
	++PatternIndex;
	FPlannedMove M;
	M.Move = S->Pattern[Idx];
	M.StartBeat = FMath::CeilToDouble(FromBeat - 0.01);
	int32 Prep = 2;
	switch (M.Move)
	{
	case EBBFightMove::Strike: M.StrikeBeats = { M.StartBeat + 2 }; break;
	case EBBFightMove::Double: M.StrikeBeats = { M.StartBeat + 2, M.StartBeat + 3 }; break;
	case EBBFightMove::Shockwave: Prep = 3; M.StrikeBeats = { M.StartBeat + 3 }; break;
	case EBBFightMove::Teleport: M.StrikeBeats = { M.StartBeat + 2 }; break;
	case EBBFightMove::Zone: Prep = 3; M.StrikeBeats = { M.StartBeat + 3 }; break;
	case EBBFightMove::Rush: M.StrikeBeats = { M.StartBeat + 2, M.StartBeat + 2.5, M.StartBeat + 3 }; break;
	}
	const double LastStrike = M.StrikeBeats.Last();
	const int32 Gap = M.Move == EBBFightMove::Shockwave ? 4 : M.Move == EBBFightMove::Zone ? 2 : 3;
	M.EndBeat = S->bChain ? (bLast ? LastStrike + 4.0 : LastStrike + 1.0) : LastStrike + Gap + FMath::RoundToDouble(ExtraGapBeats);
	M.StrikeDone.Init(false, M.StrikeBeats.Num());
	M.AnimStarted.Init(false, M.StrikeBeats.Num());
	if (ACharacter* P = GetPlayer())
	{
		M.Target = P->GetActorLocation();
	}
	Moves.Add(M);
	SetDangerBeats();
}

void ABBBeatFight::SetDangerBeats()
{
	UBBStorySubsystem* Story = GetStory();
	if (!Story)
	{
		return;
	}
	TArray<int32> Beats;
	for (const FPlannedMove& M : Moves)
	{
		for (double B : M.StrikeBeats)
		{
			Beats.Add(FMath::RoundToInt(B));
		}
	}
	Story->SetDangerBeats(Beats);
}

void ABBBeatFight::StartOpponentAnimForStrike(UAnimationAsset* Anim, float Hit, double StrikeClock, float PrepSeconds)
{
	if (!Anim)
	{
		return;
	}
	// Fit the wind-up into the prep: speed up long wind-ups, start late into the anim when there is more time than needed.
	const float Rate = FMath::Clamp(Hit / FMath::Max(PrepSeconds * 0.92f, 0.05f), 1.f, 2.2f);
	const float Lead = FMath::Min(Hit / Rate, PrepSeconds * 0.92f);
	const float StartPos = FMath::Max(0.f, Hit - Lead * Rate);
	const double Wait = StrikeClock - Lead - Clock();
	PlayOnOpponent(Anim, Rate, StartPos + FMath::Max(0.f, static_cast<float>(-Wait)) * Rate, false);
}

void ABBBeatFight::TickOpponent(float Dt, double Beat)
{
	ACharacter* P = GetPlayer();
	if (!Opponent || !P)
	{
		return;
	}
	const FBBFightSection* S = GetSection();
	const float BeatSec = BeatSeconds();
	const FVector PPos = P->GetActorLocation();
	const FVector OPos = OpponentLocation();
	const float Dist = FVector::Dist2D(PPos, OPos);
	if ((bTutorial && !TutorialRobotAttacks()) || bBreakActive)
	{
		// Tutorial explanation / attack practice, or a BEAT BREAK: the robot only turns to Leon.
		if (Moves.Num() > 0)
		{
			Moves.Reset();
			SetDangerBeats();
			if (!bBreakActive)
			{
				PlayOnOpponent(OpponentIdle, 1.f, 0.f, true);
			}
		}
		PendingHurtClock = -1.0;
		HideRing(TelegraphRing);
		HideRing(ZoneDisc);
		if (!bBreakActive)
		{
			FaceOpponentToPlayer(Dt, 200.f);
		}
		return;
	}
	if (OppReceiveUntil > 0.0 && Clock() >= OppReceiveUntil)
	{
		OppReceiveUntil = -1.0;
		const bool bAttackAnim = Moves.Num() > 0 && Moves[0].AnimStarted.Contains(true);
		if (!bAttackAnim)
		{
			PlayOnOpponent(OpponentIdle, 1.f, 0.f, true);
		}
	}
	if (bTutorial && Moves.Num() == 0)
	{
		// Practice part of a striking step: the robot starts after a breath of two beats.
		OppStanceUntilBeat = FMath::Max(OppStanceUntilBeat, FMath::CeilToDouble(Beat) + 2.0);
		PlanNextMove(OppStanceUntilBeat);
	}

	if (Moves.Num() == 0 || Beat < Moves[0].StartBeat)
	{
		// Stance / gap: drift towards a comfortable distance, face Leon.
		HideRing(TelegraphRing);
		// (2026-12-08) Before a melee move, close in during the last two beats of the gap (walk / jog), so the attack
		// anim does not have to slide the body forward while it winds up.
		const bool bMeleeNext = Moves.Num() > 0 && Beat > Moves[0].StartBeat - 2.0
			&& (Moves[0].Move == EBBFightMove::Strike || Moves[0].Move == EBBFightMove::Double || Moves[0].Move == EBBFightMove::Rush);
		const float Keep = bMeleeNext ? FMath::Max(OpponentReach * 0.7f, 140.f) : 300.f;
		if (Dist > Keep && (bMeleeNext || Beat > OppStanceUntilBeat - 4.0))
		{
			SetOpponentLocation(OPos + Flat(PPos - OPos).GetSafeNormal() * FMath::Min(OpponentSpeed * (bMeleeNext ? 0.75f : 0.45f) * Dt, Dist - Keep));
		}
		FaceOpponentToPlayer(Dt, 360.f);
		if (Moves.Num() == 0)
		{
			PlanNextMove(FMath::Max(Beat + 1.0, OppStanceUntilBeat));
		}
		return;
	}

	FPlannedMove& M = Moves[0];
	const double FirstStrike = M.StrikeBeats[0];
	const bool bMelee = M.Move == EBBFightMove::Strike || M.Move == EBBFightMove::Double || M.Move == EBBFightMove::Rush;
	const FLinearColor Warn = M.Move == EBBFightMove::Teleport ? OpponentColor : FLinearColor(1.f, 0.12f, 0.06f, 1.f);

	// Prep beat sounds (rising) + small flash on the opponent.
	const int32 PrepTick = FMath::FloorToInt(Beat - M.StartBeat);
	if (Beat < FirstStrike && PrepTick != M.TelegraphTicks)
	{
		M.TelegraphTicks = PrepTick;
		const int32 PrepTotal = FMath::RoundToInt(FirstStrike - M.StartBeat);
		PlaySfx(SndTelegraph, 0.75f, 0.85f + 0.12f * PrepTick + (M.Move == EBBFightMove::Shockwave ? -0.2f : 0.f));
		OppFlash = 0.55f;
		OppFlashColor = Warn;
		if (PrepTick == 0 && M.Move == EBBFightMove::Shockwave)
		{
			Center(TEXT("JUMP!"), TEXT("바닥 충격파 — 점프로 넘으세요"), Warn, false);
		}
		else if (PrepTick == 0 && M.Move == EBBFightMove::Teleport)
		{
			// (2026-12-07 home) The purple mark was not explained anywhere: say what it is the moment it appears.
			Center(TEXT("순간이동 공격!"), FString::Printf(TEXT("%s가 보라 범위에 나타나 충격파  —  원이 닫히는 박자에 우클릭"), *OpponentName), Warn, false);
		}
		else if (PrepTick == 0 && M.Move == EBBFightMove::Zone)
		{
			// The zone is put where Leon stands now and stays there: three beats to walk (or dash) out of it.
			M.Target = PPos;
			Center(TEXT("MOVE!"), TEXT("빨간 구역 밖으로"), Warn, false);
		}
		UE_LOG(LogBBFight, Verbose, TEXT("prep %d/%d"), PrepTick + 1, PrepTotal);
	}

	// Movement during the prep.
	if (Beat < FirstStrike - 0.5)
	{
		if (bMelee && Dist > OpponentReach * 0.7f)
		{
			SetOpponentLocation(OPos + Flat(PPos - OPos).GetSafeNormal() * FMath::Min(OpponentSpeed * Dt, Dist - OpponentReach * 0.65f));
		}
		FaceOpponentToPlayer(Dt, 540.f);
		if (M.Move == EBBFightMove::Teleport && Beat < FirstStrike - 1.0)
		{
			// Mark beside Leon on the camera's right (always on screen, never behind the camera); it follows him until
			// one beat before the strike, then stays put so the blink can be read.
			APlayerController* PC = GetPC();
			const FRotator View(0.f, PC ? PC->GetControlRotation().Yaw : P->GetActorRotation().Yaw, 0.f);
			M.Target = FindFreeOppSpot(Flat(PPos + FRotationMatrix(View).GetUnitAxis(EAxis::Y) * 170.f + View.Vector() * 50.f));
		}
	}

	// Telegraph rings.
	const double PrepLen = FMath::Max(FirstStrike - M.StartBeat, 1.0);
	const float Prog = FMath::Clamp(static_cast<float>((Beat - M.StartBeat) / PrepLen), 0.f, 1.f);
	const float Blink = 0.65f + 0.35f * BeatPulse;
	if (Beat < FirstStrike + 0.1)
	{
		switch (M.Move)
		{
		case EBBFightMove::Shockwave:
			SetRing(TelegraphRing, TelegraphMID, OPos, FMath::Lerp(900.f, 120.f, Prog), Warn, Blink, 0.05f, 0.12f * Prog);
			break;
		case EBBFightMove::Zone:
			SetRing(ZoneDisc, ZoneMID, M.Target, ZoneRadius, Warn, 0.4f + 0.6f * Blink * Prog, 0.04f, 0.35f + 0.3f * Prog);
			HideRing(TelegraphRing);
			break;
		case EBBFightMove::Teleport:
		{
			// (2026-12-07) The purple area is the real reach of the blow that follows the blink; the closing ring meets
			// its edge on the strike beat. On the strike a shockwave bursts over the same area (StartBlast).
			const float Area = OpponentReach + 40.f;
			SetRing(ZoneDisc, ZoneMID, M.Target, Area, OpponentColor, 0.5f + 0.5f * Blink * Prog, 0.035f, 0.1f + 0.25f * Prog);
			SetRing(TelegraphRing, TelegraphMID, M.Target, FMath::Lerp(Area + 330.f, Area, Prog), OpponentColor, Blink, 0.05f, 0.f);
			break;
		}
		default:
			// Ring closing in on Leon: it reaches the inner circle on the strike beat.
			SetRing(TelegraphRing, TelegraphMID, PPos, FMath::Lerp(420.f, 70.f, Prog), Warn, Blink, 0.06f, 0.f);
			break;
		}
	}

	// Teleport: blink half a beat before the strike.
	if (M.Move == EBBFightMove::Teleport && !M.bTeleported && Beat >= FirstStrike - 0.5)
	{
		M.bTeleported = true;
		SpawnSpark(OpponentChest(), OpponentColor);
		SetOpponentLocation(M.Target, false);
		FaceOpponentToPlayer(Dt, 0.f);
		SpawnSpark(OpponentChest(), OpponentColor);
		PlaySfx(SndTeleport, 0.9f);
		Flash(OpponentColor, 0.25f);
		// Landing burst (small) - the area stays marked until the blow.
		StartBlast(M.Target, 160.f, 0.3f);
		HitLightLevel = 0.6f;
		HitLightColor = OpponentColor;
	}

	// Animations, timed so the contact frame lands on each strike beat.
	for (int32 i = 0; i < M.StrikeBeats.Num(); ++i)
	{
		if (M.AnimStarted[i])
		{
			continue;
		}
		const double StrikeClock = BeatToClock(M.StrikeBeats[i]);
		UAnimationAsset* Anim = nullptr;
		float Hit = 0.f;
		float Window = static_cast<float>(PrepLen) * BeatSec;
		if (i > 0)
		{
			Window = static_cast<float>(M.StrikeBeats[i] - M.StrikeBeats[i - 1]) * BeatSec;
		}
		switch (M.Move)
		{
		case EBBFightMove::Shockwave: Anim = OpponentSlam; Hit = OpponentSlamHit; break;
		case EBBFightMove::Zone: Anim = nullptr; break;
		case EBBFightMove::Double:
		case EBBFightMove::Rush:
			Anim = (i % 2 == 0) ? OpponentStrike2.Get() : OpponentStrike.Get();
			Hit = (i % 2 == 0) ? OpponentStrike2Hit : OpponentStrikeHit;
			if (M.Move == EBBFightMove::Rush || i == 0)
			{
				Anim = OpponentStrike2;
				Hit = OpponentStrike2Hit;
			}
			break;
		default: Anim = OpponentStrike; Hit = OpponentStrikeHit; break;
		}
		if (!Anim)
		{
			M.AnimStarted[i] = true;
			continue;
		}
		const float Rate = FMath::Clamp(Hit / FMath::Max(Window * 0.92f, 0.05f), 1.f, 2.2f);
		const float Lead = FMath::Min(Hit / Rate, Window * 0.92f);
		if (Clock() >= StrikeClock - Lead)
		{
			M.AnimStarted[i] = true;
			StartOpponentAnimForStrike(Anim, Hit, StrikeClock, Window);
		}
	}

	// Strikes.
	for (int32 i = 0; i < M.StrikeBeats.Num(); ++i)
	{
		if (!M.StrikeDone[i] && Beat >= M.StrikeBeats[i])
		{
			M.StrikeDone[i] = true;
			ResolveStrike(M, i);
		}
	}
	if (Beat >= M.StrikeBeats.Last() + 0.15)
	{
		HideRing(TelegraphRing);
		if (M.Move != EBBFightMove::Zone)
		{
			HideRing(ZoneDisc);
		}
	}
	if (Beat >= M.EndBeat)
	{
		const double End = M.EndBeat;
		Moves.RemoveAt(0);
		PlayOnOpponent(OpponentIdle, 1.f, 0.f, true);
		if (Partner)
		{
			// 2 vs 1: the other performer takes the next move.
			SwapAttackers();
		}
		PlanNextMove(End);
	}
}

void ABBBeatFight::ResolveStrike(FPlannedMove& M, int32 StrikeIndex)
{
	ACharacter* P = GetPlayer();
	if (!P)
	{
		return;
	}
	const double Now = Clock();
	const FVector PPos = P->GetActorLocation();
	const FVector OPos = OpponentLocation();
	// Only a real dodge press counts (right-click / PressDodge). Being invulnerable after a hit, during the encore
	// or during a counter is not a dodge: no "DODGE", no counter.
	const double SincePress = Now - DodgePressClock;
	const bool bDodgeInput = DodgePressClock > 0.0 && SincePress >= 0.0 && SincePress <= 0.36;
	const bool bJust = bDodgeInput && SincePress <= JustWindow;
	const bool bInvuln = Now < InvulnUntil;
	UBBStorySubsystem* Story = GetStory();

	if (M.Move == EBBFightMove::Shockwave)
	{
		WaveStartClock = Now;
		WaveCenter = OPos;
		WaveRadiusPrev = 0.f;
		bWaveHitChecked = false;
		PlaySfx(SndShock, 1.f);
		Flash(FLinearColor(1.f, 0.2f, 0.1f, 1.f), 0.35f);
		HitLightLevel = 1.f;
		HitLightColor = FLinearColor(1.f, 0.2f, 0.1f, 1.f);
		if (APlayerController* PC = GetPC())
		{
			if (ShakeHurt)
			{
				PC->ClientStartCameraShake(ShakeHurt, 0.35f);
			}
		}
		return;
	}
	if (M.Move == EBBFightMove::Zone)
	{
		ZoneBlastClock = Now;
		PlaySfx(SndShock, 0.9f, 1.2f);
		HitLightLevel = 1.f;
		HitLightColor = FLinearColor(1.f, 0.15f, 0.1f, 1.f);
		if (FVector::Dist2D(PPos, M.Target) < ZoneRadius && !bInvuln && Now >= DodgeUntil + 0.05)
		{
			HurtPlayer(WaveDamage, TEXT("zone"));
		}
		else if (Mode == EBBFightMode::Restore)
		{
			SectionPoints += 4.f;
			Center(TEXT("CLEAR"), TEXT("구역 회피  +4"), Cyan, false);
		}
		return;
	}

	// Melee: in reach and in front of the opponent. A dodge carries Leon away, so the reach is tested from where
	// he stood when he pressed (the blow would have hit him there).
	const FVector ToP = Flat((bDodgeInput ? DodgeFromPos : PPos) - OPos);
	FVector Fwd = Opponent ? FRotator(0.f, Opponent->GetActorRotation().Yaw + 90.f, 0.f).Vector() : FVector::ForwardVector;
	// The teleport blow is a shockwave all around the landing spot (the purple area), not only in front.
	const bool bTeleBlast = M.Move == EBBFightMove::Teleport;
	const bool bInFront = bTeleBlast || FVector::DotProduct(ToP.GetSafeNormal(), Fwd) > 0.25f;
	if (bTeleBlast)
	{
		HideRing(ZoneDisc);
		HideRing(TelegraphRing);
		StartBlast(OPos, OpponentReach + 40.f, 0.45f);
		PlaySfx(SndShock, 0.7f, 1.35f);
		HitLightLevel = 1.f;
		HitLightColor = OpponentColor;
		if (APlayerController* PC = GetPC())
		{
			if (ShakeHit)
			{
				PC->ClientStartCameraShake(ShakeHit, 0.35f);
			}
		}
	}
	const float Dist = ToP.Size();
	PlaySfx(SndHitSoft, 0.55f, 0.8f);
	OppFlash = 0.8f;
	OppFlashColor = FLinearColor(1.f, 0.25f, 0.15f, 1.f);
	if (Dist <= OpponentReach + 40.f && bInFront)
	{
		if (bCounterQueued)
		{
			// Mid echo counter: untouchable, nothing to show.
		}
		else if (bJust && EncoreLeft == 0)
		{
			JustDodge(false);
		}
		else if (bDodgeInput)
		{
			Center(TEXT("DODGE"), Mode == EBBFightMode::Restore ? TEXT("회피 성공  +4   ·   타격 박자에 맞추면 반격") : TEXT("회피 성공   ·   타격 박자에 맞추면 반격"), Cyan, false);
			if (Mode == EBBFightMode::Restore)
			{
				SectionPoints += 4.f;
			}
			Flash(Cyan, 0.12f);
			AddScore(100, false);
			TutorialProgress(3);
		}
		else if (!bInvuln)
		{
			// Hit - unless a late right-click comes within LateWindow (rhythm games forgive a hair late).
			PendingHurtClock = Now + LateWindow;
			PendingHurtDamage = StrikeDamage;
		}
	}
	(void)Story;
	(void)StrikeIndex;
}

// ---------------- player ----------------

void ABBBeatFight::TickPlayer(float Dt)
{
	APlayerController* PC = GetPC();
	ACharacter* P = GetPlayer();
	if (!PC || !P)
	{
		return;
	}
	const double Now = Clock();
	for (int32 i = 0; i < 3; ++i)
	{
		Cooldown[i] = FMath::Max(0.f, Cooldown[i] - Dt);
	}

	// Stage edge guard: whatever moved Leon (walking, dash, knockback), he never ends up over the open edge
	// of a stage (he would hang in the air there). Back to the last spot that had floor under it.
	{
		const FVector Cur = P->GetActorLocation();
		if (HasStageFloor(Cur))
		{
			LastSafePlayerLoc = Cur;
			bLastSafeValid = true;
		}
		else if (bLastSafeValid)
		{
			P->SetActorLocation(FVector(LastSafePlayerLoc.X, LastSafePlayerLoc.Y, FMath::Max(Cur.Z, LastSafePlayerLoc.Z)), false, nullptr, ETeleportType::TeleportPhysics);
			if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
			{
				Move->Velocity.X = 0.f;
				Move->Velocity.Y = 0.f;
			}
			DodgeUntil = FMath::Min(DodgeUntil, Now);
			LungeUntil = FMath::Min(LungeUntil, Now);
		}
	}

	// Lunge / dodge movement (swept so walls stop it).
	if (Now < LungeUntil)
	{
		const FVector Cur = P->GetActorLocation();
		const FVector To = FVector(LungeTarget.X, LungeTarget.Y, Cur.Z);
		const FVector Step = (To - Cur).GetClampedToMaxSize(LungeSpeed * Dt);
		if (HasStageFloor(Cur + Step))
		{
			P->SetActorLocation(Cur + Step, true);
		}
	}
	if (Now < DodgeUntil)
	{
		// The dash never carries Leon past the arena edge (a wall right behind him squashes the camera).
		const FVector Cur = P->GetActorLocation();
		const FVector C = Flat(GetActorLocation());
		FVector Next = Flat(Cur + DodgeDir * 1650.f * Dt) - C;
		const float Edge = ArenaRadius + 40.f;
		if (Next.Size() > Edge)
		{
			Next = Next.GetSafeNormal() * FMath::Max(Edge, (Flat(Cur) - C).Size());
		}
		// ...nor over a stage lip: the dash just stops at the edge.
		if (HasStageFloor(FVector(C.X + Next.X, C.Y + Next.Y, Cur.Z)))
		{
			P->SetActorLocation(FVector(C.X + Next.X, C.Y + Next.Y, Cur.Z), true);
		}
	}
	if (PlayerRateSwitchClock > 0.0 && Now >= PlayerRateSwitchClock)
	{
		// Big move: after the impact the follow-through plays at its own pace.
		PlayerRateSwitchClock = -1.0;
		if (P->GetMesh() && P->GetMesh()->GetAnimationMode() == EAnimationMode::AnimationSingleNode)
		{
			P->GetMesh()->SetPlayRate(PlayerRateAfter);
		}
	}
	if (PlayerAnimEnd > 0.0 && Now >= PlayerAnimEnd)
	{
		ReturnPlayerAnim();
	}
	if (PlayerBusyUntil > 0.0 && Now >= PlayerBusyUntil)
	{
		PlayerBusyUntil = -1.0;
		LockMove(false);
	}

	// A strike that connected: it hurts once the late-dodge grace is over.
	if (PendingHurtClock > 0.0 && Now >= PendingHurtClock)
	{
		PendingHurtClock = -1.0;
		HurtPlayer(PendingHurtDamage, TEXT("strike"));
	}

	// Echo counter: Leon (and the echo) start moving so the blow lands on the beat after the dodged strike.
	if (bCounterQueued)
	{
		if (!bCounterStarted && Now >= CounterStartClock)
		{
			StartCounterMove();
		}
		if (Now > CounterClock + 0.3)
		{
			bCounterQueued = false;
		}
	}

	// Pending impacts (on the beat).
	// (Taken out first: a hit can end the fight, which clears PendingHits.)
	TArray<FPendingHit> Due;
	for (FPendingHit& H : PendingHits)
	{
		if (!H.bDone && Now >= H.Time)
		{
			H.bDone = true;
			Due.Add(H);
		}
	}
	PendingHits.RemoveAll([](const FPendingHit& H) { return H.bDone; });
	for (FPendingHit& H : Due)
	{
		ApplyHit(H);
	}

	// Input.
	const bool bAttackDown = PC->IsInputKeyDown(EKeys::LeftMouseButton);
	const bool bDodgeDown = PC->IsInputKeyDown(EKeys::RightMouseButton);
	const bool bBreakDown = PC->IsInputKeyDown(EKeys::Q);
	const bool bAttack = (bAttackDown && !bPrevAttack) || bInjectAttack;
	// While a tutorial step is explained, PressConfirm / Enter belong to the tutorial (start the practice).
	const bool bTutExplain = bTutorial && TutPhase == 0;
	const bool bDodge = (bDodgeDown && !bPrevDodge) || bInjectDodge || (bInjectConfirm && !bTutExplain);
	const bool bBreakKey = ((bBreakDown && !bPrevSkill[0]) || InjectSkill == 0) && !bTutExplain;
	const bool bEDown = PC->IsInputKeyDown(EKeys::E);
	const bool bRDown = PC->IsInputKeyDown(EKeys::R);
	const bool bSkillEKey = ((bEDown && !bPrevSkill[1]) || InjectSkill == 1) && !bTutExplain;
	const bool bUltKey = ((bRDown && !bPrevSkill[2]) || InjectSkill == 2) && !bTutExplain;
	bPrevSkill[0] = bBreakDown;
	bPrevSkill[1] = bEDown;
	bPrevSkill[2] = bRDown;
	bPrevAttack = bAttackDown;
	bPrevDodge = bDodgeDown;
	bInjectAttack = bInjectDodge = false;
	if (!bTutExplain)
	{
		bInjectConfirm = false;
	}
	InjectSkill = -1;

	// R ENCORE: the anim is re-synced on every blow so each lands on its beat.
	TickEncore();

	// BEAT BREAK running: the keys are the notes' keys (the next unjudged note takes the press).
	if (bBreakActive)
	{
		for (int32 i = 0; i < BreakNotes.Num(); ++i)
		{
			if (BreakNotes[i].Judge < 0)
			{
				// Too early (more than half a beat before its beat) = ignored.
				if (BeatToClock(BreakNotes[i].Beat) - Now > BeatSeconds() * 0.5)
				{
					break;
				}
				if (bAttack) { JudgeBreakNote(i, TEXT("LMB")); }
				else if (bDodge) { JudgeBreakNote(i, TEXT("RMB")); }
				else if (bBreakKey) { JudgeBreakNote(i, TEXT("Q")); }
				else if (bUltKey) { JudgeBreakNote(i, TEXT("R")); }
				break;
			}
		}
		return;
	}

	const bool bHurtLocked = Now < InvulnUntil - 0.3 && HurtAge < 0.45f;
	if (bHurtLocked || bCounterQueued)
	{
		return;
	}
	// A late press while a strike is about to hurt saves Leon even during the dodge cooldown.
	const bool bLateSave = PendingHurtClock > 0.0 && Now <= PendingHurtClock;
	if (bDodge && !IsTaught(0))
	{
		NotTaughtYet(0);
	}
	else if (bDodge && (Now >= DodgeCooldownUntil || bLateSave))
	{
		DoDodge();
		return;
	}
	if (Now < DodgeUntil)
	{
		return;
	}
	const bool bFree = Now >= PlayerBusyUntil - 0.12;
	if (bBreakKey && !IsTaught(1))
	{
		NotTaughtYet(1);
	}
	else if (bBreakKey)
	{
		if (BreakGauge >= 1.f)
		{
			StartBreak();
			return;
		}
		Center(TEXT("BREAK 게이지 부족"), FString::Printf(TEXT("%d%%  —  공격을 맞혀 게이지를 채우세요"), FMath::FloorToInt(BreakGauge * 100.f)), FLinearColor(0.6f, 0.65f, 0.75f, 1.f), false);
	}
	if (bUltKey && IsUltimateUnlocked())
	{
		// R is not a free button: it only exists as the last note of a BEAT BREAK.
		// (2026-12-07) Before it is revealed R does nothing and says nothing: a hidden skill to be found.
		// (2026-12-08) Revealed: no sentence either - the HUD R key shakes (it waits for the BEAT BREAK).
		UltPokeAt = Clock();
		PlaySfx(SndTelegraph, 0.35f, 1.4f);
	}
	if (bSkillEKey && bFree && bEnableSkillE)
	{
		DoSkillE();
		return;
	}
	if (bAttack && bFree)
	{
		DoAttack(0);
	}
}

void ABBBeatFight::TickFightCamera(float Dt)
{
	// Soft camera assist, every frame of the fight (attacks, dodges and counters included):
	// - opponent far off to the side or behind the camera -> swing back quickly;
	// - opponent straight behind Leon's back -> ease it ~22 deg off-centre so Leon's body never hides it
	//   (only while the mouse is idle, so it never fights the player's own camera).
	APlayerController* PC = GetPC();
	ACharacter* P = GetPlayer();
	if (!PC || !P || !Opponent || PC->GetViewTarget() != P)
	{
		return;
	}
	const FVector D = Flat(OpponentLocation() - P->GetActorLocation());
	if (D.Size() < 30.f)
	{
		return;
	}
	const FRotator CR = PC->GetControlRotation();
	const float Delta = FMath::FindDeltaAngleDegrees(CR.Yaw, D.Rotation().Yaw);
	const float Want = (Delta >= 0.f ? 22.f : -22.f);
	float MouseX = 0.f, MouseY = 0.f;
	PC->GetInputMouseDelta(MouseX, MouseY);
	const bool bMouseIdle = FMath::Abs(MouseX) + FMath::Abs(MouseY) < 0.01f;
	float Rate = 0.f;
	if (FMath::Abs(Delta) > 45.f)
	{
		Rate = FMath::Abs(Delta) > 100.f ? 260.f : 150.f;
	}
	else if (FMath::Abs(Delta) < 20.f && D.Size() < 650.f && bMouseIdle)
	{
		Rate = 60.f;
	}
	if (Rate > 0.f)
	{
		const float Turn = FMath::Clamp(Delta - Want, -Rate * Dt, Rate * Dt);
		PC->SetControlRotation(FRotator(CR.Pitch, CR.Yaw + Turn, 0.f));
	}
}

int32 ABBBeatFight::JudgeOf(float Offset)
{
	// PERFECT / GOOD / BAD / MISS (seconds from the nearest beat; at 134 BPM half a beat is 0.22 s).
	const float A = FMath::Abs(Offset);
	return A <= 0.05f ? 0 : A <= 0.10f ? 1 : A <= 0.16f ? 2 : 3;
}

void ABBBeatFight::DoAttack(int32 Kind)
{
	UBBStorySubsystem* Story = GetStory();
	ACharacter* P = GetPlayer();
	APlayerController* PC = GetPC();
	if (!Story || !P || !PC)
	{
		return;
	}
	(void)Kind;
	const double Now = Clock();
	float Offset = 0.f;
	Story->JudgeNow(Offset);
	const int32 Judge = Story->IsBeatClockRunning() ? JudgeOf(Offset) : 3;
	const bool bOnBeat = Judge <= 2;

	// 4-beat combo: presses that are not MISS, at most one resting beat apart, chain; the 4th is the finisher.
	const double Beat = BeatNow();
	const bool bChained = ChainStep > 0 && ChainStep < 4 && Judge < 3 && (Beat - LastAttackBeat) < 2.6;
	ChainStep = bChained ? ChainStep + 1 : 1;
	LastAttackBeat = Beat;
	LastAttackClock = Now;
	const bool bFinisher = ChainStep == 4;

	UAnimationAsset* Anim = nullptr;
	float Hit = 0.5f;
	if (bFinisher && (PlayerFinisher || PlayerSkillE))
	{
		Anim = PlayerFinisher ? PlayerFinisher.Get() : PlayerSkillE.Get();
		Hit = PlayerFinisher ? PlayerFinisherHit : PlayerSkillEHit;
	}
	else if (PlayerCombo.Num() > 0)
	{
		const int32 I = (ChainStep - 1) % PlayerCombo.Num();
		Anim = PlayerCombo[I];
		Hit = PlayerComboHit.IsValidIndex(I) ? PlayerComboHit[I] : 0.5f;
	}
	static const float Mults[4] = { 1.5f, 1.2f, 1.f, 0.6f };
	const float Base = bFinisher ? 28.f : 10.f;
	// The impact goes on the beat the press was judged against (early press -> a bit later; late -> right away).
	// (2026-12-07 home) The finisher is a big kick with a long wind-up: it lands on the NEXT beat (the downbeat after
	// the four presses), so the whole motion plays instead of popping in mid-air.
	float Delay = bOnBeat ? FMath::Clamp(-Offset, 0.045f, 0.16f) : 0.1f;
	if (bFinisher && Anim)
	{
		double ImpactClock = BeatToClock(FMath::RoundToDouble(Beat) + 1.0);
		if (ImpactClock - Now < 0.2)
		{
			ImpactClock += BeatSeconds();
		}
		Delay = static_cast<float>(ImpactClock - Now);
	}
	const float Reach = 450.f;

	// Face the opponent and close the distance during the wind-up.
	if (Opponent)
	{
		const FVector D = Flat(OpponentLocation() - P->GetActorLocation());
		if (D.Size() < Reach)
		{
			P->SetActorRotation(FRotator(0.f, D.Rotation().Yaw, 0.f));
			const float Stop = bFinisher ? 125.f : 105.f;
			if (D.Size() > Stop)
			{
				// (The finisher closes in during the first part of its wind-up.)
				const float LungeTime = bFinisher ? FMath::Min(Delay * 0.6f, 0.3f) : Delay;
				LungeTarget = P->GetActorLocation() + D.GetSafeNormal() * (D.Size() - Stop);
				LungeSpeed = FMath::Min((D.Size() - Stop) / FMath::Max(LungeTime, 0.05f), 2200.f);
				LungeUntil = Now + LungeTime;
			}
		}
	}

	// Animation so the contact frame matches the impact time.
	if (Anim && bFinisher)
	{
		const double Impact = Now + Delay;
		PlayBigMove(Anim, Hit, Impact);
		PlayerBusyUntil = Impact + 0.22;
		LockMove(true);
		if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
		{
			Move->StopMovementImmediately();
		}
	}
	else if (Anim)
	{
		float Rate = 1.35f;
		float Start = Hit - Delay * Rate;
		if (Start < 0.f)
		{
			Rate = FMath::Clamp(Hit / FMath::Max(Delay, 0.03f), 1.f, 3.2f);
			Start = FMath::Max(0.f, Hit - Delay * Rate);
		}
		const double Impact = Now + Delay;
		PlayOnPlayer(Anim, Rate, Start, Impact + (bFinisher ? 0.45 : 0.32), true);
		PlayerBusyUntil = Impact + (bFinisher ? 0.22 : 0.16);
		LockMove(true);
		if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
		{
			Move->StopMovementImmediately();
		}
	}

	FPendingHit H;
	H.Time = Now + Delay;
	H.Damage = Base * Mults[Judge];
	H.Points = static_cast<float>(4 - Judge);
	H.Judge = Judge;
	H.bSkill = false;
	H.bBig = bFinisher;
	H.Kind = 0;
	H.Chain = ChainStep;
	PendingHits.Add(H);

	// Judge, combo, score (the press is what is judged; a whiff still counts for the rhythm).
	Combo = Judge <= 1 ? Combo + 1 : 0;
	MaxCombo = FMath::Max(MaxCombo, Combo);
	CountJudge(Judge);
	static const int32 Pts[4] = { 300, 200, 100, 0 };
	AddScore(Pts[Judge], true);
	static const EBBBeatJudge Map[4] = { EBBBeatJudge::Perfect, EBBBeatJudge::Good, EBBBeatJudge::Bad, EBBBeatJudge::Miss };
	Story->ShowJudgeOnHUD(Map[Judge], Combo, Offset);
	TutorialProgress(1, Judge <= 1 ? 1 : 0, Judge);
	if (Judge == 0 && Cooldown[1] > 0.f)
	{
		// PERFECT on the beat brings the spin kick back sooner.
		Cooldown[1] = FMath::Max(0.f, Cooldown[1] - PerfectCooldownCut);
		if (Cooldown[1] <= 0.f)
		{
			SkillFlash[1] = 1.f;
		}
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT attack step %d judge %d offset %+.3f delay %.3f"), ChainStep, Judge, Offset, Delay);
	if (bFinisher)
	{
		ChainStep = 0;
	}
}

void ABBBeatFight::DoSkillE()
{
	UBBStorySubsystem* Story = GetStory();
	ACharacter* P = GetPlayer();
	if (!Story || !P)
	{
		return;
	}
	if (Cooldown[1] > 0.f)
	{
		Center(TEXT("E  회전 킥"), FString::Printf(TEXT("쿨타임 %.1f초   ·   PERFECT 공격마다 -%.1f초"), Cooldown[1], PerfectCooldownCut), FLinearColor(0.6f, 0.65f, 0.75f, 1.f), false);
		return;
	}
	UAnimationAsset* Anim = PlayerSkillE ? PlayerSkillE.Get() : PlayerFinisher.Get();
	const float Hit = PlayerSkillE ? PlayerSkillEHit : PlayerFinisherHit;
	const double Now = Clock();
	float Offset = 0.f;
	Story->JudgeNow(Offset);
	const int32 Judge = Story->IsBeatClockRunning() ? JudgeOf(Offset) : 3;
	const bool bOnBeat = Judge <= 2;
	// Like an attack: the kick lands on the beat the press was judged against.
	const float Delay = bOnBeat ? FMath::Clamp(-Offset, 0.045f, 0.16f) : 0.1f;
	ChainStep = 0;
	if (Opponent)
	{
		const FVector D = Flat(OpponentLocation() - P->GetActorLocation());
		if (D.Size() < 480.f)
		{
			P->SetActorRotation(FRotator(0.f, D.Rotation().Yaw, 0.f));
			const float Stop = 115.f;
			if (D.Size() > Stop)
			{
				LungeTarget = P->GetActorLocation() + D.GetSafeNormal() * (D.Size() - Stop);
				LungeSpeed = FMath::Min((D.Size() - Stop) / FMath::Max(Delay, 0.05f), 2600.f);
				LungeUntil = Now + Delay;
			}
		}
	}
	// (Big move: on the next beat, whole wind-up - see PlayBigMove.)
	double Impact = BeatToClock(FMath::RoundToDouble(BeatNow()) + 1.0);
	if (Impact - Now < 0.2)
	{
		Impact += BeatSeconds();
	}
	if (Anim)
	{
		PlayBigMove(Anim, Hit, Impact);
		PlayerBusyUntil = Impact + 0.25;
		LockMove(true);
		if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
		{
			Move->StopMovementImmediately();
		}
	}
	static const float Mults[4] = { 1.5f, 1.2f, 1.f, 0.6f };
	FPendingHit H;
	H.Time = Impact;
	H.Damage = SkillEDamage * Mults[Judge];
	H.Points = static_cast<float>(6 - FMath::Min(Judge, 3));
	H.Judge = Judge;
	H.bSkill = true;
	H.bBig = true;
	H.Kind = 2;
	PendingHits.Add(H);
	Cooldown[1] = CooldownMax[1];
	SkillFlash[1] = 1.f;

	Combo = Judge <= 1 ? Combo + 1 : 0;
	MaxCombo = FMath::Max(MaxCombo, Combo);
	CountJudge(Judge);
	static const int32 Pts[4] = { 500, 300, 150, 0 };
	AddScore(Pts[Judge], true);
	static const EBBBeatJudge Map[4] = { EBBBeatJudge::Perfect, EBBBeatJudge::Good, EBBBeatJudge::Bad, EBBBeatJudge::Miss };
	Story->ShowJudgeOnHUD(Map[Judge], Combo, Offset);
	PlaySfx(SndDodge, 0.5f, 0.8f);
	UE_LOG(LogBBFight, Display, TEXT("FIGHT skill E judge %d offset %+.3f delay %.3f"), Judge, Offset, Delay);
}

void ABBBeatFight::ApplyHit(FPendingHit& H)
{
	ACharacter* P = GetPlayer();
	APlayerController* PC = GetPC();
	if (!P || State != EState::Fight)
	{
		return;
	}
	const float Dist = Opponent ? FVector::Dist2D(P->GetActorLocation(), OpponentLocation()) : 99999.f;
	const bool bConnect = Dist < (H.bSkill ? 260.f : 210.f);
	if (!bConnect)
	{
		PlaySfx(SndHitSoft, 0.35f, 1.3f);
		return;
	}
	if (SyncScreen && bTutorial)
	{
		// The wall screen: Rion's live signal spikes; on-beat hits light up the old signal (흐름 5).
		SyncScreen->PulseLive(H.bBig ? 1.f : 0.7f, H.Judge <= 1);
	}
	const FBBFightSection* S = GetSection();
	if (Mode == EBBFightMode::Damage)
	{
		OppHP = FMath::Max(0.f, OppHP - H.Damage);
		if (bTutorial && TutStage < 6)
		{
			// The practice robot takes no damage until the last step ("로봇을 쓰러뜨리세요", 2026-12-11).
			OppHP = OpponentHealth;
		}
	}
	if (H.Kind == 0)
	{
		// The BREAK gauge fills with hits that connect: more for PERFECT, a bonus for the finisher.
		static const float Fill[4] = { 0.10f, 0.07f, 0.04f, 0.f };
		AddGauge(Fill[FMath::Clamp(H.Judge, 0, 3)] + (H.bBig ? 0.06f : 0.f));
		TutorialProgress(0);
		if (H.Chain == 4)
		{
			AddScore(H.Judge <= 1 ? 500 : 250, false);
			Center(TEXT("FINISH!"), TEXT("4박 콤보 피니시"), FLinearColor(1.f, 0.85f, 0.4f, 1.f), false);
			TutorialProgress(2);
		}
	}
	else if (H.Kind == 2)
	{
		AddGauge(H.Judge <= 1 ? 0.12f : 0.06f);
		AddScore(H.Judge <= 1 ? 300 : 120, false);
		Center(TEXT("SPIN KICK"), H.Judge == 0 ? TEXT("PERFECT  ·  E") : TEXT("E"), FLinearColor(1.f, 0.62f, 0.25f, 1.f), false);
	}
	else if (H.Kind == 3 && H.bBig)
	{
		Center(TEXT("ENCORE!"), FString::Printf(TEXT("궁극기   ·   %d 연타 전부 박자 위"), EncoreClocks.Num()), FLinearColor(1.f, 0.35f, 0.3f, 1.f), true);
		AddScore(2000, false);
		PlaySfx(SndBreak, 1.f, 0.9f);
		PlayerWaveStart = Clock();
		PlayerWaveCenter = P->GetActorLocation();
		PlayerWaveMax = 1400.f;
	}
	if (H.Kind == 4)
	{
		static const TCHAR* Names[3] = { TEXT("ECHO COUNTER"), TEXT("ECHO COUNTER ×2"), TEXT("ECHO COUNTER ×3") };
		Center(Names[FMath::Clamp(CounterStack - 1, 0, 2)], FString::Printf(TEXT("다음 박자 반격   ·   %.0f"), H.Damage), Cyan, CounterStack >= 3);
		EchoFlash = 1.f;
		PlaySfx(SndEncore, 0.35f + 0.15f * CounterStack, 1.2f);
		AddGauge(0.05f);
		AddScore(250 * FMath::Max(CounterStack, 1), false);
	}
	else
	{
		SectionPoints += H.Points;
		// (Eve's sections only - in a health fight it means nothing - and never over the ENCORE banner.)
		if (S && Mode == EBBFightMode::Restore && !bEncoreActive && S->Goal > 0.f && !bSectionGoalToastShown && SectionPoints >= S->Goal)
		{
			bSectionGoalToastShown = true;
			Center(TEXT("SYNC"), TEXT("구간 기록 확보 — 이 구간이 끝나면 다음으로"), S->Color, false);
		}
	}
	if (OpponentHitReacts.Num() > 0 && !bTutorial && !(Mode == EBBFightMode::Damage && OppHP <= 0.f))
	{
		// (2026-12-13) A real hit reaction on whoever took the blow, between their moves (never over an attack).
		const bool bIdle = Moves.Num() == 0 || BeatNow() < Moves[0].StartBeat - 0.2;
		if (bIdle)
		{
			const bool bHeavyBlow = H.bBig || H.Kind == 2 || (H.Kind == 4 && CounterStack >= 3);
			UAnimationAsset* React = nullptr;
			if (bHeavyBlow && OpponentHitHeavy)
			{
				React = OpponentHitHeavy;
			}
			else
			{
				int32 Pick = FMath::RandRange(0, OpponentHitReacts.Num() - 1);
				if (OpponentHitReacts.Num() > 1 && Pick == LastHitReact)
				{
					Pick = (Pick + 1 + FMath::RandRange(0, OpponentHitReacts.Num() - 2)) % OpponentHitReacts.Num();
				}
				LastHitReact = Pick;
				React = OpponentHitReacts[Pick];
			}
			if (React)
			{
				// The R flurry: every blow restarts a quick, sharp jolt (several in a second); otherwise the full reaction.
				const bool bFlurry = H.Kind == 3 && !H.bBig;
				const float Rate = bFlurry ? 1.7f : (bHeavyBlow ? 1.f : OpponentHitReactRate);
				PlayOnOpponent(React, Rate, bFlurry ? 0.04f : 0.f, false);
				OppReceiveUntil = Clock() + FMath::Min(React->GetPlayLength() / FMath::Max(Rate, 0.1f), bHeavyBlow ? 1.1f : 0.8f);
			}
		}
	}
	else if (Mode == EBBFightMode::Restore && OpponentReceive)
	{
		// Eve is a stage partner, not a target: between her moves she takes the blow with a short receiving motion.
		const bool bIdle = Moves.Num() == 0 || BeatNow() < Moves[0].StartBeat - 0.2;
		if (bIdle)
		{
			PlayOnOpponent(OpponentReceive, OpponentReceiveRate, 0.f, false);
			OppReceiveUntil = Clock() + FMath::Min(OpponentReceive->GetPlayLength() / FMath::Max(OpponentReceiveRate, 0.1f), 0.75f);
		}
	}

	const FVector Spark = OpponentChest() + Flat(P->GetActorLocation() - OpponentLocation()).GetSafeNormal() * 35.f;
	static const float Strengths[4] = { 1.f, 0.65f, 0.45f, 0.3f };
	const float Strength = Strengths[FMath::Clamp(H.Judge, 0, 3)];
	// Recorded punch (heavy for PERFECT / finishers / counters / skills), a slightly different one and pitch every time.
	const bool bHeavy = H.Judge == 0 || H.bBig || H.Kind != 0;
	PlaySfx(PickPunch(bHeavy), 0.75f + 0.25f * Strength, (H.bBig ? 0.88f : 1.f) * FMath::FRandRange(0.95f, 1.05f));
	if (H.Judge <= 1)
	{
		PlaySfx(SndHit, 0.3f, H.bBig ? 0.85f : 1.f);   // the old synth thump, low, keeps the beat-like punch
	}
	if (H.Judge == 0)
	{
		PlaySfx(SndPerfect, H.bBig ? 0.7f : 0.45f);
		PlayerWaveStart = Clock();
		PlayerWaveCenter = P->GetActorLocation();
		PlayerWaveMax = H.bBig ? 1000.f : 520.f;
	}
	SpawnSpark(Spark, H.Judge == 0 ? Cyan : FLinearColor::White);
	OppFlash = 1.f;
	OppFlashColor = H.Judge == 0 ? Cyan : FLinearColor::White;
	HitLightLevel = FMath::Max(HitLightLevel, 0.45f + 0.55f * Strength);
	HitLightColor = H.Judge == 0 ? Blue : FLinearColor(0.9f, 0.92f, 1.f, 1.f);
	if (H.Judge == 0 || H.bBig)
	{
		Flash(H.Judge == 0 ? Cyan : FLinearColor::White, H.bBig ? 0.35f : 0.18f);
	}
	if (PC && ShakeHit)
	{
		PC->ClientStartCameraShake(ShakeHit, (H.bBig ? 1.2f : 0.7f) * Strength);
	}
	// Hit-stop on the two bodies only (the music clock is not touched).
	const float Stop = H.Judge == 0 ? (H.bBig ? 0.11f : 0.065f) : 0.035f;
	P->CustomTimeDilation = 0.03f;
	if (Opponent)
	{
		Opponent->CustomTimeDilation = 0.03f;
	}
	SpeedUntil = Stop;

	if (H.Kind == 3)
	{
		// (2026-12-12) R is the hidden skill: every blow hits harder than anything else in the fight.
		const FLinearColor Red(1.f, 0.3f, 0.22f, 1.f);
		const FLinearColor Gold(1.f, 0.78f, 0.3f, 1.f);
		const FVector Side = FVector::CrossProduct(FVector::UpVector, Flat(OpponentLocation() - P->GetActorLocation()).GetSafeNormal());
		SpawnSpark(Spark + Side * 22.f + FVector(0.f, 0.f, 14.f), Gold);
		SpawnSpark(Spark - Side * 18.f - FVector(0.f, 0.f, 10.f), Red);
		PlaySfx(PickPunch(true), 0.7f, FMath::FRandRange(0.72f, 0.8f));   // a second, lower body to every blow
		PlaySfx(SndBreak, H.bBig ? 1.f : 0.45f, H.bBig ? 0.62f : 1.35f);
		OppFlashColor = H.bBig ? FLinearColor::White : Red;
		HitLightLevel = 1.f;
		HitLightColor = H.bBig ? FLinearColor::White : Red;
		Flash(H.bBig ? FLinearColor::White : Gold, H.bBig ? 0.85f : 0.3f);
		EncoreFovKick = H.bBig ? 2.2f : 1.f;
		if (PC && ShakeHit)
		{
			PC->ClientStartCameraShake(ShakeHit, H.bBig ? 2.4f : 1.1f);
		}
		// Longer freeze on the bodies: short on each blow, a real stop on the last one.
		SpeedUntil = H.bBig ? 0.32f : 0.09f;
		if (H.bBig && Opponent)
		{
			// The last blow throws the opponent back (traced so it never goes into a wall).
			const FVector Dir = Flat(OpponentLocation() - P->GetActorLocation()).GetSafeNormal();
			const FVector From = Opponent->GetActorLocation();
			FVector To = From + Dir * 140.f;
			FHitResult Hit;
			FCollisionQueryParams Q(SCENE_QUERY_STAT(BBEncoreKnock), false, Opponent);
			Q.AddIgnoredActor(P);
			const FVector Up(0.f, 0.f, 60.f);
			if (GetWorld()->LineTraceSingleByChannel(Hit, From + Up, To + Up, ECC_WorldStatic, Q))
			{
				To = From + Dir * FMath::Max(0.f, Hit.Distance - 50.f);
			}
			KnockFrom = From;
			KnockTo = To;
			KnockStart = Clock() + 0.3;   // after the freeze
			WaveStartClock = Clock();
		}
	}

	// During an ENCORE the win / next phase waits for EndBreak (it checks both): no PHASE banner cutting the six blows.
	if (Mode == EBBFightMode::Damage && S && !bEncoreActive)
	{
		const float Frac = OppHP / FMath::Max(OpponentHealth, 1.f);
		if (OppHP <= 0.f)
		{
			Win();
		}
		else if (SectionIndex + 1 < Sections.Num() && Frac <= S->EndHealthFraction)
		{
			if (!S->FlagOnDone.IsNone())
			{
				if (UBBStorySubsystem* Story = GetStory())
				{
					Story->SetFlag(S->FlagOnDone);
				}
			}
			BeginSection(SectionIndex + 1, false);
		}
	}
}

void ABBBeatFight::DoDodge()
{
	ACharacter* P = GetPlayer();
	APlayerController* PC = GetPC();
	if (!P || !PC)
	{
		return;
	}
	const double Now = Clock();
	DodgePressClock = Now;
	DodgeFromPos = P->GetActorLocation();
	const bool bLateSave = PendingHurtClock > 0.0 && Now <= PendingHurtClock;
	FVector Dir = Flat(P->GetLastMovementInputVector());
	if (Dir.IsNearlyZero())
	{
		Dir = Flat(P->GetVelocity());
	}
	if (Dir.Size() < 0.1f)
	{
		// No direction held: side-step off the opponent's line, away from the side the opponent is on screen,
		// so Leon never dashes back into the camera and the opponent stays in view.
		const FVector ToOpp = Opponent ? Flat(OpponentLocation() - P->GetActorLocation()).GetSafeNormal() : P->GetActorForwardVector();
		const FVector Side = FVector::CrossProduct(FVector::UpVector, ToOpp).GetSafeNormal();
		const float OppOnScreen = FMath::FindDeltaAngleDegrees(PC->GetControlRotation().Yaw, ToOpp.Rotation().Yaw);
		Dir = (OppOnScreen >= 0.f ? -Side : Side) - ToOpp * 0.3f;
		// Heading out of the arena (into a wall): take the other side instead.
		const FVector Out = Flat(P->GetActorLocation() - GetActorLocation());
		const FVector Other = (OppOnScreen >= 0.f ? Side : -Side) - ToOpp * 0.3f;
		const float Reach = 1650.f * 0.22f;
		if ((Out + Dir.GetSafeNormal() * Reach).Size() > ArenaRadius && (Out + Other.GetSafeNormal() * Reach).Size() < (Out + Dir.GetSafeNormal() * Reach).Size())
		{
			Dir = Other;
		}
	}
	DodgeDir = Dir.GetSafeNormal();
	DodgeUntil = Now + 0.22;
	InvulnUntil = FMath::Max(InvulnUntil, Now + 0.34);
	DodgeCooldownUntil = Now + 0.45;
	LungeUntil = -1.0;
	PendingHits.Reset();
	// Directional dodge anims: Leon keeps facing the opponent and steps forward / back / to a side.
	const FVector Facing = Opponent ? Flat(OpponentLocation() - P->GetActorLocation()).GetSafeNormal() : FVector::ZeroVector;
	if (!Facing.IsNearlyZero() && PlayerDodgeFwd && PlayerDodgeBack && PlayerDodgeLeft && PlayerDodgeRight)
	{
		P->SetActorRotation(FRotator(0.f, Facing.Rotation().Yaw, 0.f));
		const FVector Right = FVector::CrossProduct(FVector::UpVector, Facing);
		const float Fwd = FVector::DotProduct(DodgeDir, Facing);
		const float Side = FVector::DotProduct(DodgeDir, Right);
		UAnimationAsset* DodgeAnim = FMath::Abs(Fwd) >= FMath::Abs(Side)
			? (Fwd >= 0.f ? PlayerDodgeFwd.Get() : PlayerDodgeBack.Get())
			: (Side >= 0.f ? PlayerDodgeRight.Get() : PlayerDodgeLeft.Get());
		PlayOnPlayer(DodgeAnim, PlayerDodgeRate, PlayerDodgeStart, Now + 0.36, true);
	}
	else
	{
		P->SetActorRotation(FRotator(0.f, DodgeDir.Rotation().Yaw, 0.f));
		PlayOnPlayer(PlayerDash, 1.9f, 0.05f, Now + 0.36, true);
	}
	PlayerBusyUntil = Now + 0.3;
	LockMove(true);
	PlaySfx(SndDodge, 0.7f);
	if (bLateSave)
	{
		// Pressed a hair after the strike: it is cancelled and counts as a just dodge.
		PendingHurtClock = -1.0;
		if (EncoreLeft == 0)
		{
			JustDodge(true);
		}
	}
}

// ---------------- echo counter ----------------

void ABBBeatFight::JustDodge(bool bLate)
{
	ACharacter* P = GetPlayer();
	if (!P || bCounterQueued)
	{
		return;
	}
	const double Now = Clock();
	EchoStack = FMath::Min(EchoStack + 1, 3);
	CounterStack = EchoStack;
	EchoFlash = 1.f;
	// The dodged strike was on (about) a beat: the answer comes on the next one - call and response.
	CounterClock = BeatToClock(FMath::RoundToDouble(BeatNow()) + 1.0);
	if (CounterClock - Now < 0.28)
	{
		CounterClock += BeatSeconds();
	}
	CounterStartClock = FMath::Max(Now + 0.08, CounterClock - 0.42);
	bCounterQueued = true;
	bCounterStarted = false;
	InvulnUntil = FMath::Max(InvulnUntil, CounterClock + 0.2);

	// The echo: a cyan afterimage where the blow came (Leon's mesh, frozen in the dodge pose).
	if (USkeletalMeshComponent* PM = P->GetMesh())
	{
		ShowEchoGhost(DodgeFromPos + (PM->GetComponentLocation() - P->GetActorLocation()), PM->GetComponentRotation());
	}
	GhostUntil = CounterClock + 0.45;
	bGhostStrikes = false;

	static const TCHAR* Stacks[3] = { TEXT("ECHO ×1   ·   다음 박자에 반격"), TEXT("ECHO ×2   ·   잔상도 함께 반격"), TEXT("ECHO ×3   ·   최대 반격") };
	Center(TEXT("JUST!"), Stacks[FMath::Clamp(CounterStack - 1, 0, 2)], Cyan, false);
	PlaySfx(SndPerfect, 0.55f, 1.3f);
	PlaySfx(SndDodge, 0.5f, 1.4f);
	Flash(Cyan, 0.28f);
	HitLightLevel = FMath::Max(HitLightLevel, 0.6f);
	HitLightColor = Cyan;
	if (Mode == EBBFightMode::Restore)
	{
		SectionPoints += 2.f;
	}
	++JustCount;
	Combo += 1;
	MaxCombo = FMath::Max(MaxCombo, Combo);
	AddScore(400, true);
	AddGauge(0.08f);
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->ShowJudgeOnHUD(EBBBeatJudge::Perfect, Combo, 0.f);
	}
	TutorialProgress(3);
	UE_LOG(LogBBFight, Display, TEXT("FIGHT just dodge%s: echo x%d, counter at %.3f (in %.3f s)"), bLate ? TEXT(" (late)") : TEXT(""), CounterStack, CounterClock, CounterClock - Now);
}

void ABBBeatFight::StartCounterMove()
{
	bCounterStarted = true;
	ACharacter* P = GetPlayer();
	APlayerController* PC = GetPC();
	if (!P || !PC || State != EState::Fight)
	{
		bCounterQueued = false;
		return;
	}
	const double Now = Clock();
	const float Delay = FMath::Max(0.08f, static_cast<float>(CounterClock - Now));
	DodgeUntil = -1.0;
	const FVector OPos = OpponentLocation();
	FVector D = Flat(OPos - P->GetActorLocation());
	if (D.IsNearlyZero())
	{
		D = P->GetActorForwardVector();
	}
	P->SetActorRotation(FRotator(0.f, D.Rotation().Yaw, 0.f));
	const float Stop = 110.f;
	if (D.Size() > Stop)
	{
		LungeTarget = P->GetActorLocation() + D.GetSafeNormal() * (D.Size() - Stop);
		LungeSpeed = FMath::Min((D.Size() - Stop) / Delay, 4500.f);
		LungeUntil = CounterClock;
	}
	UAnimationAsset* Anim = PlayerCounter ? PlayerCounter.Get() : PlayerSkillE.Get();
	const float Hit = PlayerCounter ? PlayerCounterHit : PlayerSkillEHit;
	const float Rate = FMath::Clamp(Hit / Delay, 1.f, 3.f);
	const float Start = FMath::Max(0.f, Hit - Delay * Rate);
	PlayOnPlayer(Anim, Rate, Start, CounterClock + 0.32, true);
	PlayerBusyUntil = CounterClock + 0.18;
	LockMove(true);
	if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
	{
		Move->StopMovementImmediately();
	}

	FPendingHit H;
	H.Time = CounterClock;
	H.Damage = CounterDamage * (1.f + 0.5f * (CounterStack - 1));
	H.Points = 6.f * CounterStack;
	H.Judge = 0;
	H.bSkill = true;
	H.bBig = CounterStack >= 3;
	H.Kind = 4;
	PendingHits.Add(H);

	// The echo answers too: from x2 it goes round to the other side of the opponent and strikes with Leon.
	if (EchoGhost && GhostUntil > Now)
	{
		GhostFrom = EchoGhost->GetComponentLocation();
		const FVector Back = Flat(OPos - LungeTarget).GetSafeNormal();
		GhostTo = CounterStack >= 2 ? FVector(OPos.X, OPos.Y, GhostFrom.Z) + (Back.IsNearlyZero() ? FVector::ForwardVector : Back) * 115.f : GhostFrom;
		bGhostStrikes = true;
		EchoGhost->PlayAnimation(Anim, false);
		EchoGhost->SetPlayRate(Rate);
		EchoGhost->SetPosition(Start, false);
		const FVector Face = Flat(OPos - GhostTo);
		if (!Face.IsNearlyZero())
		{
			// Mixamo meshes face +Y: mesh yaw = facing - 90.
			EchoGhost->SetWorldRotation(FRotator(0.f, Face.Rotation().Yaw - 90.f, 0.f));
		}
	}
}

void ABBBeatFight::ShowEchoGhost(const FVector& Where, const FRotator& MeshRot)
{
	ACharacter* P = GetPlayer();
	USkeletalMeshComponent* PM = P ? P->GetMesh() : nullptr;
	if (!PM || !PM->GetSkeletalMeshAsset())
	{
		return;
	}
	if (!EchoGhost)
	{
		EchoGhost = NewObject<USkeletalMeshComponent>(this, TEXT("EchoGhost"));
		EchoGhost->SetUsingAbsoluteLocation(true);
		EchoGhost->SetUsingAbsoluteRotation(true);
		EchoGhost->SetUsingAbsoluteScale(true);
		EchoGhost->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		EchoGhost->SetCastShadow(false);
		EchoGhost->SetupAttachment(Root);
		EchoGhost->RegisterComponent();
	}
	if (EchoGhost->GetSkeletalMeshAsset() != PM->GetSkeletalMeshAsset())
	{
		EchoGhost->SetSkeletalMeshAsset(PM->GetSkeletalMeshAsset());
	}
	if (!EchoMID && FlashMaterial)
	{
		EchoMID = UMaterialInstanceDynamic::Create(FlashMaterial, this);
	}
	if (EchoMID)
	{
		for (int32 i = 0; i < EchoGhost->GetNumMaterials(); ++i)
		{
			EchoGhost->SetMaterial(i, EchoMID);
		}
		EchoMID->SetVectorParameterValue(TEXT("Color"), Cyan);
		EchoMID->SetScalarParameterValue(TEXT("Alpha"), 0.9f);
	}
	EchoGhost->SetWorldLocationAndRotation(Where, MeshRot);
	EchoGhost->SetWorldScale3D(PM->GetComponentScale());
	// Frozen in the dodge pose.
	if (PlayerDash)
	{
		EchoGhost->PlayAnimation(PlayerDash, false);
		EchoGhost->SetPosition(FMath::Min(0.25f, PlayerDash->GetPlayLength()), false);
		EchoGhost->SetPlayRate(0.f);
	}
	EchoGhost->SetHiddenInGame(false);
	EchoGhost->SetVisibility(true);
}

void ABBBeatFight::TickEchoGhost(float Dt)
{
	EchoFlash = FMath::Max(0.f, EchoFlash - Dt * 1.6f);
	if (!EchoGhost || !EchoGhost->IsVisible())
	{
		return;
	}
	const double Now = Clock();
	if (Now > GhostUntil || State != EState::Fight)
	{
		EchoGhost->SetVisibility(false);
		EchoGhost->SetHiddenInGame(true);
		return;
	}
	if (bGhostStrikes && CounterClock > CounterStartClock)
	{
		const float A = FMath::Clamp(static_cast<float>((Now - CounterStartClock) / (CounterClock - CounterStartClock)), 0.f, 1.f);
		const float E = 1.f - FMath::Square(1.f - A);
		EchoGhost->SetWorldLocation(FMath::Lerp(GhostFrom, GhostTo, E));
	}
	// Glows on the beat, fades after the counter lands.
	const float Fade = Now > CounterClock ? 1.f - FMath::Clamp(static_cast<float>((Now - CounterClock) / 0.45), 0.f, 1.f) : 1.f;
	if (EchoMID)
	{
		EchoMID->SetScalarParameterValue(TEXT("Alpha"), (0.55f + 0.4f * BeatPulse) * Fade);
	}
}

// ---------------- tutorial (v2, 2026-12-05) ----------------

namespace
{
	struct FTutStep
	{
		const TCHAR* Title;
		const TCHAR* Hint;      // one line on the practice card
		const TCHAR* Body;      // explanation card (the robot stands still meanwhile)
		const TCHAR* Keys;
		int32 Goal;
		float ExplainSeconds;
	};
	// (2026-12-07 home) 7 steps. Right-click / Q only work from their own step on (IsTaught). R ENCORE is not taught:
	// it is a hidden skill the player finds (revealed after three BEAT BREAKs in one fight).
	const FTutStep TutSteps[7] = {
		{ TEXT("기본 공격"),
		  TEXT("로봇에게 다가가 좌클릭으로 4번 때리세요"),
		  TEXT("좌클릭 = 기본 공격\n로봇 가까이 다가가 좌클릭으로 4번 때려 보세요.\n맞는 순간 소리와 빛이 터집니다."),
		  TEXT("LMB"), 4, 5.f },
		{ TEXT("박자 공격"),
		  TEXT("'쿵' 소리에 맞춰 좌클릭 — PERFECT · GOOD 6번"),
		  TEXT("음악의 '쿵'(킥 드럼)에 맞춰 좌클릭하면 PERFECT.\n화면 아래 양쪽 표시가 가운데 원에 닿는 순간이 '쿵'입니다.\n지금 들리는 딸깍 소리가 그 박자 — 판정은 PERFECT · GOOD · BAD · MISS.\n박자가 맞을수록 세게 들어가고 점수와 게이지가 많이 오릅니다."),
		  TEXT("LMB"), 6, 8.f },
		{ TEXT("4박 콤보"),
		  TEXT("박자마다 좌클릭 4번 이어서 — 피니시 2번"),
		  TEXT("박자마다 한 번씩 좌클릭을 4번 이어서 누르면\n4번째는 피니시 — 크게 돌려 차서 다음 박자(마디의 첫 박)에 꽂힙니다. 보너스 점수.\nMISS가 나거나 두 박 넘게 쉬면 1타부터 다시 셉니다."),
		  TEXT("LMB LMB LMB LMB"), 2, 7.f },
		{ TEXT("회피 · 에코 반격"),
		  TEXT("빨간 원이 닫히는 박자에 우클릭 — 3번 피하기"),
		  TEXT("이제 우클릭(회피)이 열립니다. 로봇이 공격하기 전에 빨간 원이 줄어들고 북소리가 납니다.\n원이 닫히는 박자에 우클릭 = 회피.\n딱 맞추면 JUST — 잔상이 남고 다음 박자에 자동 반격 킥 (ECHO, 연속 성공 시 최대 ×3)."),
		  TEXT("RMB"), 3, 8.f },
		{ TEXT("BREAK 게이지"),
		  TEXT("공격을 맞혀 오른쪽 아래 BREAK 게이지를 가득 채우세요"),
		  TEXT("맞힐 때마다 오른쪽 아래 BREAK 게이지가 찹니다.\nPERFECT일수록 많이, 피니시 · JUST 회피 · 에코 반격은 보너스.\n게이지를 가득 채워 보세요."),
		  TEXT("LMB"), 1, 6.f },
		{ TEXT("비트 브레이크"),
		  TEXT("Q → 로봇 몸의 원이 안쪽 선에 닿는 박자에 원 안의 키"),
		  TEXT("이제 Q가 열립니다. 게이지가 가득 차면 Q = 비트 브레이크 (특수 공격).\n로봇 몸에 원 4개가 박자마다 차례로 뜹니다. 바깥 원이 줄어들어\n안쪽 선에 닿는 박자에 원 안의 키 (좌클릭 · 우클릭 · Q)를 누르세요.\n4개 모두 PERFECT = FULL BREAK."),
		  TEXT("Q LMB RMB"), 1, 9.f },
		{ TEXT("리허설 마무리"),
		  TEXT("배운 것을 섞어 로봇을 쓰러뜨리세요"),
		  TEXT("로봇이 다시 공격합니다.\n박자 공격 · 4박 콤보 · 회피 · 비트 브레이크를 섞어 쓰러뜨리세요.\n끝나면 공연 평가 (점수 · 랭크)가 나옵니다."),
		  TEXT(""), 0, 6.f },
	};
	constexpr int32 TutLast = 6;
	constexpr int32 TutEncoreStep = -1;   // no R step any more (hidden skill)
}

void ABBBeatFight::TutorialBegin(int32 Stage, bool bExplain)
{
	if (!bTutorial)
	{
		return;
	}
	TutStage = FMath::Clamp(Stage, 0, TutLast);
	TutCount = 0;
	TutDots.Reset();
	TutAge = 0.f;
	TutDoneAge = -1.f;
	TutClickBeat = FMath::FloorToInt(BeatNow());
	TutClicksLeft = 0;
	TutExplainTotal = TutSteps[TutStage].ExplainSeconds;
	TutExplainLeft = TutExplainTotal;
	bInjectConfirm = false;
	bPrevConfirm = true;
	UE_LOG(LogBBFight, Display, TEXT("FIGHT tutorial stage %d: %s (%s)"), TutStage, TutSteps[TutStage].Title, bExplain ? TEXT("explain") : TEXT("resume"));
	if (bExplain)
	{
		TutPhase = 0;
		PlaySfx(SndClick, 0.6f, 1.5f);
	}
	else
	{
		TutorialStartPractice();
	}
}

void ABBBeatFight::TutorialStartPractice()
{
	TutPhase = 1;
	TutAge = 0.f;
	TutExplainLeft = 0.f;
	const FTutStep& S = TutSteps[TutStage];
	if (TutStage == 1)
	{
		// The first bars of the beat practice keep the metronome clicks on.
		TutClickBeat = FMath::FloorToInt(BeatNow());
		TutClicksLeft = 8;
	}
	if (TutStage == 4 && BreakGauge >= 1.f)
	{
		BreakGauge = 0.9f;
	}
	if ((TutStage == 5 || TutStage == TutEncoreStep) && !bBreakActive && BreakGauge < 1.f)
	{
		// The break is taught right away (the gauge was filled in the step before).
		BreakGauge = 1.f;
		BreakFlash = 1.f;
	}
	if (TutStage == TutEncoreStep)
	{
		// Practice: R is charged at once (in a real fight it takes three breaks).
		BreakCharges = UltimateBreaksNeeded;
	}
	if (TutorialRobotAttacks())
	{
		OppStanceUntilBeat = FMath::CeilToDouble(BeatNow()) + 2.0;
	}
	if (TutStage == TutLast)
	{
		Center(TEXT("FINISH"), TEXT("로봇을 쓰러뜨리세요"), Cyan, true);
		Flash(Blue, 0.3f);
	}
	else
	{
		Center(TEXT("START"), S.Hint, Cyan, false);
	}
	PlaySfx(SndBreak, 0.45f, 1.2f);
	UE_LOG(LogBBFight, Display, TEXT("FIGHT tutorial stage %d practice"), TutStage);
}

bool ABBBeatFight::TutorialRobotAttacks() const
{
	return !bTutorial || (TutPhase == 1 && (TutStage == 3 || TutStage == TutLast));
}

void ABBBeatFight::TutorialProgress(int32 Stage, int32 Add, int32 Dot)
{
	if (!bTutorial || TutStage != Stage || TutPhase != 1 || TutDoneAge >= 0.f || State != EState::Fight)
	{
		return;
	}
	TutCount += Add;
	if (Dot >= 0)
	{
		TutDots.Add(Dot);
		if (TutDots.Num() > 12)
		{
			TutDots.RemoveAt(0);
		}
	}
	// The control monitor reacts once during the attack practice (흐름 5: 동작 신호 일치).
	if (Stage == 0 && !bTutEchoLinesPlayed && TutCount >= TutorialEchoHit && TutorialEchoLines.Num() > 0)
	{
		bTutEchoLinesPlayed = true;
		if (UBBStorySubsystem* Story = GetStory())
		{
			Story->PlayLines(TutorialEchoLines, false, TArray<FName>(), FString());
		}
	}
	const int32 Goal = TutSteps[TutStage].Goal;
	if (Goal > 0 && TutCount >= Goal)
	{
		TutDoneAge = 0.f;
		PlaySfx(SndPerfect, 0.45f, 1.5f);
		Center(TEXT("CLEAR"), TutSteps[TutStage].Title, FLinearColor(0.55f, 1.f, 0.6f, 1.f), false);
	}
}

void ABBBeatFight::TutorialTick(float Dt)
{
	if (!bTutorial || TutStage < 0)
	{
		return;
	}
	TutAge += Dt;
	if (SyncScreen)
	{
		// Match meter and record fragments follow the lesson: the attack practice brings the first voice fragment
		// (TutorialEchoHit hits), every later step lines up one more fragment.
		const EBBSyncMode M = SyncScreen->GetMode();
		if (State == EState::Won || State == EState::Done)
		{
			SyncScreen->SetMatch(1.f, 7);
		}
		else if (M != EBBSyncMode::Playback && M != EBBSyncMode::Transfer && M != EBBSyncMode::Restored)
		{
			if (M != EBBSyncMode::Sync)
			{
				SyncScreen->SetMode(EBBSyncMode::Sync);
			}
			const bool bStepDone = TutPhase == 1 && TutDoneAge >= 0.f;
			float Match;
			if (TutStage == 0)
			{
				Match = 0.12f + 0.48f * FMath::Clamp(static_cast<float>(TutCount) / FMath::Max(TutorialEchoHit, 1), 0.f, 1.f);
			}
			else
			{
				Match = 0.6f + 0.38f * (TutStage + (bStepDone ? 1 : 0)) / static_cast<float>(TutLast + 1);
			}
			SyncScreen->SetMatch(Match, FMath::Min(7, TutStage + (bStepDone ? 1 : 0)));
		}
	}
	if (UBBStorySubsystem* Story = GetStory())
	{
		// The beat guide appears with the beat practice (흐름 5: 이후 화면 아래에 박자 표시가 나타나고).
		Story->SetBeatGuideVisible(TutStage >= 1 || State != EState::Fight);
	}
	if (State != EState::Fight)
	{
		return;
	}

	// Metronome: clicks on the beat while the beat practice is explained and in its first bars.
	if (TutStage == 1 && (TutPhase == 0 || TutClicksLeft > 0))
	{
		const int32 B = FMath::FloorToInt(BeatNow());
		if (B != TutClickBeat)
		{
			TutClickBeat = B;
			PlaySfx(SndClick, 0.75f, (B % 4 + 4) % 4 == 0 ? 1.3f : 1.f);
			if (TutPhase == 1)
			{
				--TutClicksLeft;
			}
		}
	}

	if (TutPhase == 0)
	{
		// Explanation: counts down; Enter (or PressConfirm) starts the practice right away.
		TutExplainLeft -= Dt;
		APlayerController* PC = GetPC();
		const bool bEnter = PC && PC->IsInputKeyDown(EKeys::Enter);
		const bool bSkip = ((bEnter && !bPrevConfirm) || bInjectConfirm) && TutAge > 0.5f;
		bPrevConfirm = bEnter;
		bInjectConfirm = false;
		if (TutExplainLeft <= 0.f || bSkip)
		{
			TutorialStartPractice();
		}
		return;
	}

	// R practice missed (the Q or the R was not hit): a full gauge and a charged R again, a moment after the break.
	if (TutStage == TutEncoreStep && TutPhase == 1 && TutDoneAge < 0.f && !bBreakActive && BreakEndClock < 0.0 && BreakGauge < 1.f && !bEncoreActive)
	{
		BreakGauge = 1.f;
		BreakFlash = 1.f;
		BreakCharges = UltimateBreaksNeeded;
		Center(TEXT("한 번 더"), TEXT("Q → 마지막 Q를 맞히면 큰 R 원 → 닫히는 박자에 R"), FLinearColor(1.f, 0.35f, 0.3f, 1.f), false);
	}
	if (TutDoneAge >= 0.f)
	{
		TutDoneAge += Dt;
		if (TutDoneAge > 1.4f && TutStage < TutLast && !bBreakActive && !bCounterQueued && !bEncoreActive)
		{
			TutorialBegin(TutStage + 1, true);
		}
	}
}

float ABBBeatFight::GetTimeToNextStrike() const
{
	const double Beat = BeatNow();
	for (const FPlannedMove& M : Moves)
	{
		for (int32 i = 0; i < M.StrikeBeats.Num(); ++i)
		{
			if (!M.StrikeDone[i] && M.StrikeBeats[i] >= Beat)
			{
				return static_cast<float>((M.StrikeBeats[i] - Beat) * BeatSeconds());
			}
		}
	}
	return -1.f;
}

bool ABBBeatFight::GetTutorialCard(FTutorialCard& Out) const
{
	if (!bTutorial || TutStage < 0 || State == EState::Idle || State == EState::Done || State == EState::Won)
	{
		return false;
	}
	const FTutStep& S = TutSteps[FMath::Clamp(TutStage, 0, TutLast)];
	Out.Step = TutStage < TutLast ? FString::Printf(TEXT("REHEARSAL  %d / %d"), TutStage + 1, TutLast) : FString(TEXT("REHEARSAL  FINAL"));
	Out.Title = S.Title;
	Out.Hint = S.Hint;
	Out.Body = S.Body;
	FString(S.Keys).ParseIntoArray(Out.Keys, TEXT(" "));
	Out.Count = TutCount;
	Out.Goal = S.Goal;
	Out.Dots = TutDots;
	Out.DoneAge = TutDoneAge;
	Out.Age = TutAge;
	Out.bExplain = TutPhase == 0 && State == EState::Fight;
	Out.ExplainFrac = TutExplainTotal > 0.f ? FMath::Clamp(1.f - TutExplainLeft / TutExplainTotal, 0.f, 1.f) : 1.f;
	Out.bGaugeStep = TutStage == 4;
	if (Out.bGaugeStep)
	{
		Out.Count = FMath::FloorToInt(FMath::Min(BreakGauge, 1.f) * 100.f);
		Out.Goal = 100;
	}
	return true;
}

// ---------------- BREAK gauge / BEAT BREAK (2026-12-05) ----------------

void ABBBeatFight::AddGauge(float Amount)
{
	if (bBreakActive || Amount <= 0.f || State != EState::Fight)
	{
		return;
	}
	float Cap = 1.f;
	if (bTutorial && TutStage >= 0)
	{
		// The tutorial keeps the gauge for its own step: it can not fill before the gauge step's practice.
		if (TutStage < 4)
		{
			Cap = 0.6f;
		}
		else if (TutStage == 4)
		{
			Cap = TutPhase == 1 ? 1.f : 0.9f;
			Amount *= TutPhase == 1 ? 1.6f : 1.f;
		}
	}
	const bool bWasFull = BreakGauge >= 1.f;
	BreakGauge = FMath::Min(Cap, FMath::Max(BreakGauge, BreakGauge + Amount));
	if (!bWasFull && BreakGauge >= 1.f)
	{
		BreakFlash = 1.f;
		PlaySfx(SndPerfect, 0.6f, 0.8f);
		Center(TEXT("BREAK READY"), TEXT("Q  —  비트 브레이크"), FLinearColor(1.f, 0.8f, 0.3f, 1.f), false);
		TutorialProgress(4);
	}
}

FVector ABBBeatFight::BreakNoteWorld(int32 Bone) const
{
	// A spot on the opponent's body (bone if the skeleton has it), pulled a little towards Leon so the ring sits in front.
	static const TCHAR* Names[4][3] = {
		{ TEXT("head"), TEXT("Head"), TEXT("neck_01") },
		{ TEXT("spine_03"), TEXT("Spine2"), TEXT("spine_05") },
		{ TEXT("hand_r"), TEXT("RightHand"), TEXT("lowerarm_r") },
		{ TEXT("foot_r"), TEXT("RightFoot"), TEXT("calf_r") },
	};
	const int32 B = FMath::Clamp(Bone, 0, 3);
	FVector ToLeon = FVector::ForwardVector;
	if (const ACharacter* P = GetPlayer())
	{
		ToLeon = Flat(P->GetActorLocation() - OpponentLocation()).GetSafeNormal();
	}
	if (Opponent)
	{
		if (const USkeletalMeshComponent* M = Opponent->FindComponentByClass<USkeletalMeshComponent>())
		{
			for (const TCHAR* N : Names[B])
			{
				if (M->DoesSocketExist(FName(N)))
				{
					return M->GetSocketLocation(FName(N)) + ToLeon * 30.f;
				}
			}
		}
	}
	const FVector Side = FVector::CrossProduct(FVector::UpVector, ToLeon);
	static const float Z[4] = { 170.f, 125.f, 105.f, 20.f };
	static const float S[4] = { 0.f, 0.f, -45.f, -20.f };
	return OpponentLocation() + FVector(0.f, 0.f, Z[B]) + Side * S[B] + ToLeon * 40.f;
}

void ABBBeatFight::StartBreak()
{
	ACharacter* P = GetPlayer();
	if (bBreakActive || !P || State != EState::Fight)
	{
		return;
	}
	const double Now = Clock();
	bBreakActive = true;
	bBreakFinishShown = false;
	BreakEndClock = -1.0;
	BreakGauge = 0.f;
	BreakFlash = 1.f;
	ChainStep = 0;

	// Four notes, one per beat, starting two beats from now (time to read the first ring).
	BreakStartBeat = FMath::CeilToDouble(BeatNow() + 0.15);
	static const TCHAR* Keys[4] = { TEXT("LMB"), TEXT("RMB"), TEXT("LMB"), TEXT("Q") };
	BreakNotes.Reset();
	for (int32 i = 0; i < 4; ++i)
	{
		FBreakNote N;
		N.Beat = BreakStartBeat + 2.0 + i;
		N.Bone = i;
		N.Key = Keys[i];
		BreakNotes.Add(N);
	}
	// R unlocked: a fifth note, R, two beats after the Q (shown only once the Q has landed).
	if (IsUltimateUnlocked())
	{
		FBreakNote N;
		N.Beat = BreakNotes.Last().Beat + 2.0;
		N.Bone = 1;
		N.Key = TEXT("R");
		BreakNotes.Add(N);
	}
	bEncoreActive = false;
	EncoreClocks.Reset();

	// The opponent is stunned: no moves, slowed down. Leon dashes in and is untouchable.
	Moves.Reset();
	SetDangerBeats();
	PendingHits.Reset();
	PendingHurtClock = -1.0;
	bCounterQueued = false;
	HideRing(TelegraphRing);
	HideRing(ZoneDisc);
	InvulnUntil = FMath::Max(InvulnUntil, BeatToClock(BreakNotes.Last().Beat + 1.5));
	if (Opponent)
	{
		Opponent->CustomTimeDilation = 0.2f;
		const FVector D = Flat(OpponentLocation() - P->GetActorLocation());
		P->SetActorRotation(FRotator(0.f, D.Rotation().Yaw, 0.f));
		if (D.Size() > 150.f)
		{
			LungeTarget = P->GetActorLocation() + D.GetSafeNormal() * (D.Size() - 150.f);
			LungeSpeed = FMath::Min((D.Size() - 150.f) / 0.22f, 3200.f);
			LungeUntil = Now + 0.22;
		}
	}
	PlayOnPlayer(PlayerSkillQ ? PlayerSkillQ.Get() : PlayerDash.Get(), 1.3f, 0.f, Now + 0.6, true);
	PlayerBusyUntil = -1.0;
	LockMove(true);
	if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
	{
		Move->StopMovementImmediately();
	}
	const FLinearColor Gold(1.f, 0.8f, 0.3f, 1.f);
	Center(TEXT("BEAT BREAK"), TEXT("원이 안쪽 선에 닿는 박자에 원 안의 키"), Gold, false);
	Flash(Gold, 0.5f);
	PlaySfx(SndBreak, 0.9f, 1.1f);
	PlaySfx(SndEncore, 0.7f, 1.f);
	HitLightLevel = 1.f;
	HitLightColor = Gold;
	OppFlash = 1.f;
	OppFlashColor = Gold;
	UE_LOG(LogBBFight, Display, TEXT("FIGHT beat break: notes on beats %.0f..%.0f"), BreakNotes[0].Beat, BreakNotes.Last().Beat);
}

void ABBBeatFight::JudgeBreakNote(int32 Index, const FString& Key)
{
	if (!BreakNotes.IsValidIndex(Index) || BreakNotes[Index].Judge >= 0)
	{
		return;
	}
	FBreakNote& N = BreakNotes[Index];
	const double Now = Clock();
	const float Offset = static_cast<float>(Now - BeatToClock(N.Beat));
	const bool bRightKey = Key == N.Key;
	const int32 Judge = bRightKey ? JudgeOf(Offset) : 3;
	N.Judge = Judge;
	N.JudgeClock = Now;
	CountJudge(Judge);
	Combo = Judge <= 1 ? Combo + 1 : 0;
	MaxCombo = FMath::Max(MaxCombo, Combo);
	static const int32 Pts[4] = { 600, 400, 200, 0 };
	AddScore(Pts[Judge], false);
	if (UBBStorySubsystem* Story = GetStory())
	{
		static const EBBBeatJudge Map[4] = { EBBBeatJudge::Perfect, EBBBeatJudge::Good, EBBBeatJudge::Bad, EBBBeatJudge::Miss };
		Story->ShowJudgeOnHUD(Map[Judge], Combo, Offset);
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT break note %d key %s (want %s) offset %+.3f judge %d"), Index, Key.IsEmpty() ? TEXT("-") : *Key, *N.Key, Offset, Judge);

	ACharacter* P = GetPlayer();
	const bool bHasR = BreakNotes.Num() > 4 && BreakNotes.Last().Key == TEXT("R");
	if (Judge >= 3 || !P)
	{
		PlaySfx(SndHitSoft, 0.3f, 0.7f);
		// A missed Q: no ENCORE this time (the R note goes away unseen).
		if (N.Key == TEXT("Q") && bHasR && Index == BreakNotes.Num() - 2)
		{
			BreakNotes.RemoveAt(BreakNotes.Num() - 1);
		}
		return;
	}
	if (N.Key == TEXT("R"))
	{
		StartEncore(N.Beat);
		return;
	}
	// The blow lands at once on the ringed body part.
	static const float Mults[3] = { 1.5f, 1.2f, 1.f };
	const bool bLast = N.Key == TEXT("Q");
	if (bLast && bHasR)
	{
		// (2026-12-08) No sentence: the big pulsing R ring in the middle is the cue (rhythm-game style).
		PlaySfx(SndEncore, 0.8f, 0.9f);
	}
	const float Damage = (bLast ? 30.f : 18.f) * Mults[Judge];
	if (Mode == EBBFightMode::Damage)
	{
		OppHP = FMath::Max(0.f, OppHP - Damage);
		if (bTutorial && TutStage < TutLast)
		{
			OppHP = OpponentHealth;
		}
	}
	else
	{
		SectionPoints += static_cast<float>(4 - Judge);
	}
	UAnimationAsset* Anim = nullptr;
	float Hit = 0.5f;
	if (bLast && (PlayerFinisher || PlayerSkillE))
	{
		Anim = PlayerFinisher ? PlayerFinisher.Get() : PlayerSkillE.Get();
		Hit = PlayerFinisher ? PlayerFinisherHit : PlayerSkillEHit;
	}
	else if (PlayerCombo.Num() > 0)
	{
		const int32 I = Index % PlayerCombo.Num();
		Anim = PlayerCombo[I];
		Hit = PlayerComboHit.IsValidIndex(I) ? PlayerComboHit[I] : 0.5f;
	}
	if (Anim)
	{
		PlayOnPlayer(Anim, 1.6f, FMath::Max(0.f, Hit - 0.06f), Now + 0.4, true);
	}
	const FVector Where = BreakNoteWorld(N.Bone);
	const FLinearColor Col = Judge == 0 ? FLinearColor(1.f, 0.8f, 0.3f, 1.f) : FLinearColor::White;
	SpawnSpark(Where, Col);
	PlaySfx(PickPunch(true), 0.85f + (Judge == 0 ? 0.15f : 0.f), bLast ? 0.85f : 1.f + 0.04f * Index);
	PlaySfx(SndHit, 0.35f, bLast ? 0.85f : 1.f + 0.06f * Index);
	if (Judge == 0)
	{
		PlaySfx(SndPerfect, 0.5f, 1.f + 0.1f * Index);
	}
	OppFlash = 1.f;
	OppFlashColor = Col;
	HitLightLevel = 1.f;
	HitLightColor = Col;
	Flash(Col, bLast ? 0.35f : 0.15f);
	if (APlayerController* PC = GetPC())
	{
		if (ShakeHit)
		{
			PC->ClientStartCameraShake(ShakeHit, bLast ? 1.2f : 0.7f);
		}
	}
	P->CustomTimeDilation = 0.03f;
	if (Opponent)
	{
		Opponent->CustomTimeDilation = 0.03f;
	}
	SpeedUntil = bLast ? 0.1f : 0.06f;
}

void ABBBeatFight::TickBreak(float Dt)
{
	const double Now = Clock();
	if (!bBreakActive)
	{
		if (BreakEndClock > 0.0 && Now - BreakEndClock > 1.0)
		{
			BreakEndClock = -1.0;
			BreakNotes.Reset();
		}
		return;
	}
	if (State != EState::Fight)
	{
		return;
	}
	// A note nobody pressed for is a MISS once its beat is gone.
	for (int32 i = 0; i < BreakNotes.Num(); ++i)
	{
		// (2026-12-13 safety) A note more than 12 beats away can only be left over from a beat clock jump: let it go as a MISS
		// so the break always ends.
		const double Due = BeatToClock(BreakNotes[i].Beat);
		if (BreakNotes[i].Judge < 0 && (Now > Due + 0.2 || Due - Now > BeatSeconds() * 12.0))
		{
			JudgeBreakNote(i, FString());
		}
	}
	// Leon keeps facing the stunned opponent.
	if (ACharacter* P = GetPlayer())
	{
		const FVector D = Flat(OpponentLocation() - P->GetActorLocation());
		if (!D.IsNearlyZero())
		{
			P->SetActorRotation(FRotator(0.f, D.Rotation().Yaw, 0.f));
		}
	}
	// (An ENCORE keeps the break - and the stunned opponent - going until its last blow.)
	if (BreakNotes.Num() > 0 && BreakNotes.Last().Judge >= 0 && Now > BreakNotes.Last().JudgeClock + 0.35
		&& !(bEncoreActive && Now < EncoreEndClock))
	{
		EndBreak();
	}
	(void)Dt;
}

void ABBBeatFight::EndBreak()
{
	if (!bBreakActive)
	{
		return;
	}
	bBreakActive = false;
	const double Now = Clock();
	BreakEndClock = Now;
	if (Opponent)
	{
		Opponent->CustomTimeDilation = 1.f;
	}
	LockMove(false);
	PlayerBusyUntil = -1.0;
	if (State != EState::Fight)
	{
		return;
	}
	int32 Perfects = 0;
	int32 Hits = 0;
	for (const FBreakNote& N : BreakNotes)
	{
		Perfects += N.Judge == 0 ? 1 : 0;
		Hits += N.Judge >= 0 && N.Judge <= 2 ? 1 : 0;
	}
	const FLinearColor Gold(1.f, 0.8f, 0.3f, 1.f);
	const bool bHadEncore = bEncoreActive;
	bEncoreActive = false;
	EndEncoreCamera(false);
	if (bHadEncore)
	{
		// The ENCORE already had its banner; just the score for a clean break.
		if (Perfects == BreakNotes.Num())
		{
			AddScore(1500, false);
		}
	}
	else if (Perfects == BreakNotes.Num() && Perfects > 0)
	{
		AddScore(1500, false);
		if (Mode == EBBFightMode::Damage)
		{
			OppHP = FMath::Max(0.f, OppHP - 40.f);
			if (bTutorial && TutStage < TutLast)
			{
				OppHP = OpponentHealth;
			}
		}
		Center(TEXT("FULL BREAK!"), FString::Printf(TEXT("%d / %d PERFECT   +1500"), Perfects, BreakNotes.Num()), Gold, true);
		Flash(FLinearColor::White, 0.6f);
		PlaySfx(SndBreak, 1.f, 1.25f);
		PlayerWaveStart = Now;
		PlayerWaveCenter = GetPlayer() ? GetPlayer()->GetActorLocation() : GetActorLocation();
		PlayerWaveMax = 1200.f;
	}
	else
	{
		Center(Hits > 0 ? TEXT("BREAK") : TEXT("BREAK 실패"), FString::Printf(TEXT("PERFECT %d / %d"), Perfects, BreakNotes.Num()), Hits > 0 ? Gold : FLinearColor(0.6f, 0.65f, 0.75f, 1.f), false);
	}
	if (Hits > 0 && !bHadEncore)
	{
		CountBreakForUltimate();   // (its ready banner wins over the break banner; a break that used R does not count)
	}
	InvulnUntil = FMath::Max(InvulnUntil, Now + 0.4);
	UE_LOG(LogBBFight, Display, TEXT("FIGHT beat break end: %d perfect, %d hits"), Perfects, Hits);
	TutorialProgress(5);

	// Back to the fight: the opponent catches its breath for two beats.
	OppStanceUntilBeat = FMath::CeilToDouble(BeatNow()) + 2.0;
	if (Mode == EBBFightMode::Damage)
	{
		const FBBFightSection* S = GetSection();
		const float Frac = OppHP / FMath::Max(OpponentHealth, 1.f);
		if (OppHP <= 0.f)
		{
			Win();
			return;
		}
		if (S && SectionIndex + 1 < Sections.Num() && Frac <= S->EndHealthFraction)
		{
			if (!S->FlagOnDone.IsNone())
			{
				if (UBBStorySubsystem* Story = GetStory())
				{
					Story->SetFlag(S->FlagOnDone);
				}
			}
			BeginSection(SectionIndex + 1, false);
			return;
		}
	}
	if (Moves.Num() == 0 && (!bTutorial || TutorialRobotAttacks()))
	{
		PlanNextMove(OppStanceUntilBeat);
	}
}

// ---------------- R ENCORE (2026-12-07) ----------------

// (2026-12-07 home) The R charge belongs to one fight: 3 breaks in this fight -> R ready -> using R spends it.
int32 ABBBeatFight::GetBreaksUsed() const
{
	return FMath::Clamp(BreakCharges, 0, UltimateBreaksNeeded);
}

bool ABBBeatFight::IsUltimateUnlocked() const
{
	return BreakCharges >= UltimateBreaksNeeded && IsTaught(2);
}

void ABBBeatFight::SetUltimateUnlocked(bool bUnlocked)
{
	BreakCharges = bUnlocked ? UltimateBreaksNeeded : 0;
}

void ABBBeatFight::CountBreakForUltimate()
{
	if (BreakCharges >= UltimateBreaksNeeded || !IsTaught(2))
	{
		return;
	}
	++BreakCharges;
	if (BreakCharges >= UltimateBreaksNeeded)
	{
		// The reveal of the hidden skill. (2026-12-08) No sentences: the HUD stamps a big glowing R key in the middle
		// (GetUltRevealAge), which then flies to its slot bottom-right - like an unlocked skill in a rhythm game.
		// (2026-12-08 v2) No screen flash and a softer sting: the reveal sits at the R slot so the beat is not lost.
		UltRevealAt = Clock();
		PlaySfx(SndEncore, 0.55f, 1.1f);
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT beat break counted for R: %d / %d"), BreakCharges, UltimateBreaksNeeded);
}

void ABBBeatFight::StartEncore(double RBeat)
{
	ACharacter* P = GetPlayer();
	if (!P || !PlayerEncore || PlayerEncoreHits.Num() == 0)
	{
		return;
	}
	const double Now = Clock();
	const int32 Count = PlayerEncoreHits.Num();
	EncoreClocks.Reset();
	for (int32 k = 0; k < Count; ++k)
	{
		const float B = EncoreBeats.IsValidIndex(k) ? EncoreBeats[k] : static_cast<float>(k + 1);
		EncoreClocks.Add(BeatToClock(RBeat + B));
	}
	bEncoreActive = true;
	EncoreSeg = 0;
	BreakCharges = 0;   // R spent: three more breaks in this fight for the next one
	TutorialProgress(6);
	EncoreEndClock = EncoreClocks.Last() + 0.45;
	InvulnUntil = FMath::Max(InvulnUntil, EncoreEndClock + 0.6);

	// The anim starts now so that its first contact meets the first blow's beat.
	const float Lead = FMath::Max(0.05f, static_cast<float>(EncoreClocks[0] - Now));
	const float H0 = PlayerEncoreHits[0];
	const float Rate = H0 >= Lead ? 1.f : FMath::Max(0.3f, H0 / Lead);
	PlayOnPlayer(PlayerEncore, Rate, FMath::Max(0.f, H0 - Lead * Rate), EncoreEndClock, true);
	PlayerBusyUntil = -1.0;

	for (int32 k = 0; k < Count; ++k)
	{
		const bool bFinal = k == Count - 1;
		FPendingHit H;
		H.Time = EncoreClocks[k];
		H.Damage = bFinal ? EncoreFinalDamage : EncoreHitDamage;
		H.Points = bFinal ? 8.f : 3.f;
		H.Judge = 0;
		H.bSkill = true;
		H.bBig = bFinal;
		H.Kind = 3;
		PendingHits.Add(H);
	}
	const FLinearColor Red(1.f, 0.35f, 0.3f, 1.f);
	Center(TEXT("ENCORE"), TEXT("궁극기  —  모든 타격이 박자 위로"), Red, true);
	Flash(Red, 0.75f);
	PlaySfx(SndEncore, 1.f, 1.f);
	PlaySfx(SndBreak, 1.f, 0.8f);
	HitLightLevel = 1.f;
	HitLightColor = Red;
	if (APlayerController* PC = GetPC())
	{
		if (ShakeHit)
		{
			PC->ClientStartCameraShake(ShakeHit, 1.4f);
		}
	}
	// The opponent freezes for a moment (Leon's anim keeps its beat sync), the camera drops low beside the pair.
	if (Opponent)
	{
		Opponent->CustomTimeDilation = 0.03f;
	}
	SpeedUntil = FMath::Min(0.14f, FMath::Max(0.f, Lead - 0.05f));
	PlayerWaveStart = Now;
	PlayerWaveCenter = P->GetActorLocation();
	PlayerWaveMax = 1600.f;
	StartEncoreCamera();
	UE_LOG(LogBBFight, Display, TEXT("FIGHT ENCORE: %d blows, first in %.3f s, last at +%.3f s"), Count, Lead, EncoreClocks.Last() - Now);
}

void ABBBeatFight::TickEncore()
{
	if (!bEncoreActive)
	{
		return;
	}
	ACharacter* P = GetPlayer();
	const double Now = Clock();
	while (EncoreSeg < EncoreClocks.Num() && Now >= EncoreClocks[EncoreSeg])
	{
		// On each blow: snap the anim to that blow's contact frame and pace it to reach the next one on its beat.
		const int32 k = EncoreSeg++;
		if (P && P->GetMesh() && PlayerEncoreHits.IsValidIndex(k))
		{
			USkeletalMeshComponent* Mesh = P->GetMesh();
			Mesh->SetPosition(PlayerEncoreHits[k], false);
			if (EncoreClocks.IsValidIndex(k + 1) && PlayerEncoreHits.IsValidIndex(k + 1))
			{
				const double Span = FMath::Max(0.05, EncoreClocks[k + 1] - EncoreClocks[k]);
				Mesh->SetPlayRate(FMath::Clamp(static_cast<float>((PlayerEncoreHits[k + 1] - PlayerEncoreHits[k]) / Span), 0.2f, 3.f));
			}
			else
			{
				Mesh->SetPlayRate(1.f);
			}
		}
	}
	if (Now >= EncoreEndClock && EncoreSeg >= EncoreClocks.Num())
	{
		// The break ends right after (TickBreak waits for this).
		EncoreEndClock = -1.0;
		EndEncoreCamera(false);
	}
}

void ABBBeatFight::StartEncoreCamera()
{
	APlayerController* PC = GetPC();
	ACharacter* P = GetPlayer();
	if (!PC || !P || !Opponent || !GetWorld())
	{
		return;
	}
	EndEncoreCamera(true);
	const FVector PL = P->GetActorLocation();
	const FVector OL = OpponentLocation();
	EncoreCamFwd = Flat(OL - PL).GetSafeNormal();
	if (EncoreCamFwd.IsNearlyZero())
	{
		EncoreCamFwd = P->GetActorForwardVector();
	}
	EncoreCamPivot = FVector((PL.X + OL.X) * 0.5f, (PL.Y + OL.Y) * 0.5f, PL.Z);
	const FVector Side = FVector::CrossProduct(FVector::UpVector, EncoreCamFwd).GetSafeNormal();
	const FVector ViewLoc = PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : PL - EncoreCamFwd * 300.f;
	EncoreCamSide = FVector::DotProduct(ViewLoc - EncoreCamPivot, Side) >= 0.f ? 1.f : -1.f;
	// Take the other side if a wall / prop is in the way.
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BBEncoreCam), true, P);
	Q.AddIgnoredActor(Opponent);
	FCollisionObjectQueryParams Obj;
	Obj.AddObjectTypesToQuery(ECC_WorldStatic);
	Obj.AddObjectTypesToQuery(ECC_WorldDynamic);
	auto At = [&](float S) { return EncoreCamPivot + Side * S * 300.f - EncoreCamFwd * 70.f + FVector(0.f, 0.f, -35.f); };
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByObjectType(Hit, EncoreCamPivot, At(EncoreCamSide), Obj, Q))
	{
		FHitResult Other;
		if (!GetWorld()->LineTraceSingleByObjectType(Other, EncoreCamPivot, At(-EncoreCamSide), Obj, Q))
		{
			EncoreCamSide = -EncoreCamSide;
		}
	}
	FActorSpawnParameters SP;
	SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	const FVector Loc = At(EncoreCamSide);
	EncoreCam = GetWorld()->SpawnActor<ACameraActor>(Loc, (EncoreCamPivot + FVector(0.f, 0.f, 25.f) - Loc).Rotation(), SP);
	if (EncoreCam)
	{
		EncoreCam->GetCameraComponent()->SetFieldOfView(52.f);
		EncoreCam->GetCameraComponent()->bConstrainAspectRatio = false;
		PC->SetViewTargetWithBlend(EncoreCam, 0.16f, VTBlend_EaseOut, 2.f);
		EncoreCamStart = Clock();
		EncoreCamKillAt = -1.0;
		EncoreFovKick = 0.f;
	}
}

void ABBBeatFight::TickEncoreCamera(float Dt)
{
	// Knockback of the last ENCORE blow (after its freeze).
	if (KnockStart > 0.0 && Opponent)
	{
		const float T = static_cast<float>((Clock() - KnockStart) / 0.28);
		if (T >= 0.f)
		{
			const float A = 1.f - FMath::Square(1.f - FMath::Clamp(T, 0.f, 1.f));
			Opponent->SetActorLocation(FMath::Lerp(KnockFrom, KnockTo, A), false, nullptr, ETeleportType::TeleportPhysics);
			if (T >= 1.f)
			{
				KnockStart = -1.0;
			}
		}
	}
	if (!EncoreCam)
	{
		return;
	}
	if (EncoreCamKillAt > 0.0)
	{
		if (Clock() >= EncoreCamKillAt)
		{
			EndEncoreCamera(true);
		}
		return;
	}
	// A slow orbit (35 deg over the ENCORE) that also creeps in, with an FOV punch on every blow.
	const double Span = EncoreClocks.Num() > 0 ? FMath::Max(0.5, EncoreClocks.Last() - EncoreCamStart + 0.4) : 2.0;
	const float U = FMath::Clamp(static_cast<float>((Clock() - EncoreCamStart) / Span), 0.f, 1.f);
	const float E = U * U * (3.f - 2.f * U);
	const FVector Side = FVector::CrossProduct(FVector::UpVector, EncoreCamFwd).GetSafeNormal();
	const float Ang = FMath::DegreesToRadians(-EncoreCamSide * 35.f * E);
	const FVector Base = Side * EncoreCamSide * 300.f - EncoreCamFwd * 70.f;
	const FVector Rot(Base.X * FMath::Cos(Ang) - Base.Y * FMath::Sin(Ang), Base.X * FMath::Sin(Ang) + Base.Y * FMath::Cos(Ang), 0.f);
	const FVector Loc = EncoreCamPivot + Rot * FMath::Lerp(1.f, 0.78f, E) + FVector(0.f, 0.f, -35.f + 20.f * E);
	EncoreCam->SetActorLocationAndRotation(Loc, (EncoreCamPivot + FVector(0.f, 0.f, 25.f) - Loc).Rotation());
	EncoreFovKick = FMath::Max(0.f, EncoreFovKick - Dt * 9.f);
	EncoreCam->GetCameraComponent()->SetFieldOfView(52.f - 7.f * FMath::Min(EncoreFovKick, 1.6f));
}

void ABBBeatFight::EndEncoreCamera(bool bInstant)
{
	if (!EncoreCam)
	{
		return;
	}
	APlayerController* PC = GetPC();
	ACharacter* P = GetPlayer();
	if (!bInstant)
	{
		if (PC && P && PC->GetViewTarget() == EncoreCam)
		{
			PC->SetViewTargetWithBlend(P, 0.45f, VTBlend_EaseInOut, 2.f);
		}
		EncoreCamKillAt = Clock() + 0.6;   // keep it alive for the blend
		return;
	}
	if (PC && P && PC->GetViewTarget() == EncoreCam)
	{
		PC->SetViewTargetWithBlend(P, 0.f);
	}
	EncoreCam->Destroy();
	EncoreCam = nullptr;
	EncoreCamKillAt = -1.0;
}

void ABBBeatFight::StartTakedown()
{
	ACharacter* P = GetPlayer();
	USkeletalMeshComponent* KM = Opponent ? Opponent->FindComponentByClass<USkeletalMeshComponent>() : nullptr;
	if (!P || !P->GetMesh() || !KM)
	{
		return;
	}
	bTakedown = true;
	USkeletalMeshComponent* LM = P->GetMesh();
	// Undo Leon's hip-lock offset first (the pair is authored from the meshes' own origins).
	{
		const FVector Rel = LM->GetRelativeLocation();
		LM->SetRelativeLocation(FVector(Rel.X - PlayerHipsOffset.X, Rel.Y - PlayerHipsOffset.Y, Rel.Z));
		PlayerHipsOffset = FVector::ZeroVector;
	}
	// The pair travels ~3 m along Kane's facing (Kane's hips move 2.9 m forward): turn Kane toward the arena centre
	// first, or the two bodies end up inside a wall / the set dressing (2026-12-11: they went into the west wall).
	{
		const FVector ToCentre = Flat(GetActorLocation() - Opponent->GetActorLocation());
		if (ToCentre.Size() > 50.f)
		{
			const float MeshRelYaw = KM->GetRelativeRotation().Yaw;
			Opponent->SetActorRotation(FRotator(0.f, ToCentre.Rotation().Yaw - 90.f - MeshRelYaw, 0.f));   // mesh +Y -> centre
		}
	}
	// The pair: the attacker's mesh at its origin facing its +Y, the victim TakedownDistance ahead of it, turned round.
	const FTransform KT = KM->GetComponentTransform();
	const FVector KFwd = Flat(KT.GetUnitAxis(EAxis::Y)).GetSafeNormal();
	const float VictimMeshYaw = KT.Rotator().Yaw + 180.f;
	const FVector VictimMeshAt = KT.GetLocation() + KFwd * TakedownDistance;
	const FTransform Rel = LM->GetRelativeTransform();
	const float ActorYaw = VictimMeshYaw - Rel.Rotator().Yaw;
	const FRotator ActorRot(0.f, ActorYaw, 0.f);
	const FVector Off = ActorRot.RotateVector(Rel.GetLocation());
	const FVector Cur = P->GetActorLocation();
	if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
	{
		Move->StopMovementImmediately();
	}
	P->SetActorLocationAndRotation(FVector(VictimMeshAt.X - Off.X, VictimMeshAt.Y - Off.Y, Cur.Z), ActorRot, false, nullptr, ETeleportType::TeleportPhysics);
	P->CustomTimeDilation = 1.f;
	Opponent->CustomTimeDilation = 1.f;
	PlayOnOpponent(OpponentTakedown, 1.f, 0.f, false);
	PlayOnPlayer(PlayerTakedownVictim, 1.f, 0.f, Clock() + 9999.0, true);

	// Side camera on the pair (the follow camera sits right behind Leon's back and would hide it all).
	if (APlayerController* PC = GetPC())
	{
		const FVector Mid = KT.GetLocation() + KFwd * (TakedownDistance + 80.f);
		const FVector Side = FVector::CrossProduct(FVector::UpVector, KFwd).GetSafeNormal();
		// The side that is nearer to the current view (no jump across the line).
		const FVector ViewLoc = PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : Mid - KFwd * 400.f;
		float S = FVector::DotProduct(ViewLoc - Mid, Side) >= 0.f ? 1.f : -1.f;
		// Props / walls can stand on that side (2026-12-11: a bench hid the whole takedown): if the line from the
		// pair to the camera is blocked, take the other side; if both are, stop the camera short of the obstacle.
		const FVector Target(Mid.X, Mid.Y, Cur.Z - 30.f);
		// Object-type traces: set dressing often ignores the Camera / Visibility channels but still has query collision.
		FCollisionQueryParams CamQ(SCENE_QUERY_STAT(BBTakedownCam), true, P);
		CamQ.AddIgnoredActor(Opponent);
		FCollisionObjectQueryParams CamObj;
		CamObj.AddObjectTypesToQuery(ECC_WorldStatic);
		CamObj.AddObjectTypesToQuery(ECC_WorldDynamic);
		auto CamFor = [&](float Sign) { return FVector(Mid.X, Mid.Y, Cur.Z) + Side * Sign * 430.f - KFwd * 120.f + FVector(0.f, 0.f, 70.f); };
		FHitResult CamHit;
		FVector CamAt = CamFor(S);
		if (GetWorld()->LineTraceSingleByObjectType(CamHit, Target, CamAt, CamObj, CamQ))
		{
			FHitResult OtherHit;
			const FVector Other = CamFor(-S);
			if (!GetWorld()->LineTraceSingleByObjectType(OtherHit, Target, Other, CamObj, CamQ))
			{
				CamAt = Other;
			}
			else
			{
				// Both sides blocked (a corner): from the arena centre side, higher up, looking down at the pair.
				const FVector High = Target + Flat(GetActorLocation() - Mid).GetSafeNormal() * 400.f + FVector(0.f, 0.f, 230.f);
				FHitResult HighHit;
				if (!GetWorld()->LineTraceSingleByObjectType(HighHit, Target, High, CamObj, CamQ))
				{
					CamAt = High;
				}
				else
				{
					// Everything blocked: the clearest of the three, stopped short of what is in the way.
					const FVector Cands[3] = { CamAt, Other, High };
					const float Dists[3] = { CamHit.Distance, OtherHit.Distance, HighHit.Distance };
					int32 BestI = 0;
					for (int32 c = 1; c < 3; ++c)
					{
						BestI = Dists[c] > Dists[BestI] ? c : BestI;
					}
					CamAt = Target + (Cands[BestI] - Target).GetSafeNormal() * FMath::Max(Dists[BestI] - 30.f, 150.f);
				}
			}
		}
		UE_LOG(LogBBFight, Display, TEXT("FIGHT takedown camera at %s (first side blocked by %s)"), *CamAt.ToString(), CamHit.GetActor() ? *CamHit.GetActor()->GetName() : TEXT("nothing"));
		const FVector Look = Target - CamAt;
		FActorSpawnParameters SP;
		SP.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		TakedownCam = GetWorld()->SpawnActor<ACameraActor>(CamAt, Look.Rotation(), SP);
		if (TakedownCam)
		{
			TakedownCam->GetCameraComponent()->SetFieldOfView(55.f);
			TakedownCam->GetCameraComponent()->bConstrainAspectRatio = false;
			PC->SetViewTargetWithBlend(TakedownCam, 0.5f, VTBlend_EaseInOut, 2.f);
		}
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT takedown: Leon placed %.0f cm in front of %s"), TakedownDistance, *Opponent->GetName());
}

bool ABBBeatFight::GetBreakNotes(TArray<FBreakNoteView>& Out) const
{
	Out.Reset();
	const double Now = Clock();
	if (!bBreakActive && !(BreakEndClock > 0.0 && Now - BreakEndClock < 0.8))
	{
		return false;
	}
	const double Beat = BeatNow();
	for (int32 i = 0; i < BreakNotes.Num(); ++i)
	{
		const FBreakNote& N = BreakNotes[i];
		FBreakNoteView V;
		V.World = BreakNoteWorld(N.Bone);
		V.Key = N.Key;
		V.BeatsLeft = static_cast<float>(N.Beat - Beat);
		V.Judge = N.Judge;
		V.JudgeAge = N.Judge >= 0 ? static_cast<float>(Now - N.JudgeClock) : 0.f;
		V.bFinal = i == BreakNotes.Num() - 1;
		V.bUltimate = N.Key == TEXT("R");
		if (V.bUltimate && i > 0 && !(BreakNotes[i - 1].Judge >= 0 && BreakNotes[i - 1].Judge <= 2))
		{
			// The R ring appears only once the Q has landed.
			continue;
		}
		Out.Add(V);
	}
	return Out.Num() > 0;
}

FString ABBBeatFight::GetNextBreakKey() const
{
	for (const FBreakNote& N : BreakNotes)
	{
		if (bBreakActive && N.Judge < 0)
		{
			return N.Key;
		}
	}
	return FString();
}

float ABBBeatFight::GetTimeToNextBreakNote() const
{
	for (const FBreakNote& N : BreakNotes)
	{
		if (bBreakActive && N.Judge < 0)
		{
			return static_cast<float>(BeatToClock(N.Beat) - Clock());
		}
	}
	return -1.f;
}

// ---------------- score / rank ----------------

void ABBBeatFight::AddScore(int32 Points, bool bUseCombo)
{
	if (Points <= 0)
	{
		return;
	}
	const float Mult = bUseCombo ? 1.f + FMath::Min(Combo, 40) / 40.f : 1.f;
	Score += FMath::RoundToInt(Points * Mult);
	ScorePop = 1.f;
}

void ABBBeatFight::CountJudge(int32 Judge)
{
	JudgeCounts[FMath::Clamp(Judge, 0, 3)] += 1;
}

void ABBBeatFight::ComputeRank()
{
	// Accuracy of the performance: just dodges count as PERFECT, hits taken as MISS.
	const float Total = static_cast<float>(JudgeCounts[0] + JudgeCounts[1] + JudgeCounts[2] + JudgeCounts[3] + JustCount + HurtCount);
	Accuracy = Total > 0.f ? (JudgeCounts[0] + JustCount + 0.75f * JudgeCounts[1] + 0.4f * JudgeCounts[2]) / Total : 0.f;
	Rank = Accuracy >= 0.9f ? TEXT("S") : Accuracy >= 0.78f ? TEXT("A") : Accuracy >= 0.62f ? TEXT("B") : Accuracy >= 0.45f ? TEXT("C") : TEXT("D");
}

ABBBeatFight::FScoreView ABBBeatFight::GetScoreView() const
{
	FScoreView V;
	V.Score = Score;
	for (int32 i = 0; i < 4; ++i)
	{
		V.Counts[i] = JudgeCounts[i];
	}
	V.MaxCombo = MaxCombo;
	V.Just = JustCount;
	V.Hurt = HurtCount;
	V.Accuracy = Accuracy;
	V.Rank = Rank;
	V.ResultAge = State == EState::Won ? static_cast<float>(Clock() - WonSince - 1.0) : -1.f;
	return V;
}

void ABBBeatFight::HurtPlayer(float Damage, const TCHAR* What)
{
	ACharacter* P = GetPlayer();
	APlayerController* PC = GetPC();
	const double Now = Clock();
	if (!P || Now < InvulnUntil || State != EState::Fight)
	{
		return;
	}
	PlayerHP = FMath::Max(0.f, PlayerHP - Damage);
	Combo = 0;
	ChainStep = 0;
	++HurtCount;
	EchoStack = 0;
	InvulnUntil = Now + 0.8;
	HurtAge = 0.f;
	PendingHits.Reset();
	LungeUntil = -1.0;
	Flash(Hurt, 0.4f);
	PlaySfx(SndHurt, 0.8f);
	PlaySfx(PickPunch(true), 0.9f, FMath::FRandRange(0.82f, 0.9f));   // the blow itself, a bit lower: it is Leon taking it
	if (bNoDefeat)
	{
		// The finale is a show: the blow counts (rank, combo), Leon keeps standing.
		PlayerHP = FMath::Max(PlayerHP, 1.f);
	}
	HitLightLevel = 1.f;
	HitLightColor = Hurt;
	if (PC && ShakeHurt)
	{
		PC->ClientStartCameraShake(ShakeHurt, 1.f);
	}
	if (Opponent)
	{
		// Knockback away from the opponent, shortened near walls / the arena edge so the camera boom
		// is not crushed into Leon against a wall.
		const FVector Away = Flat(P->GetActorLocation() - OpponentLocation()).GetSafeNormal();
		float Room = 1.f;
		FHitResult WallHit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(BBKnockback), false, P);
		if (Opponent)
		{
			Q.AddIgnoredActor(Opponent);
		}
		const FVector From = P->GetActorLocation();
		if (GetWorld()->LineTraceSingleByChannel(WallHit, From, From + Away * 260.f, ECC_Visibility, Q))
		{
			Room = FMath::Min(Room, FMath::Clamp((WallHit.Distance - 60.f) / 200.f, 0.15f, 1.f));
		}
		const FVector Out = Flat(From) - Flat(GetActorLocation());
		const float Edge = ArenaRadius * 0.92f - Out.Size();
		if (FVector::DotProduct(Out.GetSafeNormal(), Away) > 0.f)
		{
			Room = FMath::Min(Room, FMath::Clamp(Edge / 200.f, 0.15f, 1.f));
		}
		// ...and short of a stage lip (no floor that way).
		for (float Dist = 60.f; Dist <= 260.f; Dist += 50.f)
		{
			if (!HasStageFloor(From + Away * Dist))
			{
				Room = FMath::Min(Room, FMath::Clamp((Dist - 60.f) / 200.f, 0.05f, 1.f));
				break;
			}
		}
		P->LaunchCharacter(Away * 520.f * Room + FVector(0.f, 0.f, 120.f), true, true);
	}
	PlayOnPlayer(PlayerHurt, 1.2f, PlayerHurtStart, Now + 0.5, true);
	PlayerBusyUntil = Now + 0.45;
	if (PC)
	{
		LockMove(true);
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT player hit by %s: -%.0f -> %.0f"), What, Damage, PlayerHP);
	if (PlayerHP <= 0.f)
	{
		OnPlayerDown();
	}
}

void ABBBeatFight::OnPlayerDown()
{
	State = EState::Down;
	DownSince = Clock();
	Moves.Reset();
	PendingHits.Reset();
	EncoreLeft = 0;
	HideRing(TelegraphRing);
	HideRing(ZoneDisc);
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->SetDangerBeats(TArray<int32>());
		Story->StopBeatClock(BeatClockId, 0.f);
	}
	if (MusicComp)
	{
		// "Record stop": pitch falls while it fades.
		MusicComp->SetPitchMultiplier(0.55f);
		MusicComp->FadeOut(1.4f, 0.f);
	}
	Center(TEXT("공연 중단"), TEXT("리온의 체력이 모두 떨어졌습니다"), Hurt, true);
	Flash(Hurt, 0.6f);
	if (APlayerController* PC = GetPC())
	{
		LockMove(true);
	}
	if (OpponentTakedown && PlayerTakedownVictim && Opponent && !Partner)
	{
		StartTakedown();
	}
	else
	{
		PlayOnOpponent(OpponentIdle, 1.f, 0.f, true);
		if (PlayerDeath)
		{
			// Falls and stays down (non-looping, holds the last frame until the retry).
			PlayOnPlayer(PlayerDeath, 1.15f, PlayerDeathStart, Clock() + 9999.0, true);
		}
	}
	UE_LOG(LogBBFight, Display, TEXT("FIGHT player down"));
}

void ABBBeatFight::Retry()
{
	UE_LOG(LogBBFight, Display, TEXT("FIGHT retry section %d"), SectionIndex);
	RetryHint.Reset();
	ResetFightState();
	if (Mode == EBBFightMode::Damage && Sections.IsValidIndex(SectionIndex))
	{
		// Health back to the start of the failed section (phase 2 restarts at 50 %).
		const float StartFrac = SectionIndex == 0 ? 1.f : Sections[SectionIndex - 1].EndHealthFraction;
		OppHP = OpponentHealth * StartFrac;
	}
	if (MusicComp)
	{
		MusicComp->Stop();
	}
	PlayOnPlayer(PlayerStance ? PlayerStance.Get() : PlayerIdleFallback.Get(), 1.f, 0.f, -1.0, true);
	PlayOnOpponent(OpponentIdle, 1.f, 0.f, true);
	if (APlayerController* PC = GetPC())
	{
		LockMove(true);
	}
	State = EState::Count;
	BeginSection(SectionIndex, true);
	BeginCount(true);
}

void ABBBeatFight::Win()
{
	if (State == EState::Won)
	{
		return;
	}
	State = EState::Won;
	WonSince = Clock();
	Moves.Reset();
	PendingHits.Reset();
	EncoreLeft = 0;
	HideRing(TelegraphRing);
	HideRing(ZoneDisc);
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->SetDangerBeats(TArray<int32>());
		Story->StopBeatClock(BeatClockId, 2.4f);
	}
	if (MusicComp)
	{
		MusicComp->FadeOut(2.4f, 0.f);
	}
	if (APlayerController* PC = GetPC())
	{
		LockMove(true);
	}
	PlayOnOpponent(OpponentDefeat ? OpponentDefeat.Get() : OpponentIdle.Get(), 0.8f, OpponentDefeat ? OpponentDefeatStart : 0.f, OpponentDefeat == nullptr);
	if (Partner)
	{
		PlayOnActor(Partner, OpponentDefeat ? OpponentDefeat.Get() : OpponentIdle.Get(), 0.8f, OpponentDefeat == nullptr);
	}
	if (bNoDefeat)
	{
		Center(TEXT("LAST ENCORE"), TEXT("공연 완료"), FLinearColor(1.f, 0.85f, 0.4f, 1.f), true);
	}
	else
	{
		Center(Mode == EBBFightMode::Restore ? TEXT("기록 대조 완료") : TEXT("제압"), Mode == EBBFightMode::Restore ? TEXT("RECORD SYNCED") : OpponentName, Mode == EBBFightMode::Restore ? FLinearColor(0.75f, 0.45f, 1.f, 1.f) : FLinearColor(1.f, 0.85f, 0.4f, 1.f), true);
	}
	Flash(FLinearColor::White, 0.8f);
	PlaySfx(SndBreak, 1.f, 0.9f);
	PlayerWaveStart = Clock();
	PlayerWaveCenter = GetPlayer() ? GetPlayer()->GetActorLocation() : GetActorLocation();
	PlayerWaveMax = 1400.f;
	if (bBreakActive)
	{
		EndBreak();
	}
	ComputeRank();
	bPrevConfirm = true;
	UE_LOG(LogBBFight, Display, TEXT("FIGHT won: score %d, rank %s (accuracy %.2f, P%d G%d B%d M%d, max combo %d, just %d, hurt %d)"),
		Score, *Rank, Accuracy, JudgeCounts[0], JudgeCounts[1], JudgeCounts[2], JudgeCounts[3], MaxCombo, JustCount, HurtCount);
}

void ABBBeatFight::FinishWin()
{
	if (bWinFlagsSet)
	{
		return;
	}
	bWinFlagsSet = true;
	EndFight();
	if (UBBStorySubsystem* Story = GetStory())
	{
		for (const FName& F : DoneFlags)
		{
			Story->SetFlag(F);
		}
	}
}

void ABBBeatFight::ForceWin()
{
	if (State == EState::Idle || State == EState::Done)
	{
		return;
	}
	if (State != EState::Won)
	{
		State = EState::Fight;
		Win();
	}
	FinishWin();
}

void ABBBeatFight::EndFight()
{
	State = EState::Done;
	ReturnPlayerAnim();
	HideRing(TelegraphRing);
	HideRing(WaveRing);
	HideRing(ZoneDisc);
	HideRing(PlayerWave);
	HideRing(BlastRing);
	BlastStart = -1.0;
	HitLight->SetIntensity(0.f);
	OpponentBlocker->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	for (TPair<TWeakObjectPtr<ULightComponent>, float>& L : PulseLights)
	{
		if (L.Key.IsValid())
		{
			L.Key->SetIntensity(L.Value);
		}
	}
	PulseLights.Reset();
	if (ACharacter* P = GetPlayer())
	{
		P->CustomTimeDilation = 1.f;
		if (UCharacterMovementComponent* Move = P->GetCharacterMovement())
		{
			Move->bCanWalkOffLedges = bPlayerLedgeWasAllowed;
		}
	}
	if (Opponent)
	{
		Opponent->CustomTimeDilation = 1.f;
		if (USkeletalMeshComponent* M = Opponent->FindComponentByClass<USkeletalMeshComponent>())
		{
			M->SetOverlayMaterial(nullptr);
		}
	}
	if (Partner)
	{
		Partner->CustomTimeDilation = 1.f;
		if (USkeletalMeshComponent* M = Partner->FindComponentByClass<USkeletalMeshComponent>())
		{
			M->SetOverlayMaterial(nullptr);
		}
	}
	if (bAttackersSwapped)
	{
		SwapAttackers();   // leave the setup as it was placed
	}
	if (APlayerController* PC = GetPC())
	{
		LockMove(false);
		LockLook(false);
		if (ACharacter* P = GetPlayer())
		{
			PC->SetViewTargetWithBlend(P, 0.3f);
		}
	}
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->SetFightActive(false);
		Story->SetDangerBeats(TArray<int32>());
	}
	if (HUD)
	{
		HUD->RemoveFromParent();
		HUD = nullptr;
	}
}

// ---------------- per frame ----------------

void ABBBeatFight::TickFight(float Dt)
{
	const double Beat = BeatNow();
	TickPlayer(Dt);
	TickFightCamera(Dt);
	if (State != EState::Fight)
	{
		return;
	}
	TickOpponent(Dt, Beat);

	// Tab = skip the fight (test shortcut, like the old stand-in spots).
	if (APlayerController* PC = GetPC())
	{
		const bool bTab = PC->IsInputKeyDown(EKeys::Tab);
		if (bTab && !bPrevSkip)
		{
			UBBStorySubsystem* Story = GetStory();
			if (!Story || !Story->IsPlayingLines())
			{
				ForceWin();
			}
		}
		bPrevSkip = bTab;
	}
}

void ABBBeatFight::TickEffects(float Dt)
{
	const double Now = Clock();
	ACharacter* P = GetPlayer();
	TickEncoreCamera(Dt);
	if (SpeedUntil > 0.f)
	{
		SpeedUntil -= Dt;
		if (SpeedUntil <= 0.f)
		{
			if (P)
			{
				P->CustomTimeDilation = 1.f;
			}
			if (Opponent)
			{
				// Stunned (slowed down) for the whole BEAT BREAK.
				Opponent->CustomTimeDilation = bBreakActive ? 0.2f : 1.f;
			}
		}
	}

	// Shockwave ring along the floor.
	if (WaveStartClock > 0.0)
	{
		const float T = static_cast<float>(Now - WaveStartClock);
		const float Speed = 1300.f;
		const float R = 80.f + Speed * T;
		const float Max = ArenaRadius * 1.9f;
		if (R > Max)
		{
			WaveStartClock = -1.0;
			HideRing(WaveRing);
		}
		else
		{
			SetRing(WaveRing, WaveMID, WaveCenter, R, FLinearColor(1.f, 0.18f, 0.08f, 1.f), 1.f - R / Max * 0.6f, FMath::Clamp(70.f / R, 0.04f, 0.4f), 0.f);
			if (P && !bWaveHitChecked && State == EState::Fight)
			{
				const float D = FVector::Dist2D(P->GetActorLocation(), WaveCenter);
				if (D >= WaveRadiusPrev - 30.f && D <= R + 30.f)
				{
					bWaveHitChecked = true;
					const bool bAir = P->GetCharacterMovement() && P->GetCharacterMovement()->IsFalling();
					if (bAir)
					{
						Center(TEXT("JUMP!"), Mode == EBBFightMode::Restore ? TEXT("충격파 넘기  +4") : TEXT("충격파 넘기"), Cyan, false);
						if (Mode == EBBFightMode::Restore)
						{
							SectionPoints += 4.f;
						}
						Flash(Cyan, 0.15f);
					}
					else if (Now < DodgeUntil + 0.05)
					{
						Center(TEXT("DODGE!"), Mode == EBBFightMode::Restore ? TEXT("회피 성공  +4") : TEXT("회피 성공"), Cyan, false);
						if (Mode == EBBFightMode::Restore)
						{
							SectionPoints += 4.f;
						}
					}
					else
					{
						HurtPlayer(WaveDamage, TEXT("shockwave"));
					}
				}
			}
			WaveRadiusPrev = R;
		}
	}

	// Zone blast afterglow.
	if (ZoneBlastClock > 0.0)
	{
		const float T = static_cast<float>(Now - ZoneBlastClock);
		if (T > 0.45f)
		{
			ZoneBlastClock = -1.0;
			HideRing(ZoneDisc);
		}
		else if (Moves.Num() == 0 || Moves[0].Move != EBBFightMove::Zone || true)
		{
			const FVector C = ZoneDisc->GetComponentLocation();
			SetRing(ZoneDisc, ZoneMID, C, ZoneRadius + 140.f * T, FLinearColor(1.f, 0.5f, 0.2f, 1.f), 1.f - T / 0.45f, 0.1f, 0.8f * (1.f - T / 0.45f));
		}
	}

	// Leon's blue wave.
	if (PlayerWaveStart > 0.0)
	{
		const float T = static_cast<float>(Now - PlayerWaveStart);
		const float Dur = PlayerWaveMax > 900.f ? 0.8f : 0.45f;
		if (T > Dur)
		{
			PlayerWaveStart = -1.0;
			HideRing(PlayerWave);
		}
		else
		{
			const float A = T / Dur;
			SetRing(PlayerWave, PlayerWaveMID, PlayerWaveCenter, 60.f + PlayerWaveMax * FMath::Sin(A * HALF_PI), Blue, (1.f - A) * 1.2f, 0.08f, 0.f);
		}
	}

	// Teleport burst: a purple shockwave ring racing out over the floor (thick at first, thinning as it fades).
	if (BlastStart > 0.0)
	{
		const float T = static_cast<float>(Now - BlastStart);
		if (T > BlastDur)
		{
			BlastStart = -1.0;
			HideRing(BlastRing);
		}
		else
		{
			const float A = T / BlastDur;
			const float R = 50.f + BlastMax * FMath::Sin(A * HALF_PI);
			SetRing(BlastRing, BlastMID, BlastCenter, R, OpponentColor, (1.f - A) * 1.4f, FMath::Clamp(90.f / R, 0.06f, 0.45f), 0.35f * (1.f - A));
		}
	}

	// Opponent flash (overlay material).
	if (Opponent)
	{
		if (USkeletalMeshComponent* M = Opponent->FindComponentByClass<USkeletalMeshComponent>())
		{
			OppFlash = FMath::Max(0.f, OppFlash - Dt * 6.f);
			if (OppFlash > 0.01f && OppFlashMID)
			{
				OppFlashMID->SetVectorParameterValue(TEXT("Color"), OppFlashColor);
				OppFlashMID->SetScalarParameterValue(TEXT("Alpha"), OppFlash);
				if (M->GetOverlayMaterial() != OppFlashMID)
				{
					M->SetOverlayMaterial(OppFlashMID);
				}
			}
			else if (M->GetOverlayMaterial())
			{
				M->SetOverlayMaterial(nullptr);
			}
		}
	}
	const bool bBlock = State == EState::Fight || State == EState::Count;
	OpponentBlocker->SetCollisionEnabled(bBlock ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

void ABBBeatFight::TickLights(float Dt, double Beat)
{
	const bool bActive = State == EState::Fight || State == EState::Count || State == EState::Intro;
	const float Phase = static_cast<float>(Beat - FMath::FloorToDouble(Beat));
	const float Env = FMath::Exp(-Phase * 5.f) * (bDownbeatPulse ? 1.35f : 1.f);
	for (TPair<TWeakObjectPtr<ULightComponent>, float>& L : PulseLights)
	{
		if (L.Key.IsValid())
		{
			const float K = bActive ? (1.f - LightPulse * 0.45f) + LightPulse * Env : 1.f;
			L.Key->SetIntensity(L.Value * K);
		}
	}
	HitLightLevel = FMath::Max(0.f, HitLightLevel - Dt * 3.5f);
	const float BeatGlow = bActive ? 0.12f * Env : 0.f;
	HitLight->SetLightColor(HitLightLevel > BeatGlow ? HitLightColor : (GetSection() ? GetSection()->Color : FLinearColor::White));
	HitLight->SetIntensity(FMath::Max(HitLightLevel, BeatGlow) * 900.f);
}

// ---------------- helpers ----------------

void ABBBeatFight::PlayOnPlayer(UAnimationAsset* Anim, float Rate, float StartPos, double EndClock, bool bLock)
{
	ACharacter* P = GetPlayer();
	if (!P || !P->GetMesh() || !Anim)
	{
		return;
	}
	USkeletalMeshComponent* Mesh = P->GetMesh();
	Mesh->PlayAnimation(Anim, EndClock < 0.0);
	Mesh->SetPlayRate(Rate);
	Mesh->SetPosition(FMath::Clamp(StartPos, 0.f, Anim->GetPlayLength()), false);
	PlayerAnimEnd = EndClock;
	PlayerRateSwitchClock = -1.0;
	(void)bLock;
}

double ABBBeatFight::PlayBigMove(UAnimationAsset* Anim, float Hit, double ImpactClock)
{
	if (!Anim)
	{
		return ImpactClock;
	}
	// Wind-up: as much of it as fits before the impact, played a little fast at most (never popping in mid-air).
	const double Now = Clock();
	const float W = FMath::Max(0.05f, static_cast<float>(ImpactClock - Now));
	const float Rate = FMath::Clamp(Hit / W, 0.85f, 1.9f);
	const float Start = FMath::Max(0.f, Hit - W * Rate);
	// Follow-through: the anim's own recovery at a natural pace (up to 0.8 s), then back to the stance.
	const float After = 1.15f;
	const float Tail = FMath::Clamp((Anim->GetPlayLength() - Hit) / After, 0.25f, 0.8f);
	PlayOnPlayer(Anim, Rate, Start, ImpactClock + Tail, true);
	PlayerRateSwitchClock = ImpactClock;
	PlayerRateAfter = After;
	return ImpactClock + Tail;
}

bool ABBBeatFight::IsTaught(int32 What) const
{
	if (!bTutorial)
	{
		return true;
	}
	// Tutorial steps: 3 dodge, 5 beat break; R (hidden, never taught) can be found in the final round.
	static const int32 Step[3] = { 3, 5, 6 };
	return TutStage >= Step[FMath::Clamp(What, 0, 2)];
}

void ABBBeatFight::NotTaughtYet(int32 What)
{
	// (2026-12-08 v2, user) No "not learned yet" message: a key the tutorial has not reached simply does nothing,
	// and the player meets it naturally at its own step.
	(void)What;
	NotTaughtClock = Clock();
}

void ABBBeatFight::ReturnPlayerAnim()
{
	PlayerAnimEnd = -1.0;
	ACharacter* P = GetPlayer();
	if (P && P->GetMesh() && P->GetMesh()->GetAnimationMode() != EAnimationMode::AnimationBlueprint)
	{
		P->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
		// Undo the hip lock offset.
		const FVector Rel = P->GetMesh()->GetRelativeLocation();
		P->GetMesh()->SetRelativeLocation(FVector(Rel.X - PlayerHipsOffset.X, Rel.Y - PlayerHipsOffset.Y, Rel.Z));
		PlayerHipsOffset = FVector::ZeroVector;
	}
}

void ABBBeatFight::PlayOnOpponent(UAnimationAsset* Anim, float Rate, float StartPos, bool bLoop)
{
	if (!Opponent || !Anim)
	{
		return;
	}
	if (USkeletalMeshComponent* M = Opponent->FindComponentByClass<USkeletalMeshComponent>())
	{
		M->PlayAnimation(Anim, bLoop);
		M->SetPlayRate(Rate);
		M->SetPosition(FMath::Clamp(StartPos, 0.f, Anim->GetPlayLength()), false);
	}
}

void ABBBeatFight::LockHips(USkeletalMeshComponent* Mesh, AActor* MeshOwner, FVector& Offset)
{
	if (!Mesh || !MeshOwner)
	{
		return;
	}
	// Mixamo skeletons (Leon, Kane, Eve): "Hips"; UE mannequin (practice robot): "pelvis".
	FName HipsName = TEXT("Hips");
	if (Mesh->GetBoneIndex(HipsName) == INDEX_NONE)
	{
		HipsName = TEXT("pelvis");
		if (Mesh->GetBoneIndex(HipsName) == INDEX_NONE)
		{
			return;
		}
	}
	const FVector Hips = Mesh->GetBoneLocation(HipsName, EBoneSpaces::WorldSpace);
	if (MeshOwner == Opponent || (Partner && MeshOwner == Partner))
	{
		const FVector Logical = MeshOwner->GetActorLocation() - Offset;
		const FVector Err = Flat(Hips - Logical);
		if (Err.Size() < 2.f)
		{
			return;
		}
		Offset -= Err;
		MeshOwner->SetActorLocation(Logical + Offset);
	}
	else
	{
		const FVector Err = Flat(Hips - MeshOwner->GetActorLocation());
		if (Err.Size() < 2.f)
		{
			return;
		}
		const FVector Local = MeshOwner->GetActorRotation().UnrotateVector(Err);
		Offset -= FVector(Local.X, Local.Y, 0.f);
		const FVector Rel = Mesh->GetRelativeLocation();
		Mesh->SetRelativeLocation(Rel - FVector(Local.X, Local.Y, 0.f));
	}
}

UAnimationAsset* ABBBeatFight::StepAnimFor(AActor* Actor, int32 Dir) const
{
	// Dir 0..3 = walk fwd / back / left / right, 4..7 = jog in the same order.
	if (!Actor || Dir < 0 || Dir > 7)
	{
		return nullptr;
	}
	const bool bJog = Dir >= 4;
	const int32 D = Dir % 4;
	const TArray<TObjectPtr<UAnimationAsset>>& Custom = bJog ? OpponentJogs : OpponentSteps;
	if (Custom.Num() >= 4 && Custom[D] && Actor == Opponent)
	{
		return Custom[D];
	}
	USkeletalMeshComponent* M = Actor->FindComponentByClass<USkeletalMeshComponent>();
	if (!M)
	{
		return nullptr;
	}
	// Mixamo skeleton (Leon's, used by Kane / Eve) has "Hips"; the UE mannequin (practice robot) has "pelvis".
	const bool bLeon = M->GetBoneIndex(TEXT("Hips")) != INDEX_NONE;
	const TArray<TObjectPtr<UAnimationAsset>>& Set = bJog ? (bLeon ? JogsLeonSkel : JogsMannequin) : (bLeon ? StepsLeonSkel : StepsMannequin);
	return Set.IsValidIndex(D) ? Set[D].Get() : nullptr;
}

void ABBBeatFight::TickOpponentSteps(AActor* Actor, const FVector& HipsOffset, FVector& LastPos, FVector& Vel, int32& StepAnim, float Dt, bool bFree)
{
	// (2026-12-07 home) Kane / Eve / the robot used to slide over the floor in their stance when the fight code moved
	// them. Now the ground speed of the logical position is measured and a walk (fwd / back / left / right relative
	// to where they face) plays while they move, rate matched to the speed; the stance comes back when they stop.
	// Only touches the mesh while it plays the stance or a step: attacks, hits and taunts are left alone.
	if (!Actor || Dt <= 0.f)
	{
		return;
	}
	USkeletalMeshComponent* M = Actor->FindComponentByClass<USkeletalMeshComponent>();
	if (!M)
	{
		return;
	}
	const FVector Pos = Flat(Actor->GetActorLocation() - HipsOffset);
	const FVector Delta = Pos - LastPos;
	LastPos = Pos;
	if (Delta.Size() > 120.f)
	{
		Vel = FVector::ZeroVector;   // blink / reset: not a step
	}
	else
	{
		Vel = FMath::Lerp(Vel, Delta / Dt, FMath::Clamp(Dt * 10.f, 0.f, 1.f));
	}
	UAnimationAsset* Cur = nullptr;
	if (M->GetAnimationMode() == EAnimationMode::AnimationSingleNode)
	{
		if (UAnimSingleNodeInstance* Inst = M->GetSingleNodeInstance())
		{
			Cur = Inst->GetAnimationAsset();
		}
	}
	int32 CurStep = -1;
	for (int32 i = 0; i < 8; ++i)
	{
		if (Cur && Cur == StepAnimFor(Actor, i))
		{
			CurStep = i;
		}
	}
	const bool bInStance = Cur != nullptr && (Cur == OpponentIdle || CurStep >= 0);
	StepAnim = CurStep;
	if (!bInStance || !bFree)
	{
		if (!bFree && CurStep >= 0)
		{
			PlayOnActor(Actor, OpponentIdle, 1.f, true);
			StepAnim = -1;
		}
		return;
	}
	const float Speed = Vel.Size();
	const bool bMoving = StepAnim >= 0 ? Speed > 18.f : Speed > 40.f;
	if (!bMoving)
	{
		if (StepAnim >= 0)
		{
			PlayOnActor(Actor, OpponentIdle, 1.f, true);
			StepAnim = -1;
		}
		return;
	}
	// Stand-in meshes face +Y: facing = actor yaw + 90.
	const FRotator Facing(0.f, Actor->GetActorRotation().Yaw + 90.f, 0.f);
	const FVector Fwd = Facing.Vector();
	const FVector Right = FRotationMatrix(Facing).GetUnitAxis(EAxis::Y);
	const float F = FVector::DotProduct(Vel, Fwd);
	const float R = FVector::DotProduct(Vel, Right);
	int32 Dir = FMath::Abs(F) >= FMath::Abs(R) ? (F >= 0.f ? 0 : 1) : (R >= 0.f ? 3 : 2);
	const int32 CurDir = StepAnim >= 0 ? StepAnim % 4 : -1;
	if (CurDir >= 0 && Dir != CurDir)
	{
		// Keep the current step unless the new direction clearly wins (no flicker on diagonals).
		const float CurAmount = CurDir <= 1 ? FMath::Abs(F) : FMath::Abs(R);
		const float NewAmount = Dir <= 1 ? FMath::Abs(F) : FMath::Abs(R);
		if (NewAmount < CurAmount * 1.4f)
		{
			Dir = CurDir;
		}
	}
	// (2026-12-08) Jog above ~250 cm/s (hysteresis 210) so the feet keep up with the fast approach.
	const bool bWasJog = StepAnim >= 4;
	const bool bJog = Speed > (bWasJog ? 210.f : 250.f);
	if (bJog)
	{
		Dir += 4;
	}
	const float Rate = bJog
		? FMath::Clamp(Speed / FMath::Max(OpponentJogSpeed, 10.f), 0.7f, 1.5f)
		: FMath::Clamp(Speed / FMath::Max(OpponentStepSpeed, 10.f), 0.6f, 1.8f);
	if (Dir != StepAnim)
	{
		if (UAnimationAsset* A = StepAnimFor(Actor, Dir))
		{
			PlayOnActor(Actor, A, Rate, true);
			StepAnim = Dir;
		}
	}
	else
	{
		M->SetPlayRate(Rate);
	}
}

void ABBBeatFight::Flash(const FLinearColor& Color, float Strength)
{
	FlashColor = Color;
	FlashStrength = Strength;
	FlashAge = 0.f;
}

void ABBBeatFight::Center(const FString& Text, const FString& Sub, const FLinearColor& Color, bool bBig)
{
	CenterText = Text;
	CenterSub = Sub;
	CenterColor = Color;
	CenterAge = 0.f;
	bCenterBig = bBig;
}

void ABBBeatFight::PlaySfx(USoundBase* Sound, float Volume, float Pitch)
{
	if (!Sound)
	{
		return;
	}
	// (2026-12-12 v2, user: the music still breaks up a little in the R encore.) The music already has top priority,
	// so the break-up is the sum: 6 blows in 1.4 s, each layering 4-5 one-shots at up to full volume, clip the output
	// and bury the track. Keep a decaying "load" of recent effect volume and compress new effects against it: a lone
	// hit plays as before, a burst levels off instead of piling up. Very dense moments drop the quietest layers.
	const double Now = FPlatformTime::Seconds();
	SfxLoad *= static_cast<float>(FMath::Exp(-(Now - SfxLoadAt) / 0.22));
	SfxLoadAt = Now;
	constexpr float Budget = 1.4f;
	const float Scale = Budget / (Budget + SfxLoad);
	const float V = Volume * Scale;
	if (V < 0.12f && SfxLoad > 2.f * Budget)
	{
		return;
	}
	SfxLoad += V;
	UGameplayStatics::PlaySound2D(this, Sound, V, Pitch);
}

void ABBBeatFight::SetRing(UStaticMeshComponent* Ring, UMaterialInstanceDynamic* Mid, const FVector& Where, float Radius, const FLinearColor& Color, float Alpha, float Thickness, float Fill)
{
	if (!Ring)
	{
		return;
	}
	const float Z = (Ring == ZoneDisc ? 2.f : Ring == WaveRing ? 6.f : Ring == PlayerWave ? 8.f : Ring == BlastRing ? 7.f : 4.f);
	Ring->SetWorldLocation(FVector(Where.X, Where.Y, OppFloorZ + Z));
	const float S = Radius * 2.f / 100.f;
	Ring->SetWorldScale3D(FVector(S, S, 1.f));
	Ring->SetHiddenInGame(false);
	if (Mid)
	{
		Mid->SetVectorParameterValue(TEXT("Color"), Color);
		Mid->SetScalarParameterValue(TEXT("Alpha"), FMath::Clamp(Alpha, 0.f, 1.5f));
		Mid->SetScalarParameterValue(TEXT("Thickness"), Thickness);
		Mid->SetScalarParameterValue(TEXT("Fill"), Fill);
	}
}

void ABBBeatFight::StartBlast(const FVector& Where, float MaxRadius, float Duration)
{
	BlastStart = Clock();
	BlastCenter = Where;
	BlastMax = MaxRadius;
	BlastDur = FMath::Max(Duration, 0.1f);
}

void ABBBeatFight::HideRing(UStaticMeshComponent* Ring)
{
	if (Ring)
	{
		Ring->SetHiddenInGame(true);
	}
}

void ABBBeatFight::SpawnSpark(const FVector& Where, const FLinearColor& Color)
{
	if (SparkSystem)
	{
		UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, SparkSystem, Where, FRotator::ZeroRotator, FVector(1.4f), true, true);
	}
	(void)Color;
}

bool ABBBeatFight::IsMusicPlaying() const
{
	return (MusicComp && MusicComp->IsPlaying()) || (OldMusicComp && OldMusicComp->IsPlaying());
}

float ABBBeatFight::GetOpponentFraction() const
{
	return OppHP / FMath::Max(OpponentHealth, 1.f);
}

float ABBBeatFight::GetSectionProgressFraction() const
{
	const FBBFightSection* S = GetSection();
	if (S && S->Goal <= 0.f && S->LoopEnd > S->MusicStart)
	{
		// No goal (the finale): the bar shows how far the song has come.
		const double Track = State == EState::Won || State == EState::Done ? S->LoopEnd : MusicTrackAtClock + (Clock() - MusicClockAt);
		return FMath::Clamp(static_cast<float>((Track - S->MusicStart) / (S->LoopEnd - S->MusicStart)), 0.f, 1.f);
	}
	return S ? FMath::Clamp(SectionPoints / FMath::Max(S->Goal, 1.f), 0.f, 1.f) : 0.f;
}

float ABBBeatFight::GetCooldownFraction(int32 Skill) const
{
	return Skill >= 0 && Skill < 3 ? Cooldown[Skill] / FMath::Max(CooldownMax[Skill], 0.1f) : 0.f;
}

float ABBBeatFight::GetCooldownRemaining(int32 Skill) const
{
	return Skill >= 0 && Skill < 3 ? Cooldown[Skill] : 0.f;
}

FString ABBBeatFight::GetStateName() const
{
	switch (State)
	{
	case EState::Idle: return TEXT("Idle");
	case EState::Intro: return TEXT("Intro");
	case EState::Count: return TEXT("Count");
	case EState::Fight: return TEXT("Fight");
	case EState::Down: return TEXT("Down");
	case EState::Retry: return TEXT("Retry");
	case EState::Won: return TEXT("Won");
	case EState::Done: return TEXT("Done");
	}
	return TEXT("?");
}
// [AI] 끝
