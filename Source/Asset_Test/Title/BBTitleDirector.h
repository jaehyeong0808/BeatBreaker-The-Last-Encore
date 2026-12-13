// BeatBreaker opening (BeatBreaker_흐름.txt 1 -> 2 -> 3) in the entrance plaza, without a level change:
//  1. Title: the camera looks at the dark venue, the title menu is on screen, the intro of the last song loops.
//  2. 게임 시작: the screen slowly goes dark, the phone notification sounds, Rion's phone shows Eve's message.
//  3. After the message: the phone closes, the view becomes the player's, looking at the venue from afar.
//     DoneFlag is set, so the entrance scene director shows "공연장 안으로 들어가세요".
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBTitleDirector.generated.h"

class ACameraActor;
class UAudioComponent;
class USoundBase;
class UBBTitleWidget;
class UPrologueMessageWidget;
class ABBOpeningCutscene;

UENUM()
enum class EBBTitleState : uint8
{
	Off,
	Title,
	FadeOut,
	Phone,
	Cutscene,
	Done
};

UCLASS()
class ASSET_TEST_API ABBTitleDirector : public AActor
{
	GENERATED_BODY()

public:
	ABBTitleDirector();

	UPROPERTY(EditAnywhere, Category = "Title")
	bool bShowTitle = true;

	UPROPERTY(EditAnywhere, Category = "Title")
	TObjectPtr<ACameraActor> TitleCamera;

	/** Slow drift of the title camera (cm), so the background is alive. */
	UPROPERTY(EditAnywhere, Category = "Title")
	FVector CameraDrift = FVector(0.f, 60.f, 12.f);

	/** Hand-held sway of the title camera (degrees: pitch, yaw, roll), a slow seamless loop like an animated GIF. */
	UPROPERTY(EditAnywhere, Category = "Title|Motion")
	FVector CameraSway = FVector(0.45f, 0.7f, 0.6f);

	/** On every beat the camera pushes in (cm, downbeat = full, other beats about half) ... */
	UPROPERTY(EditAnywhere, Category = "Title|Motion")
	float BeatPush = 14.f;

	/** ... narrows the field of view (degrees) ... */
	UPROPERTY(EditAnywhere, Category = "Title|Motion")
	float BeatFOVKick = 1.2f;

	/** ... rolls a little, alternating left / right each bar (degrees) ... */
	UPROPERTY(EditAnywhere, Category = "Title|Motion")
	float BeatRoll = 0.5f;

	/** ... and the venue flashes brighter (exposure stops). */
	UPROPERTY(EditAnywhere, Category = "Title|Motion")
	float BeatExposureKick = 0.45f;

	/** 2026-12-06: the lobby's LAST ENCORE loop (Exhilarate bars 88-95, muffled - heard from outside the venue). */
	UPROPERTY(EditAnywhere, Category = "Title|Music")
	TObjectPtr<USoundBase> TitleMusic;

	UPROPERTY(EditAnywhere, Category = "Title|Music")
	float MusicVolume = 0.55f;

	/** Loop window inside the track. The lobby loop is the whole file (8 bars of 170 BPM = 11.294 s) and loops by itself. */
	UPROPERTY(EditAnywhere, Category = "Title|Music")
	float LoopStart = 0.f;

	UPROPERTY(EditAnywhere, Category = "Title|Music")
	float LoopEnd = 11.2941f;

	UPROPERTY(EditAnywhere, Category = "Title|Music")
	float MusicBPM = 170.f;

	UPROPERTY(EditAnywhere, Category = "Title|Music")
	float FirstBeat = 0.f;

	/** 게임 시작 -> black. The phone notification sounds part way. */
	UPROPERTY(EditAnywhere, Category = "Title")
	float FadeOutTime = 2.4f;

	UPROPERTY(EditAnywhere, Category = "Title")
	TObjectPtr<USoundBase> NotifySound;

	UPROPERTY(EditAnywhere, Category = "Title")
	float NotifyAt = 1.3f;

	/** Black -> the player's view after the phone closes. */
	UPROPERTY(EditAnywhere, Category = "Title")
	float FadeInTime = 2.2f;

	/** 2026-12-10: after 게임 시작 play the in-engine opening cutscene (teammate's cutscene 01) instead of the 2D phone. */
	UPROPERTY(EditAnywhere, Category = "Title")
	bool bUseOpeningCutscene = true;

	/** The cutscene actor (spawned automatically when empty). */
	UPROPERTY(EditAnywhere, Category = "Title")
	TObjectPtr<ABBOpeningCutscene> OpeningCutscene;

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Title")
	ABBOpeningCutscene* GetOpeningCutscene() const { return OpeningCutscene; }

	/** Story flag set when play begins (the entrance scene director waits for it). */
	UPROPERTY(EditAnywhere, Category = "Title")
	FName DoneFlag = TEXT("title_done");

	/** 게임 시작 (also for automated tests). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Title")
	void BeginGame();

	/** Skips title and phone straight to play (automated tests). */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Title")
	void SkipToPlay();

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Title")
	FString GetStateName() const;

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Title")
	UPrologueMessageWidget* GetPhone() const { return Phone; }

	UFUNCTION(BlueprintPure, Category = "BeatBreaker|Title")
	UBBTitleWidget* GetTitleWidget() const { return TitleWidget; }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;

private:
	void StartPlay();
	void SetStoryHUDHidden(bool bHide) const;

	UPROPERTY(Transient)
	TObjectPtr<UBBTitleWidget> TitleWidget;

	UPROPERTY(Transient)
	TObjectPtr<UPrologueMessageWidget> Phone;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> Music;

	EBBTitleState State = EBBTitleState::Off;
	float StateTime = 0.f;
	float MusicClock = 0.f;
	float Clock = 0.f;
	bool bNotified = false;
	bool bPhoneClosing = false;
	bool bNativeLoop = false;
	FVector CameraHome = FVector::ZeroVector;
	FRotator CameraHomeRot = FRotator::ZeroRotator;
	float BaseFOV = 60.f;
	float BaseExposure = 0.f;
	float Kick = 0.f;
	int32 LastBeat = -1;
};
