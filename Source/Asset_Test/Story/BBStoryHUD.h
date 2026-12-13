// BeatBreaker story HUD, styled as the ECHO performance system:
//  - objective = a numbered stage cue (banner when it changes, tracker top-left, "완료" when cleared)
//  - subtitles bottom-centre (speaker always shown; restored past records "decode" in with noise)
//  - beat guide bottom-centre (markers close in on a drum ring, PERFECT / GOOD / MISS, combo)
//  - beat performance bar top-centre (boss health, or "기록 복원" progress for Eve: she has no health)
//  - toasts, interaction prompt, yes/no choice, record screens.
// Built in C++ at runtime, no Widget Blueprint needed.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Story/BBStoryTypes.h"
#include "BBStoryHUD.generated.h"

class UBorder;
class UWidget;
class UCanvasPanel;
class USizeBox;
class UTextBlock;
class UBBStorySubsystem;
class UImage;
class ABBRadioPortrait;
enum class EBBBeatJudge : uint8;

UCLASS()
class ASSET_TEST_API UBBStoryHUD : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Cue = running objective number. bAnnounce shows the centre banner (not when the HUD is rebuilt after a level change). */
	void SetObjective(const FString& Text, int32 Cue = 0, bool bAnnounce = true);
	void ShowLine(const FBBLine& Line);
	void HideLine();
	void SetPrompt(const FString& Text);
	void ShowChoice(const FString& Question, const FString& Yes, const FString& No, int32 Selected);
	void HideChoice();
	void ShowJudge(EBBBeatJudge Judge, int32 Combo, float Offset);
	void ShowToast(const FString& Text);
	/** Flashback look: white flash, letterbox bars and a "회상" caption. */
	void SetFlashback(bool bOn);
	/** Cutscene letterbox bars (same bars as the flashback, without its caption / flash). */
	void SetCinematic(bool bOn) { bCinematicOn = bOn; }
	/** (2026-12-13) Full-screen movie over everything (letterboxed 16:9 on black), with a "Tab" skip hint for a few seconds. */
	void ShowMovie(class UTexture* Texture);
	void HideMovie();

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	void Build();
	void BuildBeatGuide(UCanvasPanel* Root);
	void BuildSession(UCanvasPanel* Root);
	void TickObjective(float Dt);
	void TickSubtitle(float Dt, const UBBStorySubsystem* Story);
	void TickBeatGuide(float Dt, const UBBStorySubsystem* Story);
	void TickSession(float Dt, const UBBStorySubsystem* Story);
	void TickFlashback(float Dt);
	void TickMarker(float Dt, const UBBStorySubsystem* Story);
	void UpdateRadio(const FBBLine* Line);
	void TickRadio(float Dt);
	UBBStorySubsystem* GetStory() const;

	// Objective marker (BBObjectiveMarker): diamond + "이브  24m", sticks to the screen edge when off screen
	UPROPERTY(Transient) TObjectPtr<UWidget> MarkerRoot;
	UPROPERTY(Transient) TObjectPtr<UBorder> MarkerDiamond;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MarkerText;
	float MarkerAlpha = 0.f;
	float MarkerClock = 0.f;

	// Objective tracker + banner
	UPROPERTY(Transient) TObjectPtr<UBorder> ObjectivePanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> ObjectiveBar;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ObjectiveCueText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ObjectiveStateText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ObjectiveText;
	UPROPERTY(Transient) TObjectPtr<UBorder> BannerPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BannerHeader;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BannerText;

	// Subtitles
	UPROPERTY(Transient) TObjectPtr<UBorder> SubtitlePanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> AccentBar;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TagText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SpeakerText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LineText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> HintText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SkipHint;

	// Prompt, choice, record screen
	UPROPERTY(Transient) TObjectPtr<UBorder> PromptPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PromptText;
	UPROPERTY(Transient) TObjectPtr<UBorder> RecordBackdrop;
	UPROPERTY(Transient) TObjectPtr<UBorder> RecordPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RecordHeader;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RecordTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RecordBody;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RecordHint;
	UPROPERTY(Transient) TObjectPtr<UBorder> ChoicePanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ChoiceQuestion;
	UPROPERTY(Transient) TObjectPtr<UBorder> ChoiceOptionA;
	UPROPERTY(Transient) TObjectPtr<UBorder> ChoiceOptionB;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ChoiceTextA;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ChoiceTextB;

	// Beat guide
	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> BeatCanvas;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> BeatMarkers;
	UPROPERTY(Transient) TObjectPtr<UBorder> BeatRing;
	UPROPERTY(Transient) TObjectPtr<UBorder> BeatWave;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> JudgeText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ComboText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BeatLabelText;

	// Beat performance bar
	UPROPERTY(Transient) TObjectPtr<UBorder> SessionPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SessionTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SessionSub;
	UPROPERTY(Transient) TObjectPtr<USizeBox> SessionFillSize;
	UPROPERTY(Transient) TObjectPtr<UBorder> SessionFill;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SessionValue;

	// Radio call portrait, left middle (BBRadioPortrait): live picture of the caller + name + talking / listening
	UPROPERTY(Transient) TObjectPtr<UBorder> RadioPanel;
	UPROPERTY(Transient) TObjectPtr<UImage> RadioImage;
	UPROPERTY(Transient) TObjectPtr<UBorder> RadioBar;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RadioName;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RadioState;
	TWeakObjectPtr<ABBRadioPortrait> RadioPortrait;
	bool bRadioTalking = false;
	float RadioAlpha = 0.f;
	float RadioFlicker = 0.f;
	float RadioClock = 0.f;

	// Toast
	UPROPERTY(Transient) TObjectPtr<UBorder> ToastPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ToastText;

	UPROPERTY(Transient) TObjectPtr<UBorder> MovieRoot;
	UPROPERTY(Transient) TObjectPtr<UImage> MovieImage;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MovieHint;
	float MovieClock = -1.f;

	UPROPERTY(Transient) TObjectPtr<UBorder> FlashOverlay;
	UPROPERTY(Transient) TObjectPtr<UBorder> FlashbackBarTop;
	UPROPERTY(Transient) TObjectPtr<UBorder> FlashbackBarBottom;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> FlashbackCaption;
	bool bFlashbackOn = false;
	bool bCinematicOn = false;
	float CinematicBlend = 0.f;
	float FlashbackBlend = 0.f;
	float FlashbackClock = 0.f;
	float FlashTime = -1.f;

	FString PendingObjective;
	int32 PendingCue = 0;
	bool bHasPendingObjective = false;
	FString ShownObjective;
	int32 ShownCue = 0;
	float ObjectiveFlash = 0.f;
	float ObjectiveDoneTime = -1.f;   // >= 0: showing "완료" before hiding
	float BannerTime = -1.f;

	float LineFade = 0.f;
	float RecordFade = 1.f;
	FString FullLine;
	float RevealChars = 0.f;
	float RevealSpeed = 0.f;          // chars per second, 0 = whole line at once
	bool bRevealNoise = false;
	float NoiseClock = 0.f;
	FLinearColor LineAccent = FLinearColor::White;
	float HintClock = 0.f;

	float JudgeTime = -1.f;
	float WaveTime = -1.f;
	FLinearColor JudgeColor = FLinearColor::White;
	float GuideAlpha = 0.f;
	float SessionAlpha = 0.f;
	float SessionShown = 0.f;
	float ToastTime = -1.f;
};
