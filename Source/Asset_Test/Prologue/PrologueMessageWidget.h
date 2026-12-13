// [AI: Claude, ChatGPT] 시작 - 프롤로그 메시지 위젯 코드 초안 생성 후 팀원이 수정
#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "PrologueMessageWidget.generated.h"
class UButton; class UTextBlock; class UProgressBar; class UAudioComponent; class USoundBase; class UBorder;
UCLASS(Blueprintable)
class ASSET_TEST_API UPrologueMessageWidget : public UUserWidget
{
 GENERATED_BODY()
public:
 UFUNCTION(BlueprintCallable) void PlayAttachment();
 UFUNCTION(BlueprintCallable) void ConfirmMessage();
 UFUNCTION(BlueprintPure) FString GetSequenceState() const { return SequenceState; }
 /** Play the message-received sound 0.5 s after opening (off when the title already played it). */
 bool bPlayNotify=true;
 /** After closing, show the widget's own objective text (the test map). Off in the game: the story HUD shows it. */
 bool bShowOwnObjective=true;
protected:
 virtual TSharedRef<SWidget> RebuildWidget() override;
 virtual void NativeConstruct() override;
 virtual void NativeDestruct() override;
 virtual void NativeTick(const FGeometry& Geometry,float DeltaTime) override;
 virtual FReply NativeOnKeyDown(const FGeometry& Geometry,const FKeyEvent& Event) override;
private:
 void BuildScreen();
 void FinishClose();
 UFUNCTION() void AttachmentFinished();
 UFUNCTION() void ReplayAttachment();
 UPROPERTY() UButton* PlayButton;
 UPROPERTY() UButton* ConfirmButton;
 UPROPERTY() UButton* ReplayButton;
 UPROPERTY() UTextBlock* StatusText;
 UPROPERTY() UTextBlock* PlayLabel;
 UPROPERTY() UTextBlock* DialogueText;
 UPROPERTY() UTextBlock* ConfirmLabel;
 UPROPERTY() UProgressBar* Progress;
 UPROPERTY() UBorder* Phone;
 UPROPERTY() UAudioComponent* Playback;
 UPROPERTY() USoundBase* AttachmentSound;
 UPROPERTY() USoundBase* NotifySound;
 UPROPERTY() USoundBase* ClickSound;
 FString SequenceState=TEXT("Waiting");
 FString Dialogue=TEXT("이브… 이브가 살아 있었어?!");
 float Elapsed=0; float PhaseTime=0; float AttachmentDuration=7.2f;
 int32 Revealed=0;
 bool Notified=false;
};
// [AI] 끝
