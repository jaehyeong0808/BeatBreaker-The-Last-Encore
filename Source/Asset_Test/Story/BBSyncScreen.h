// [AI: Claude, ChatGPT] 시작 - 무대 동기화 스크린(기록 복원 진행 표시) 코드 초안 생성 후 팀원이 수정
// BeatBreaker: the big "ECHO MOTION SYNC" wall screen of the practice area (흐름 5, 2026-12-11).
// The rehearsal compares Rion's moves now with the motion signal left from the accident day:
//  - Standby   : power is back, waiting for the practice robot
//  - Sync      : two signals side by side (현재 동작 — 리온 / 사고 당일 동작 신호), a match meter and the record fragments
//  - Matched   : "동작 신호 일치 — 음성 기록 일부 복원" over the screen + the recovered voice as text
//  - Restored  : every fragment lined up, "음성 기록 일부 복원 완료"
//  - Playback  : a recovered voice file playing (사고 당일 음성 기록 / 최근 음성 메모 — 이브) with its text
//  - Transfer  : the files sent to Rion's phone
// The fight (ABBBeatFight::SyncScreen) feeds hits and the match; story lines switch it with FBBLine::ScreenCue.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Blueprint/UserWidget.h"
#include "BBSyncScreen.generated.h"

class UWidgetComponent;
class URectLightComponent;
class USoundBase;
struct FBBLine;

UENUM(BlueprintType)
enum class EBBSyncMode : uint8
{
	Off,
	Standby,
	Sync,
	Matched,
	Restored,
	Playback,
	Transfer
};

/** Everything the screen draws; the actor owns it, the widget reads it. */
struct FBBSyncScreenState
{
	EBBSyncMode Mode = EBBSyncMode::Off;
	float ModeTime = 0.f;
	float Clock = 0.f;
	float Match = 0.f;          // shown match 0..1 (eases to MatchTarget)
	float MatchTarget = 0.f;
	int32 Fragments = 0;        // lined-up record fragments
	int32 FragmentCount = 7;
	float Power = 0.f;          // screen brightness 0..1
	float BannerAge = -1.f;     // "동작 신호 일치" banner
	TArray<float> Live;         // scrolling live signal, newest last
	TArray<float> HitGlow;      // per sample: how much the past signal lights up there
	float PendingPulse = 0.f;
	float PulseEnv = 0.f;
	float Phase = 0.f;
	bool bPulseGood = false;
	FString Header;             // caption header (e.g. "사고 당일 음성 기록")
	FString Speaker;
	FString Text;
	FLinearColor Accent = FLinearColor(0.3f, 0.8f, 1.f, 1.f);
	float CaptionAge = -1.f;
	float PlayLength = 4.f;     // playback bar length
	FString PlayTitle;
	FString PlayMeta;
	FString TransferTitle;
	FString TransferDone;
	float TransferLength = 1.6f;
};

UCLASS()
class ASSET_TEST_API UBBSyncScreenWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	const FBBSyncScreenState* State = nullptr;

protected:
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
		FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;
};

UCLASS()
class ASSET_TEST_API ABBSyncScreen : public AActor
{
	GENERATED_BODY()

public:
	ABBSyncScreen();
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaSeconds) override;

	/** Screen size in the world (cm). The widget is drawn at 1600 x 900. */
	UPROPERTY(EditAnywhere, Category = "Sync Screen")
	FVector2D SizeCm = FVector2D(400.f, 225.f);

	/** The screen wakes up (Standby) when this flag is set. None = on from the start. */
	UPROPERTY(EditAnywhere, Category = "Sync Screen")
	FName PowerFlag = TEXT("aux_on");

	/** After this flag the screen shows the restored record (Restored) instead of Standby when the level loads. */
	UPROPERTY(EditAnywhere, Category = "Sync Screen")
	FName RestoredFlag = TEXT("rehearsal_done");

	/** Soft glow the screen throws into the room (candela at full brightness). */
	UPROPERTY(EditAnywhere, Category = "Sync Screen")
	float GlowIntensity = 6.f;

	UPROPERTY(EditAnywhere, Category = "Sync Screen")
	TObjectPtr<USoundBase> MatchSound;

	UPROPERTY(EditAnywhere, Category = "Sync Screen")
	TObjectPtr<USoundBase> TransferSound;

	UFUNCTION(BlueprintCallable, Category = "Sync Screen")
	void SetMode(EBBSyncMode NewMode);

	UFUNCTION(BlueprintPure, Category = "Sync Screen")
	EBBSyncMode GetMode() const { return S.Mode; }

	/** A hit by Rion: the live signal spikes; bGood (GOOD / PERFECT) lights the matching part of the old signal. */
	void PulseLive(float Strength, bool bGood);

	/** Match meter 0..1 and how many record fragments are lined up. */
	void SetMatch(float InMatch, int32 InFragments);

	/** "동작 신호 일치 — 음성 기록 일부 복원" over the screen. */
	UFUNCTION(BlueprintCallable, Category = "Sync Screen")
	void ShowMatchBanner();

	void ShowCaption(const FString& Header, const FString& Speaker, const FString& Text, const FLinearColor& Accent);
	void ClearCaption();

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, Category = "Sync Screen")
	TObjectPtr<USceneComponent> Root;

	UPROPERTY(VisibleAnywhere, Category = "Sync Screen")
	TObjectPtr<UWidgetComponent> Screen;

	UPROPERTY(VisibleAnywhere, Category = "Sync Screen")
	TObjectPtr<URectLightComponent> Glow;

private:
	void OnFlagChanged(FName Flag);
	void OnLine(const FBBLine& Line);
	void Bind();

	FBBSyncScreenState S;
	bool bBound = false;
};
// [AI] 끝
