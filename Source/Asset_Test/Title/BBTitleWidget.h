// BeatBreaker title screen (BeatBreaker_흐름.txt 1. 로비 화면): dark venue behind, title, 게임 시작 / 설정 / 종료.
// Built in C++ like the phone message widget. Keyboard (arrows / WASD, Enter / Space / F, Esc) and mouse (hover + click).
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BBTitleWidget.generated.h"

class ABBTitleDirector;
class UBorder;
class USizeBox;
class UTextBlock;
class UVerticalBox;
class USoundBase;

UCLASS()
class ASSET_TEST_API UBBTitleWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	TWeakObjectPtr<ABBTitleDirector> Director;

	/** Beat phase 0..1 inside the current beat and the beat number in the loop (beat % 4 == 0 is a downbeat). */
	void SetBeat(float Phase, int32 BeatIndex);

	/** Fade the whole screen out (after 게임 시작). */
	void FadeOut(float Time);

	/** For automated tests: 0 = start, 1 = settings, 2 = quit. */
	UFUNCTION(BlueprintCallable, Category = "BeatBreaker|Title")
	void Activate(int32 Index);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& Geometry, float DeltaTime) override;
	virtual FReply NativeOnKeyDown(const FGeometry& Geometry, const FKeyEvent& Event) override;
	virtual FReply NativeOnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override;

private:
	void BuildScreen();
	void Select(int32 Index, bool bSound);
	void Refresh();
	void Adjust(int32 Dir);
	void ShowSettings(bool bShow);
	int32 RowUnder(const FVector2D& ScreenPos) const;

	UPROPERTY() TArray<TObjectPtr<UBorder>> Rows;
	UPROPERTY() TArray<TObjectPtr<UBorder>> Markers;
	UPROPERTY() TArray<TObjectPtr<UTextBlock>> Labels;
	UPROPERTY() TArray<TObjectPtr<UTextBlock>> Values;
	UPROPERTY() TArray<TObjectPtr<USizeBox>> MarkerSizes;
	UPROPERTY() TObjectPtr<UTextBlock> MenuTitle;
	UPROPERTY() TObjectPtr<UTextBlock> Hint;
	// 2026-12-06 look: glitching title, beat meter, equalizer, scanlines, beat flash.
	UPROPERTY() TObjectPtr<UTextBlock> Kicker;
	UPROPERTY() TObjectPtr<UTextBlock> TitleMain;
	UPROPERTY() TObjectPtr<UTextBlock> GlitchA;
	UPROPERTY() TObjectPtr<UTextBlock> GlitchB;
	UPROPERTY() TObjectPtr<UTextBlock> Subtitle;
	UPROPERTY() TArray<TObjectPtr<UBorder>> BeatCells;
	UPROPERTY() TArray<TObjectPtr<UBorder>> EqBars;
	UPROPERTY() TArray<TObjectPtr<USizeBox>> EqSizes;
	UPROPERTY() TObjectPtr<UBorder> Flash;
	UPROPERTY() TObjectPtr<UBorder> RollBand;
	UPROPERTY() TObjectPtr<UTextBlock> NowPlaying;
	UPROPERTY() TObjectPtr<USoundBase> MoveSound;
	UPROPERTY() TObjectPtr<USoundBase> ConfirmSound;

	bool bSettings = false;
	bool bLocked = false;
	int32 Selected = 0;
	float Volume = 0.8f;
	bool bFullscreen = false;
	float Pulse = 0.f;
	float DownPulse = 0.f;
	int32 Beat = -1;
	FVector2D GlitchOffset = FVector2D::ZeroVector;
	float GlitchAmount = 0.f;
	float FlickerLeft = 0.f;
	TArray<float> EqTarget;
	TArray<float> EqHeight;
	float FadeTime = 0.f;
	float FadeLeft = -1.f;
	float Age = 0.f;
};
