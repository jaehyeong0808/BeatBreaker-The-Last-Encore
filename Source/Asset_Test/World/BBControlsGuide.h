// BeatBreaker controls guide (2026-12-05), 흐름 3 "공연장 입구까지 걸어가며 이동과 카메라 시점 조작을 익힌다".
// Bottom-left of the screen, two cue cards: [W][A][S][D] 이동 and [마우스] 카메라.
//  - The key caps light up while they are actually pressed (the mouse cap while the camera turns).
//  - Each card has a bar that fills only by doing it (walk MoveGoal units / turn the camera LookGoal degrees),
//    then shows 완료; when both are done the guide slides out and DoneFlag is set.
//  - While a beat clock runs the caps breathe with the beat.
// It waits until the player really has control (no locked lines / shots / hidden HUD / ignored move input).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Blueprint/UserWidget.h"
#include "BBControlsGuide.generated.h"

class UBorder;
class USizeBox;
class UTextBlock;
class UCanvasPanel;

UCLASS()
class ASSET_TEST_API UBBControlsGuideWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** 0..1 progress of each card, Done ages (< 0 = not done), overall alpha. */
	float MoveProgress = 0.f;
	float LookProgress = 0.f;
	bool bLooking = false;
	float BeatPulse = 0.f;
	float Show = 0.f;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	void Build();
	UBorder* MakeCap(class UPanelWidget* Parent, const FString& Label, float W);

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> RootCanvas;
	UPROPERTY(Transient) TObjectPtr<UBorder> Panel;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> MoveCaps;   // W A S D
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> MoveCapTexts;
	UPROPERTY(Transient) TObjectPtr<UBorder> MouseCap;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MouseCapText;
	UPROPERTY(Transient) TObjectPtr<USizeBox> MoveFill;
	UPROPERTY(Transient) TObjectPtr<USizeBox> LookFill;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MoveState;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LookState;
};

UCLASS()
class ASSET_TEST_API ABBControlsGuide : public AActor
{
	GENERATED_BODY()

public:
	ABBControlsGuide();
	virtual void Tick(float DeltaSeconds) override;

	/** Shown only once this flag is set (empty = as soon as the player has control). */
	UPROPERTY(EditAnywhere, Category = "Controls Guide")
	FName RequiredFlag;

	/** Set when both cards are done. The guide never shows again once it is set. */
	UPROPERTY(EditAnywhere, Category = "Controls Guide")
	FName DoneFlag = TEXT("controls_learned");

	UPROPERTY(EditAnywhere, Category = "Controls Guide")
	float MoveGoal = 450.f;

	UPROPERTY(EditAnywhere, Category = "Controls Guide")
	float LookGoal = 120.f;

	/** Seconds of control before the guide appears. */
	UPROPERTY(EditAnywhere, Category = "Controls Guide")
	float StartDelay = 0.8f;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	UPROPERTY(Transient) TObjectPtr<UBBControlsGuideWidget> Widget;
	float ControlTime = 0.f;
	float Moved = 0.f;
	float Looked = 0.f;
	float DoneTime = -1.f;
	bool bFinished = false;
	FVector LastPos = FVector::ZeroVector;
	FRotator LastRot = FRotator::ZeroRotator;
	bool bHaveLast = false;
};
