// [AI: Claude, ChatGPT] 시작 - 전투 HUD(판정 표시·게이지·점수·공연 평가) 코드 초안 생성 후 팀원이 수정
// BeatBreaker fight HUD (2026-12-04). Built in C++ (no widget blueprint), reads everything from ABBBeatFight each frame.
//  - Top-left (2026-12-05): Leon's health as a VOLUME METER - 20 level segments that jump with the beat like an
//    equalizer (Leon's health = how loud his part still plays), hits knock segments out (white, then dark),
//    ECHO x1..x3 pips under it (just-dodge counter stack). Under that, the rehearsal cue card in the tutorial:
//    step, key caps that light while pressed, count or (beat practice) one dot per attempt in its judge colour.
//  - Top-centre: opponent health (Damage mode) or "기록 복원" progress (Restore mode), section label, beat-pulsing frame.
//  - Bottom-right (2026-12-05 v2): BREAK gauge (gold when full: "Q 비트 브레이크"). Top-right: score + judge counts.
//  - BEAT BREAK: rings projected on the opponent's body, an approach ring closing on the note's beat, key inside.
//  - Win: "공연 평가" result panel (rank S..D, score, accuracy, judge counts, max combo).
//  - Tutorial: a big explanation card (left-middle, progress bar, "Enter 바로 시작") before each practice.
//  - Centre: count-in / banners with a pop, the opponent's name card on the left, retry hint.
//  - Full-screen hit flash and a red vignette when Leon is hurt.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BBFightHUD.generated.h"

class ABBBeatFight;
class UBorder;
class UCanvasPanel;
class UOverlay;
class USizeBox;
class UTextBlock;

UCLASS()
class ASSET_TEST_API UBBFightHUD : public UUserWidget
{
	GENERATED_BODY()

public:
	TWeakObjectPtr<ABBBeatFight> Fight;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	void Build();

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> RootCanvas;

	// Leon
	UPROPERTY(Transient) TObjectPtr<UBorder> PlayerPanel;
	UPROPERTY(Transient) TObjectPtr<USizeBox> PlayerFillSize;
	UPROPERTY(Transient) TObjectPtr<USizeBox> PlayerTrailSize;
	UPROPERTY(Transient) TObjectPtr<UBorder> PlayerFill;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PlayerValue;
	UPROPERTY(Transient) TArray<TObjectPtr<USizeBox>> MeterSizes;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> MeterSegs;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> EchoPips;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EchoLabel;

	// Tutorial cue card
	UPROPERTY(Transient) TObjectPtr<UBorder> TutPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TutStep;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TutTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TutHint;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TutCount;
	UPROPERTY(Transient) TObjectPtr<class UHorizontalBox> TutKeysRow;
	UPROPERTY(Transient) TObjectPtr<class UHorizontalBox> TutDotsRow;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> TutKeyBoxes;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> TutKeyTexts;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> TutDotBoxes;
	FString TutKeysShown;
	FString TutTitleShown;
	float TutSlide = 0.f;

	// Opponent / progress
	UPROPERTY(Transient) TObjectPtr<UBorder> BossPanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> BossFrame;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BossName;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BossSection;
	UPROPERTY(Transient) TObjectPtr<USizeBox> BossFillSize;
	UPROPERTY(Transient) TObjectPtr<USizeBox> BossTrailSize;
	UPROPERTY(Transient) TObjectPtr<UBorder> BossFill;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BossValue;

	// BREAK gauge (bottom-right)
	UPROPERTY(Transient) TObjectPtr<UBorder> GaugePanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> GaugeFrame;
	UPROPERTY(Transient) TObjectPtr<USizeBox> GaugeFillSize;
	UPROPERTY(Transient) TObjectPtr<USizeBox> GaugeTrailSize;
	UPROPERTY(Transient) TObjectPtr<UBorder> GaugeFill;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> GaugeValue;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> GaugeHint;
	UPROPERTY(Transient) TObjectPtr<UBorder> GaugeKey;
	float GaugeShown = 0.f;
	// E (cooldown) and R (ENCORE, unlocked after 3 beat breaks) under the gauge
	UPROPERTY(Transient) TObjectPtr<UBorder> SkillEKey;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SkillEText;
	UPROPERTY(Transient) TObjectPtr<USizeBox> SkillEFill;
	UPROPERTY(Transient) TObjectPtr<UBorder> UltKey;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> UltText;
	// (2026-12-07 home) rows hidden while E is off / R not taught yet; the controls line follows what is open
	UPROPERTY(Transient) TObjectPtr<class UHorizontalBox> SkillERow;
	UPROPERTY(Transient) TObjectPtr<class UHorizontalBox> UltRow;
	UPROPERTY(Transient) TObjectPtr<class UHorizontalBox> GaugeKeyRow;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ControlsText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> UltKeyText;
	/** (2026-12-08) Wordless order hint in the R row: [Q] ▶ [R] (R is the note after the Q note of a BEAT BREAK). */
	UPROPERTY(Transient) TObjectPtr<UBorder> UltChainQ;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> UltChainArrow;
	/** Seconds the R reveal stamp takes (it pops at the R slot itself, never over the middle of the screen). */
	static constexpr float UltStampEnd = 1.3f;
	// (2026-12-08) R reveal stamp: a big glowing R key slams in the middle, a ring bursts, then it flies to its slot.
	UPROPERTY(Transient) TObjectPtr<class UOverlay> RStamp;
	UPROPERTY(Transient) TObjectPtr<UBorder> RStampKey;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RStampLetter;
	UPROPERTY(Transient) TObjectPtr<UBorder> RStampRing;
	UPROPERTY(Transient) TObjectPtr<USizeBox> RStampRingSize;
	UPROPERTY(Transient) TObjectPtr<UBorder> RStampRing2;
	UPROPERTY(Transient) TObjectPtr<USizeBox> RStampRing2Size;
	UPROPERTY(Transient) TObjectPtr<class UCanvasPanelSlot> RStampSlot;

	// Score (top-right)
	UPROPERTY(Transient) TObjectPtr<UBorder> ScorePanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ScoreValue;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ScoreCounts;
	float ScoreShown = 0.f;

	// BEAT BREAK notes (rings on the opponent's body)
	UPROPERTY(Transient) TArray<TObjectPtr<UOverlay>> NoteRoots;
	UPROPERTY(Transient) TArray<TObjectPtr<class UCanvasPanelSlot>> NoteSlots;
	UPROPERTY(Transient) TArray<TObjectPtr<USizeBox>> NoteApproachSizes;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> NoteApproach;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> NoteTarget;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> NoteKeys;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> NoteJudges;

	// Result ("공연 평가")
	UPROPERTY(Transient) TObjectPtr<UBorder> ResultPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultRank;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultScore;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultLines;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultHint;

	// Tutorial explanation card (big, while the robot stands still)
	UPROPERTY(Transient) TObjectPtr<UBorder> ExPanel;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ExStep;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ExTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ExBody;
	UPROPERTY(Transient) TObjectPtr<class UHorizontalBox> ExKeysRow;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> ExKeyBoxes;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> ExKeyTexts;
	UPROPERTY(Transient) TObjectPtr<USizeBox> ExBarSize;
	FString ExKeysShown;
	FString ExTitleShown;
	float ExSlide = 0.f;

	// Centre
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CenterText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CenterSub;
	UPROPERTY(Transient) TObjectPtr<UBorder> NameCard;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CardTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CardBig;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> CardName;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> RetryText;

	// Screen effects
	UPROPERTY(Transient) TObjectPtr<UBorder> FlashBox;
	UPROPERTY(Transient) TObjectPtr<UBorder> HurtEdge;
	UPROPERTY(Transient) TObjectPtr<UBorder> HurtEdgeSoft;

	float PlayerShown = 1.f;
	float PlayerTrail = 1.f;
	float BossShown = 1.f;
	float BossTrail = 1.f;
	float Alpha = 0.f;
	FString LastCenter;
	float PrevPulse = 0.f;
	int32 BeatSeed = 0;

	void TickMeter(const ABBBeatFight* F, float Dt, bool bBars);
	void TickTutorial(const ABBBeatFight* F, float Dt);
	void TickGaugeAndScore(const ABBBeatFight* F, float Dt, bool bBars);
	void TickBreakNotes(const ABBBeatFight* F);
	/** (2026-12-08) Hidden R reveal: big key slams in at the centre, rings burst, it pulses, then flies into the R slot. */
	void TickUltStamp(const ABBBeatFight* F, float Age);
	void TickResult(const ABBBeatFight* F);
	void RebuildKeys(class UHorizontalBox* Row, const TArray<FString>& Keys, TArray<TObjectPtr<UBorder>>& Boxes, TArray<TObjectPtr<UTextBlock>>& Texts, int32 FontSize);
	void TickKeys(const ABBBeatFight* F, const TArray<FString>& Keys, TArray<TObjectPtr<UBorder>>& Boxes, TArray<TObjectPtr<UTextBlock>>& Texts);
};
// [AI] 끝
