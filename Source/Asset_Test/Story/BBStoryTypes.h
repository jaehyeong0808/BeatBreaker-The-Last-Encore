// [AI: Claude, ChatGPT] 시작 - 스토리 데이터 구조(대사 줄·큐·플래그) 정의 초안 생성 후 팀원이 수정
// BeatBreaker story: shared types for dialogue lines.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Animation/AnimationAsset.h"
#include "Sound/SoundBase.h"
#include "BBStoryTypes.generated.h"

/** How a subtitle line is presented. Past records and memos get a different color and a tag so they read differently from present-day dialogue. */
UENUM(BlueprintType)
enum class EBBLineStyle : uint8
{
	Present,     // present-day dialogue
	PastRecord,  // "사고 당일 음성 기록"
	RecentMemo,  // "최근 음성 메모"
	Radio,       // "무전"
	Machine,     // machine / system voice
	System,      // on-screen notice, no speaker
	LiveLink,    // "실시간 연결"
	Record       // record screen in the middle of the screen (Speaker = title, Tag = header). Closed by the next spoken line (2026-12-12; it used to stay up over the conversation).
};

/**
 * One staged action of a stand-in during a line (cutscenes): walk somewhere, play an animation, show / hide a prop, set a flag.
 * A line can carry several cues (two actors moving at once). Cues run on their own clock: a walk may last longer than its line.
 * When the conversation ends early (Tab) every cue that has not run yet is applied in its end state.
 * Stand-in convention: the mesh faces the actor's +Y, so the actor yaw is "facing - 90" (MoveTo targets use the actor yaw).
 */
USTRUCT(BlueprintType)
struct FBBCue
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<AActor> Actor;

	/** Seconds after the line starts. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float Delay = 0.f;

	/** Walk to this actor's location and yaw (MoveTime 0 = teleport). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<AActor> MoveTo;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float MoveTime = 0.f;

	/** Loop played while walking (empty = default walk). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<UAnimationAsset> MoveAnim;

	/** (2026-12-13) Walking speed of MoveAnim at play rate 1 (cm/s). Set it and the walk's play rate follows the travel speed. 0 = rate 1. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float MoveAnimSpeed = 0.f;

	/** Turn to the walking direction while moving. Off = keep facing (stumbling backwards) and only blend to MoveTo's yaw. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	bool bFaceMove = true;

	/** Keep the feet on the floor while walking (stairs). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	bool bSnapToFloor = true;

	/** Played when the walk ends (or at once without MoveTo). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<UAnimationAsset> Anim;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float PlayRate = 1.f;

	/** Seconds into Anim where it starts. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float AnimStart = 0.f;

	/** Stop Anim here (seconds into the anim, 0 = its end). With bHold the pose stays; otherwise back to idle. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float AnimEnd = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	bool bLoop = false;

	/** Keep the last pose instead of going back to idle. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	bool bHold = false;

	/** Turn to face this actor (over TurnTime). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<AActor> FaceTarget;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float TurnTime = 0.35f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<AActor> Show;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<AActor> Hide;

	/** Story flag set when the cue runs (doors, lights, music of other actions). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	FName SetFlag;

	/** One-shot sound at the actor (or 2D without an actor). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	TObjectPtr<USoundBase> Sound;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cue")
	float SoundVolume = 1.f;
};

USTRUCT(BlueprintType)
struct FBBLine
{
	GENERATED_BODY()

	/** Speaker name shown above the text. Empty for System notices. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story")
	FString Speaker;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story", meta = (MultiLine = true))
	FString Text;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story")
	EBBLineStyle Style = EBBLineStyle::Present;

	/** Optional tag override (e.g. "최근 음성 메모 — 이브"). Empty uses the style's default tag. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story")
	FString Tag;

	/** Seconds on screen. 0 = automatic from text length. Negative = stays until the player presses F / Enter. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story")
	float Duration = 0.f;

	/** What a sync screen (ABBSyncScreen) in the level shows with this line: echo / record / memo / transfer / restored / standby / caption / clear. None = leave it. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story")
	FName ScreenCue;

	// ---------------- Cutscene presentation (all optional) ----------------

	/** Camera (any actor with a camera component) the view cuts / blends to for this line. Empty = keep the current view. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	TObjectPtr<AActor> Shot;

	/** Seconds of the blend to Shot (0 = hard cut). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	float ShotBlend = 0.f;

	/** Return to the normal player camera at this line (after earlier shots). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	bool bPlayerView = false;

	/** With Shot: hide the player while this shot is on (e.g. a close-up of a poster the camera has to back away
	 *  from, with Leon standing in between). He reappears when the view goes back to him. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	bool bHidePlayer = false;

	/** Flashback (accident day): white flash in, actors tagged "BBFlashback" appear, flash out when a line without it comes. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	bool bFlashback = false;

	/** Stand-in that plays Anim when the line starts (talk gesture, turn, ...), then goes back to its idle loop. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	TObjectPtr<AActor> AnimActor;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	TObjectPtr<UAnimationAsset> Anim;

	/** Turn AnimActor to face this actor at the start of the line. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	TObjectPtr<AActor> FaceTarget;

	/** Spoken voice (TTS later). Radio lines go through a walkie-talkie filter; the line stays at least as long as the voice. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	TObjectPtr<USoundBase> Voice;

	/** Staged actions of stand-ins during this line (see FBBCue). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	TArray<FBBCue> Cues;

	/** Cinematic letterbox bars while this line is on (consecutive cinematic lines keep them). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	bool bCinematic = false;

	/** Hide the subtitle box for this line (a moment without words; Text is only a note for the editor / tests). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	bool bNoSubtitle = false;

	/**
	 * (2026-12-13) Full-screen movie (the teammates' accident / ending videos): shown over the whole HUD with its own sound,
	 * other music pauses meanwhile. The line ends when the movie ends (or after Duration, whichever is first); Tab skips it.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	TObjectPtr<class UMediaSource> Movie;

	/** Seconds into Movie where it starts (cut a part another scene already shows). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Story|Cutscene")
	float MovieStart = 0.f;
};
// [AI] 끝
