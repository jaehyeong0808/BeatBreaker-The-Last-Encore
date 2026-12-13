// [AI: Claude, ChatGPT] 시작 - 플래그에 따른 조명·액터·음악·화면 페이드 변경과 상태 복원 코드 초안 생성 후 팀원이 수정
// BeatBreaker story: when a story flag is set, run a small staged event:
// show / hide actors, fade lights on or off one after another, move an actor (a stand-in character),
// move the player, play an animation on a stand-in or the player, start music, then play lines.
// Before the flag: ShowActors are hidden and LightsOn are dark. If the flag is already set when the level
// starts, the end state is applied at once (no lines, no music, no player move).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Story/BBStoryTypes.h"
#include "BBFlagAction.generated.h"

class UAnimationAsset;
class UAudioComponent;
class ULightComponent;
class USoundBase;
class UBBStorySubsystem;

UENUM(BlueprintType)
enum class EBBScreenFade : uint8
{
	None,
	ToBlack,    // fade out and stay black
	FromBlack   // fade back in from black
};

UCLASS()
class ASSET_TEST_API ABBFlagAction : public AActor
{
	GENERATED_BODY()

public:
	ABBFlagAction();
	virtual void Tick(float DeltaSeconds) override;

	/** Runs once when this flag is set. */
	UPROPERTY(EditAnywhere, Category = "Action")
	FName TriggerFlag;

	/** Seconds between the flag and the action. */
	UPROPERTY(EditAnywhere, Category = "Action")
	float Delay = 0.f;

	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	TArray<TObjectPtr<AActor>> ShowActors;

	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	TArray<TObjectPtr<AActor>> HideActors;

	/** Actor moved to MoveTarget's location and rotation. */
	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	TObjectPtr<AActor> MoveActor;

	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	TObjectPtr<AActor> MoveTarget;

	/** After the move, put the moved actor's feet on the floor below (no floating / sinking stand-ins). */
	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	bool bSnapToFloor = true;

	/** Puts a skeletal-mesh actor's soles on the floor under it (trace down). */
	static void SnapActorToFloor(AActor* Actor);

	/** The player is moved here and faces its forward direction. */
	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	TObjectPtr<AActor> PlayerTarget;

	/** Camera yaw relative to PlayerTarget's facing (e.g. -25 so the person Leon faces is not hidden behind him). */
	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	float PlayerViewYawOffset = 0.f;

	/** Turn the player's view to this actor (e.g. the purple control-room window seen from the hall). */
	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	TObjectPtr<AActor> LookTarget;

	/** Seconds the view takes to turn to LookTarget. */
	UPROPERTY(EditAnywhere, Category = "Action|Actors")
	float LookTime = 1.6f;

	/** Stand-in whose skeletal mesh plays ActorAnim (e.g. Kane's fight loop). Also applied when the level starts after the flag. */
	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	TObjectPtr<AActor> AnimActor;

	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	TObjectPtr<UAnimationAsset> ActorAnim;

	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	bool bActorAnimLoop = true;

	/** Played on the player's mesh instead of the walk/run animation; the player cannot move while it plays. */
	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	TObjectPtr<UAnimationAsset> PlayerAnim;

	/** Loop PlayerAnim until PlayerAnimStopFlag is set; otherwise play it once and return to normal. */
	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	bool bPlayerAnimLoop = false;

	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	FName PlayerAnimStopFlag;

	/**
	 * Beat sync (needs a running beat clock, see MusicBPM). > 0: ActorAnim is sped up / slowed down so one cycle lasts
	 * this many beats, and started at the point where ActorAnimHitTime lands on a beat (on the downbeat for 2 or 4 beats).
	 */
	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	float ActorAnimBeats = 0.f;

	/** Seconds into ActorAnim of the hit / accent that should fall on the beat. */
	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	float ActorAnimHitTime = 0.f;

	/** Same as ActorAnimBeats for PlayerAnim (0 = keep the anim's own speed). */
	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	float PlayerAnimBeats = 0.f;

	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	float PlayerAnimHitTime = 0.f;

	/** One-shot PlayerAnim: wait a moment before playing so its hit lands on the next beat. */
	UPROPERTY(EditAnywhere, Category = "Action|Animation")
	bool bPlayerAnimOnBeat = false;

	/** Light actors that come on (they start dark). */
	UPROPERTY(EditAnywhere, Category = "Action|Lights")
	TArray<TObjectPtr<AActor>> LightsOn;

	UPROPERTY(EditAnywhere, Category = "Action|Lights")
	TArray<TObjectPtr<AActor>> LightsOff;

	UPROPERTY(EditAnywhere, Category = "Action|Lights")
	float LightFadeTime = 0.6f;

	/** Seconds between one light and the next (0 = all together). */
	UPROPERTY(EditAnywhere, Category = "Action|Lights")
	float LightStagger = 0.f;

	UPROPERTY(EditAnywhere, Category = "Action|Music")
	TObjectPtr<USoundBase> Music;

	UPROPERTY(EditAnywhere, Category = "Action|Music")
	float MusicVolume = 0.7f;

	/** Music fades out when this flag is set. */
	UPROPERTY(EditAnywhere, Category = "Action|Music")
	FName MusicStopFlag;

	/** Seconds into the track where playback starts (e.g. a section of the song). */
	UPROPERTY(EditAnywhere, Category = "Action|Music")
	float MusicStartTime = 0.f;

	/** Tempo of Music. > 0 starts the beat clock with the music (beat judgement, beat guide, beat-synced animations). */
	UPROPERTY(EditAnywhere, Category = "Action|Music")
	float MusicBPM = 0.f;

	/** Track time (seconds) of the first downbeat. */
	UPROPERTY(EditAnywhere, Category = "Action|Music")
	float MusicFirstBeat = 0.f;

	/** Shown next to the beat guide (e.g. "케인의 드럼"). */
	UPROPERTY(EditAnywhere, Category = "Action|Music")
	FString BeatLabel;

	/** Show the beat guide while this music plays even outside a fight (final performance). */
	UPROPERTY(EditAnywhere, Category = "Action|Music")
	bool bShowBeatGuide = false;

	UPROPERTY(EditAnywhere, Category = "Action|Screen")
	EBBScreenFade ScreenFade = EBBScreenFade::None;

	UPROPERTY(EditAnywhere, Category = "Action|Screen")
	float FadeTime = 1.5f;

	/** Hide the objective box (empty objective). */
	UPROPERTY(EditAnywhere, Category = "Action|Lines")
	bool bClearObjective = false;

	/** Open this level after OpenLevelDelay seconds (e.g. back to the start after the credits). */
	UPROPERTY(EditAnywhere, Category = "Action|Level")
	FName OpenLevel;

	UPROPERTY(EditAnywhere, Category = "Action|Level")
	float OpenLevelDelay = 0.f;

	UPROPERTY(EditAnywhere, Category = "Action|Lines")
	TArray<FBBLine> Lines;

	/** Seconds between the visual part (lights, actors) and the first line. */
	UPROPERTY(EditAnywhere, Category = "Action|Lines")
	float LinesDelay = 0.f;

	UPROPERTY(EditAnywhere, Category = "Action|Lines")
	bool bLockPlayer = true;

	UPROPERTY(EditAnywhere, Category = "Action|Lines")
	TArray<FName> FlagsToSet;

	UPROPERTY(EditAnywhere, Category = "Action|Lines")
	FString Objective;

	/** Test helper: true once the action has run. */
	UFUNCTION(BlueprintPure, Category = "Action")
	bool HasRun() const { return bRan; }

	/** (2026-12-12) Its music plays (area music stays away). */
	bool IsMusicPlaying() const;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	struct FLightFade
	{
		TWeakObjectPtr<ULightComponent> Light;
		float From = 0.f;
		float To = 0.f;
		float StartTime = 0.f;
	};

	UBBStorySubsystem* GetStory() const;
	void OnStoryFlagChanged(FName Flag);
	void Run();
	void RunLines();
	void ApplyEndStateInstantly();
	static void SetActorShown(AActor* Actor, bool bShown);
	float GetStoredIntensity(ULightComponent* Light) const;

	TMap<TWeakObjectPtr<ULightComponent>, float> StoredIntensity;
	TArray<FLightFade> Fades;
	float FadeClock = 0.f;
	float LookClock = -1.f;
	FRotator LookFrom = FRotator::ZeroRotator;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> MusicComponent;

	FTimerHandle RunTimer;
	FTimerHandle LinesTimer;
	FTimerHandle LevelTimer;
	FTimerHandle PlayerAnimTimer;
	void DoOpenLevel();
	void PlayActorAnim();
	void StartPlayerAnim();
	void DoPlayerAnim();
	void StopPlayerAnim();
	bool bPlayerAnimPlaying = false;
	int32 BeatClockId = -1;
	bool bRan = false;
	bool bScheduled = false;
};
// [AI] 끝
