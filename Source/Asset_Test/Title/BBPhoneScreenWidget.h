// The screen of Rion's phone in the opening cutscene (cutscene 01 "이브의 메시지", teammate's Blender file).
// Drawn on the 3D phone through a widget component (640 x 1110 px = the 6.4 x 11.1 cm display).
// Screens follow the teammate's text: 이브 / 새 메시지 -> message + LAST_ENCORE.wav -> 첨부 음성 / 재생 중 -> [ 확인 ].
// The damaged end of the file is heard only (the sound itself breaks into noise); the screen just plays it to the end.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "BBPhoneScreenWidget.generated.h"

class UBorder;
class UCanvasPanel;
class UTextBlock;
class USizeBox;

UENUM()
enum class EBBPhoneScreen : uint8
{
	Off,
	Notify,     // lock screen + "이브 / 새 메시지" notification
	Message,    // the message and the attachment
	Playing,    // 첨부 음성 / 재생 중
	Confirm,    // message (file played to the end) + [ F 확인 ]
	Done        // after 확인: the screen dims
};

UCLASS()
class ASSET_TEST_API UBBPhoneScreenWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetScreen(EBBPhoneScreen InScreen);
	EBBPhoneScreen GetScreen() const { return Screen; }

	/** Attachment playback progress 0..1. */
	void SetPlayback(float InProgress);

	/** Finger on the attachment (Message screen) - the card lights up. */
	void TapAttachment();

	void PressConfirm();

	/** 0..1 brightness of the whole screen (fades in when it wakes up, out when the phone goes down). */
	void SetBrightness(float B) { Brightness = B; }


protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	void Build();
	void Refresh();

	EBBPhoneScreen Screen = EBBPhoneScreen::Off;
	float ScreenTime = 0.f;
	float Clock = 0.f;
	float Progress = 0.f;
	float Brightness = 1.f;
	float TapTime = -10.f;
	float PressTime = -10.f;

	UPROPERTY(Transient) TObjectPtr<UCanvasPanel> Root;
	UPROPERTY(Transient) TObjectPtr<UBorder> Background;
	UPROPERTY(Transient) TObjectPtr<UBorder> Glow;
	UPROPERTY(Transient) TObjectPtr<UBorder> Dimmer;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> StatusClock;
	UPROPERTY(Transient) TObjectPtr<UWidget> LockPanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> NotifyCard;
	UPROPERTY(Transient) TObjectPtr<UWidget> ChatPanel;
	UPROPERTY(Transient) TObjectPtr<UBorder> Bubble;
	UPROPERTY(Transient) TObjectPtr<UBorder> AttachCard;
	UPROPERTY(Transient) TObjectPtr<UBorder> PlayDisc;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PlayGlyph;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> AttachTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> AttachSub;
	UPROPERTY(Transient) TObjectPtr<UWidget> WaveRow;
	UPROPERTY(Transient) TArray<TObjectPtr<USizeBox>> WaveBars;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> WaveFills;
	UPROPERTY(Transient) TObjectPtr<USizeBox> ProgressFill;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TimeText;
	UPROPERTY(Transient) TObjectPtr<UBorder> ConfirmButton;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ConfirmLabel;
	UPROPERTY(Transient) TObjectPtr<UBorder> ConfirmKey;
};
