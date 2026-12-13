// [AI: Claude, ChatGPT] 시작 - 대사·자막·카메라·큐·플래그 데이터 재생(컷씬 재생기) 코드 초안 생성 후 팀원이 수정
// BeatBreaker story: flags, objective, subtitle playback and the interaction key.
// Lives on the GameInstance so flags survive level changes (A -> B).
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Story/BBStoryTypes.h"
#include "BBStorySubsystem.generated.h"

class ABBInteractSpot;
class ABBAreaMusic;
class UAudioComponent;
class USoundMix;
class APlayerController;
class UBBStoryHUD;
class USoundBase;
class UCameraShakeBase;

DECLARE_MULTICAST_DELEGATE_OneParam(FOnBBFlagChanged, FName /*Flag*/);
DECLARE_MULTICAST_DELEGATE_OneParam(FOnBBLineShown, const FBBLine& /*Line*/);

/** Beat judgement (BeatBreaker_흐름.txt: PERFECT <= 0.06 s, GOOD <= 0.12 s, else MISS; nearest quarter-note beat). */
UENUM(BlueprintType)
enum class EBBBeatJudge : uint8
{
	None,
	Perfect,
	Good,
	Miss,
	/** Fights only (2026-12-05): a hair off the beat (between GOOD and MISS). Appended so stored values keep their meaning. */
	Bad
};

UCLASS()
class ASSET_TEST_API UBBStorySubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void SetFlag(FName Flag);

	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void ClearFlag(FName Flag);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	bool HasFlag(FName Flag) const;

	bool HasAllFlags(const TArray<FName>& InFlags) const;
	bool HasAnyFlag(const TArray<FName>& InFlags) const;

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	TArray<FName> GetFlags() const { return Flags.Array(); }

	/** Clears every flag and the objective (new game). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void ResetStory();

	/** Empty text hides the objective box. */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void SetObjective(const FString& InObjective);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	FString GetObjective() const { return Objective; }

	/**
	 * Shows lines one after another. When they end (or are skipped with Tab) FlagsWhenDone are set
	 * and ObjectiveWhenDone replaces the objective if it is not empty.
	 * With bLockPlayer the player cannot move or look around while the lines play.
	 */
	void PlayLines(const TArray<FBBLine>& Lines, bool bLockPlayer, const TArray<FName>& FlagsWhenDone, const FString& ObjectiveWhenDone);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	bool IsPlayingLines() const { return LineIndex >= 0; }

	/**
	 * (2026-12-12) Area background music. Each level's ABBAreaMusic registers its table here; the subsystem plays the
	 * entry that matches the flags on a 2D sound that survives level changes (the lobby track runs on into the hall),
	 * cross-fades when the entry changes, fades out (and pauses) while a fight or a staged action plays its own music,
	 * and ducks all music (sound class SC_BB_Music) while subtitles of a cutscene are up.
	 */
	void RegisterAreaMusic(ABBAreaMusic* Area);
	void UnregisterAreaMusic(ABBAreaMusic* Area);

	/** Test helper: name of the area track that should be heard ("" when none / faded out). */
	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	FString GetAreaMusicDebug() const;

	/** Text of the line on screen (for automated tests). */
	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	FString GetCurrentLineText() const;

	/** Prompt text currently offered to the player (for automated tests). Empty when nothing is in range. */
	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	FString GetCurrentPrompt() const { return CurrentPrompt; }

	/** Prompt shown when no interact spot is in focus (e.g. a level door: "공연장 안으로 들어가기"). Empty = none. */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void SetExternalPrompt(const FString& Text) { ExternalPrompt = Text; }

	/** Hides the whole story HUD (title screen, phone message). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void SetHUDHidden(bool bHidden);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	bool IsHUDHidden() const { return bHUDHidden; }

	/** Same as pressing F / Enter (for automated tests). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void PressInteract() { bInjectInteract = true; }

	/** Same as pressing Tab (for automated tests). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void PressSkip() { bInjectSkip = true; }

	/** Yes/no choice for a spot. The player is locked until it is answered. */
	void ShowChoice(ABBInteractSpot* Spot, const FString& Question, const FString& Yes, const FString& No);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	bool IsChoosing() const { return bChoiceOpen; }

	/** Answer the open choice: 0 = yes, 1 = no (for automated tests; players use arrows/WASD + F, or 1 / 2). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void ChooseOption(int32 Index) { InjectChoice = Index; }

	void RegisterSpot(ABBInteractSpot* Spot);
	void UnregisterSpot(ABBInteractSpot* Spot);

	FOnBBFlagChanged OnFlagChanged;

	/** Every line as it comes on screen (sync screens follow FBBLine::ScreenCue). */
	FOnBBLineShown OnLineShown;

	// ---------------- Music beat clock ----------------
	/**
	 * Starts the beat clock for music that begins now at SongTimeAtStart seconds into the track.
	 * FirstBeat = track time of the first (down)beat. Returns an id for StopBeatClock.
	 * bShowGuide shows the beat guide at the bottom of the screen even without a beat performance.
	 */
	int32 StartBeatClock(float Bpm, float FirstBeat, float SongTimeAtStart, const FString& Label, bool bShowGuide);

	/** Stops the clock Id after Delay seconds (music fading out). Ignored if another clock started since. */
	void StopBeatClock(int32 Id, float Delay = 0.f);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Beat")
	bool IsBeatClockRunning() const;

	/** Beats since the first beat of the track (fractional). Beat n is a downbeat when n % 4 == 0. */
	double GetBeatPosition() const;

	/** Same as GetBeatPosition, for tests / Blueprints. */
	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Beat")
	float GetBeatPositionF() const { return static_cast<float>(GetBeatPosition()); }
	float GetBeatLength() const { return BeatLength; }
	float GetBpm() const { return BeatLength > 0.f ? 60.f / BeatLength : 0.f; }
	const FString& GetBeatLabel() const { return BeatLabel; }
	bool ShouldShowBeatGuide() const { return IsBeatClockRunning() && (bBeatGuide || IsInBeatSession()); }
	/** Shows / hides the beat guide of the running clock (the tutorial brings it in with the beat practice). */
	void SetBeatGuideVisible(bool bVisible) { bBeatGuide = bVisible; }

	/** Seconds until the next beat whose index is a multiple of Every and that is at least MinLead seconds away. */
	double GetTimeToBeat(int32 Every, double MinLead) const;

	/** Judges "now" against the nearest beat. OutOffset = signed seconds (negative = early). */
	EBBBeatJudge JudgeNow(float& OutOffset) const;

	/** Seconds the sound reaches the ear after the clock (audio output latency). Added to every judgement. */
	UPROPERTY(EditAnywhere, Category = "BeatBreaker|Beat")
	float AudioLatency = 0.03f;

	// ---------------- Beat performance (stand-in for the fight system) ----------------
	/** Starts the beat performance of a spot (BeatGoal > 0). Attack = left mouse / F on the beat. */
	void StartBeatSession(ABBInteractSpot* Spot);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Beat")
	bool IsInBeatSession() const { return SessionSpot.IsValid(); }

	/** Same as an attack press (for automated tests). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Beat")
	void PressAttack() { bInjectAttack = true; }

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Beat")
	float GetSessionProgress() const { return SessionPoints; }

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Beat")
	int32 GetCombo() const { return Combo; }

	/** Session info for the HUD. */
	ABBInteractSpot* GetSessionSpot() const { return SessionSpot.Get(); }

	/** World time used by the clock (audio time: not clamped by hitches). */
	double GetClockNow() const;

	// ---------------- Real fight (ABBBeatFight) ----------------
	/** While a fight runs: lines advance on their own, no prompts, the attack keys belong to the fight, lines never lock the player. */
	void SetFightActive(bool bActive);

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Beat")
	bool IsFightActive() const { return bFightActive; }

	void ShowJudgeOnHUD(EBBBeatJudge Judge, int32 InCombo, float Offset);
	void ShowToastOnHUD(const FString& Text);

	/** Beats on which the opponent strikes (beat guide shows them red). */
	void SetDangerBeats(const TArray<int32>& Beats) { DangerBeats = TSet<int32>(Beats); }
	bool IsDangerBeat(int32 Beat) const { return DangerBeats.Contains(Beat); }

	// ---------------- Cutscene state (lines with shots / flashback) ----------------
	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	bool IsInFlashback() const { return bInFlashback; }

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	bool IsShotActive() const { return bShotActive; }

	/** (2026-12-13) A full-screen movie line is on (test helper; area music stays away meanwhile). */
	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	bool IsMoviePlaying() const { return bMovieActive; }

	/** Seconds into the movie on screen (-1 = none). Test helper. */
	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Story")
	float GetMovieTime() const;

	/**
	 * (2026-12-13) Developer key F9 (not in Shipping builds): from anywhere in the game, jump to the radio walk in
	 * L_E_Backstage (Kane beaten, the archive records and Eve's live link done). The flags are set first and the level
	 * is opened fresh, so every action restores its end state on BeginPlay (the same path a level reload takes); then
	 * the player stands in the archive in front of the open side door (TargetPoint tagged BBDevJumpRadio).
	 */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Story")
	void DevJumpToRadio();

private:
	void TickDevJump(APlayerController* PC);
	int32 DevJumpStage = 0;          // 0 idle, 1 waiting for the level
	double DevJumpRealStart = 0.0;
	TWeakObjectPtr<UWorld> DevJumpOldWorld;
	bool bPrevDevKey = false;
	void ApplyLinePresentation(const FBBLine& Line);
	void EndLinePresentation(bool bConversationOver);
	void SetFlashback(bool bOn);
	void TickPresentation(float DeltaSeconds);
	void StopRadio(bool bPlayOut);
	/** FBBLine::bHidePlayer: hide / show the player pawn (hide after Delay seconds). */
	void SetPlayerHiddenForShot(bool bHide, float Delay);

	// (2026-12-13) FBBLine::Movie: full-screen video with its own sound
	void StartMovie(const FBBLine& Line);
	void StopMovie();
	void TickMovie();
	UPROPERTY(Transient) TObjectPtr<class UMediaPlayer> MoviePlayer;
	UPROPERTY(Transient) TObjectPtr<class UMediaTexture> MovieTexture;
	UPROPERTY(Transient) TObjectPtr<class UMediaSoundComponent> MovieSound;
	bool bMovieActive = false;
	bool bMovieStarted = false;      // Play was called (after the seek)
	bool bMovieSeen = false;         // it has been playing
	float MovieSeekTo = 0.f;
	int32 MovieLineIndex = -1;
	// (2026-12-13) WMF: a seek issued before Play sometimes left the video running on a black first frame (time stuck at 0) -
	// the seek now waits until it plays, and is repeated if the time does not get there
	bool bMovieSeekPending = false;
	double MovieSeekClock = -1.0;
	int32 MovieSeekTries = 0;

	FTimerHandle HidePlayerTimer;
	bool bPlayerHiddenForShot = false;
	bool bFightActive = false;
	TSet<int32> DangerBeats;
	bool bShotActive = false;
	bool bInFlashback = false;
	TArray<TWeakObjectPtr<AActor>> FlashbackHidden;
	bool bRadioOpen = false;
	struct FGestureRestore
	{
		TWeakObjectPtr<class USkeletalMeshComponent> Mesh;
		double At = 0.0;
		float HoldPos = -1.f;   // >= 0: freeze the anim at this position instead of going back to idle
	};
	TArray<FGestureRestore> GestureRestores;

	// Cutscene cues (FBBLine::Cues): staged walks / anims / props of stand-ins, on their own clock.
	struct FRunningCue
	{
		FBBCue Cue;
		double StartAt = 0.0;
		bool bStarted = false;
		bool bMoving = false;
		double MoveStart = 0.0;
		FVector From = FVector::ZeroVector;
		float FromYaw = 0.f;
		bool bTurning = false;
		double TurnStart = 0.0;
		float TurnFromYaw = 0.f;
		float TurnToYaw = 0.f;
	};
	TArray<FRunningCue> RunningCues;
	void QueueCues(const FBBLine& Line);
	void TickCues();
	void StartCue(FRunningCue& R);
	void EndCueMove(FRunningCue& R);
	void PlayCueAnim(const FBBCue& Cue, bool bJumpToEnd);
	/** Tab / early end: every cue still waiting (this line and the following ones) is applied in its end state. */
	void CompleteCuesInstantly(const TArray<FBBLine>& RemainingLines);
	bool bCinematic = false;
	UPROPERTY(Transient) TObjectPtr<class UAnimationAsset> WalkAnim;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> RadioStatic;
	UPROPERTY(Transient) TObjectPtr<class UAudioComponent> VoiceComp;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndRadioIn;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndRadioOut;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndRadioStatic;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndFlashback;
	UPROPERTY(Transient) TObjectPtr<class UAnimationAsset> IdleAnim;

private:
	bool Tick(float DeltaSeconds);
	void EnsureHUD();
	void ShowCurrentLine();
	void AdvanceLine();
	void FinishLines();
	void SetPlayerLocked(bool bLocked);
	APlayerController* GetPC() const;
	ABBInteractSpot* FindFocusSpot(APlayerController* PC) const;

	TSet<FName> Flags;
	FString Objective;
	int32 ObjectiveCue = 0;   // numbered like the cues of a performance (CUE 01, 02, ...)
	FString CurrentPrompt;
	FString ExternalPrompt;
	bool bHUDHidden = false;

	TArray<FBBLine> Queue;
	int32 LineIndex = -1;
	float LineTime = 0.f;
	float LineDuration = 0.f;
	bool bLockDuringLines = false;
	bool bPlayerLocked = false;
	TArray<FName> PendingFlags;
	FString PendingObjective;

	TArray<TWeakObjectPtr<ABBInteractSpot>> Spots;

	UPROPERTY(Transient)
	TObjectPtr<UBBStoryHUD> HUD;

	TWeakObjectPtr<UWorld> HUDWorld;
	FTSTicker::FDelegateHandle TickHandle;

	// ---- area music (2026-12-12)
	void TickMusic(float DeltaSeconds);
	TWeakObjectPtr<ABBAreaMusic> AreaMusic;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> AreaComp;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> AreaOldComp;
	UPROPERTY(Transient) TObjectPtr<USoundBase> AreaSound;
	UPROPERTY(Transient) TObjectPtr<USoundMix> DuckMix;
	float AreaVolume = 0.f;      // the entry's volume
	float AreaFade = 0.f;        // 0..1, current
	float AreaOldVolume = 0.f;
	float AreaOldFade = 0.f;
	bool bAreaPaused = false;
	bool bMusicDucked = false;
	float NoLineTime = 10.f;

	bool bPrevInteract = false;
	bool bPrevNext = false;
	bool bPrevSkip = false;
	bool bInjectInteract = false;
	bool bInjectSkip = false;

	void CloseChoice(bool bYes);
	bool bChoiceOpen = false;
	int32 ChoiceIndex = 0;
	float ChoiceTime = 0.f;
	int32 InjectChoice = -1;
	bool bPrevToggle = false;
	bool bPrevDirect = false;
	TWeakObjectPtr<ABBInteractSpot> ChoiceSpot;
	FString ChoiceTexts[3];

	// Beat clock
	int32 ClockId = 0;
	bool bClockRunning = false;
	double ClockSongZero = 0.0;      // clock time at which the track was at 0 s
	double ClockStopAt = -1.0;       // clock time at which it stops (< 0: runs until replaced)
	float BeatLength = 0.5f;
	float FirstBeatTime = 0.f;
	FString BeatLabel;
	bool bBeatGuide = false;

	// Beat performance
	void TickBeat(APlayerController* PC, float DeltaSeconds, bool bAttackPressed, bool bSkipPressed);
	void OnAttack(APlayerController* PC);
	void EndBeatSession(bool bCompleted);
	void PlayAttackAnim(APlayerController* PC);
	void StopAttackAnim(APlayerController* PC);
	void LoadBeatAssets();
	bool bBeatAssetsLoaded = false;
	TWeakObjectPtr<ABBInteractSpot> SessionSpot;
	float SessionPoints = 0.f;
	int32 Combo = 0;
	int32 ChainStep = 0;
	double LastAttackTime = -10.0;
	double AttackAnimEnd = -1.0;
	bool bHalfToastShown = false;
	bool bPrevAttack = false;
	bool bInjectAttack = false;

	UPROPERTY(Transient) TObjectPtr<USoundBase> HitSound;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SoftHitSound;
	UPROPERTY(Transient) TSubclassOf<UCameraShakeBase> HitShake;
};
// [AI] 끝
