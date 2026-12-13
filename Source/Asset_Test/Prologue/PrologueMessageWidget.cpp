// [AI: Claude, ChatGPT] 시작 - 프롤로그 메시지 위젯 코드 초안 생성 후 팀원이 수정
#include "PrologueMessageWidget.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Border.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Components/TextBlock.h"
#include "Components/Button.h"
#include "Components/ProgressBar.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundBase.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"
#include "Styling/CoreStyle.h"
#include "Input/Reply.h"
#include "InputCoreTypes.h"

void UPrologueMessageWidget::BuildScreen()
{
 auto* Root=WidgetTree->ConstructWidget<UCanvasPanel>(); WidgetTree->RootWidget=Root;
 auto* Back=WidgetTree->ConstructWidget<UBorder>(); Back->SetBrushColor(FLinearColor(0.003f,0.005f,0.012f,1));
 auto* BS=Root->AddChildToCanvas(Back); BS->SetAnchors(FAnchors(0,0,1,1)); BS->SetOffsets(FMargin(0));
 auto* Scale=WidgetTree->ConstructWidget<UScaleBox>(); Scale->SetStretch(EStretch::ScaleToFit);
 auto* SS=Root->AddChildToCanvas(Scale); SS->SetAnchors(FAnchors(0,0,1,1)); SS->SetOffsets(FMargin(20,20,20,20));
 auto* Size=WidgetTree->ConstructWidget<USizeBox>(); Size->SetWidthOverride(580); Size->SetHeightOverride(850); Scale->AddChild(Size);
 Phone=WidgetTree->ConstructWidget<UBorder>(); Phone->SetBrushColor(FLinearColor(0.018f,0.027f,0.049f,1)); Phone->SetPadding(FMargin(40,30)); Size->AddChild(Phone);
 auto* Column=WidgetTree->ConstructWidget<UVerticalBox>(); Phone->AddChild(Column);
 const FLinearColor White(.86f,.9f,.98f,1), Muted(.35f,.43f,.57f,1), Cyan(.20f,.74f,1,1);
 auto Text=[&](const FString& S,int32 Font,FLinearColor Color,float Bottom)->UTextBlock* {
  auto* T=WidgetTree->ConstructWidget<UTextBlock>(); T->SetText(FText::FromString(S)); T->SetFont(FCoreStyle::GetDefaultFontStyle("Regular",Font)); T->SetColorAndOpacity(FSlateColor(Color)); T->SetAutoWrapText(true);
  auto* Slot=Column->AddChildToVerticalBox(T); Slot->SetPadding(FMargin(0,0,0,Bottom)); return T; };
 Text(TEXT("ECHO  /  PRIVATE MESSAGE"),13,Cyan,34);
 Text(TEXT("알 수 없는 발신자"),30,White,10);
 Text(TEXT("수신된 메시지  ·  지금"),14,Muted,32);
 auto* Bubble=WidgetTree->ConstructWidget<UBorder>(); Bubble->SetBrushColor(FLinearColor(.035f,.055f,.09f,1)); Bubble->SetPadding(FMargin(24));
 auto* Message=WidgetTree->ConstructWidget<UTextBlock>(); Message->SetText(FText::FromString(TEXT("3년 전 그날 끝내지 못한\n공연의 곡이 있어.\n\n공연장으로 와서 완성시키자."))); Message->SetFont(FCoreStyle::GetDefaultFontStyle("Regular",23)); Message->SetColorAndOpacity(FSlateColor(White)); Message->SetAutoWrapText(true); Bubble->AddChild(Message);
 Column->AddChildToVerticalBox(Bubble)->SetPadding(FMargin(0,0,0,28));
 auto Button=[&](UButton*& B,UTextBlock*& Label,const FString& S,FLinearColor Color)->void {
  B=WidgetTree->ConstructWidget<UButton>(); B->SetBackgroundColor(Color);
  auto* Box=WidgetTree->ConstructWidget<USizeBox>(); Box->SetHeightOverride(64); B->AddChild(Box);
  Label=WidgetTree->ConstructWidget<UTextBlock>(); Label->SetText(FText::FromString(S)); Label->SetFont(FCoreStyle::GetDefaultFontStyle("Regular",20)); Label->SetColorAndOpacity(FSlateColor(White)); Label->SetJustification(ETextJustify::Center); Box->AddChild(Label);
  Column->AddChildToVerticalBox(B)->SetPadding(FMargin(0,0,0,12)); };
 Button(PlayButton,PlayLabel,TEXT("재생  /  LAST_ENCORE.wav"),FLinearColor(.03f,.14f,.25f,1));
 PlayButton->OnClicked.AddDynamic(this,&UPrologueMessageWidget::PlayAttachment);
 Progress=WidgetTree->ConstructWidget<UProgressBar>(); Progress->SetFillColorAndOpacity(Cyan); Progress->SetPercent(0);
 auto* PSlot=Column->AddChildToVerticalBox(Progress); PSlot->SetPadding(FMargin(0,0,0,12));
 StatusText=Text(TEXT("첨부된 음원을 재생해 주세요."),14,Muted,24);
 DialogueText=Text(TEXT(""),23,White,16);
 UTextBlock* ReplayLabel;
 Button(ReplayButton,ReplayLabel,TEXT("다시 듣기"),FLinearColor(.04f,.055f,.08f,1)); ReplayButton->SetVisibility(ESlateVisibility::Collapsed); ReplayButton->OnClicked.AddDynamic(this,&UPrologueMessageWidget::ReplayAttachment);
 Button(ConfirmButton,ConfirmLabel,TEXT("음원 확인 후 계속"),FLinearColor(.03f,.14f,.25f,1)); ConfirmButton->SetIsEnabled(false); ConfirmButton->OnClicked.AddDynamic(this,&UPrologueMessageWidget::ConfirmMessage);
 Text(TEXT("ENTER 선택   ·   R 다시 듣기\nBEAT BREAKER  /  THE LAST ENCORE"),12,Muted,0);
}
TSharedRef<SWidget> UPrologueMessageWidget::RebuildWidget()
{
 if(!WidgetTree) WidgetTree=NewObject<UWidgetTree>(this,TEXT("WidgetTree"));
 BuildScreen();
 return Super::RebuildWidget();
}
void UPrologueMessageWidget::NativeConstruct()
{
 Super::NativeConstruct(); SetIsFocusable(true);
 AttachmentSound=LoadObject<USoundBase>(nullptr,TEXT("/Game/BeatBreaker/Prologue/Audio/S_LastEncore_Test.S_LastEncore_Test"));
 NotifySound=LoadObject<USoundBase>(nullptr,TEXT("/Game/BeatBreaker/Prologue/Audio/S_MessageReceived.S_MessageReceived"));
 ClickSound=LoadObject<USoundBase>(nullptr,TEXT("/Game/BeatBreaker/Prologue/Audio/S_FileClick.S_FileClick"));
 if(AttachmentSound) AttachmentDuration=AttachmentSound->GetDuration();
 if(auto* PC=GetOwningPlayer()) { PC->SetIgnoreMoveInput(true); PC->SetIgnoreLookInput(true); PC->bShowMouseCursor=true; FInputModeUIOnly Mode; Mode.SetWidgetToFocus(TakeWidget()); Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); PC->SetInputMode(Mode); }
 SetKeyboardFocus(); UE_LOG(LogTemp,Display,TEXT("PROLOGUE: Waiting"));
}
void UPrologueMessageWidget::PlayAttachment()
{
 if(SequenceState!=TEXT("Waiting")) return;
 if(!AttachmentSound) { StatusText->SetText(FText::FromString(TEXT("테스트 음원을 찾을 수 없습니다. 다시 시작해 주세요."))); return; }
 SequenceState=TEXT("Playing"); PhaseTime=0; PlayButton->SetIsEnabled(false); PlayLabel->SetText(FText::FromString(TEXT("재생 중  /  LAST_ENCORE.wav")));
 UGameplayStatics::PlaySound2D(this,ClickSound,.35f);
 Playback=UGameplayStatics::SpawnSound2D(this,AttachmentSound,.6f,1,0,nullptr,false,false);
 if(Playback) Playback->OnAudioFinished.AddDynamic(this,&UPrologueMessageWidget::AttachmentFinished); else { SequenceState=TEXT("Waiting"); PlayButton->SetIsEnabled(true); return; }
 UE_LOG(LogTemp,Display,TEXT("PROLOGUE: Playing"));
}
void UPrologueMessageWidget::AttachmentFinished()
{
 if(SequenceState!=TEXT("Playing")) return;
 SequenceState=TEXT("Dialogue"); PhaseTime=0; Revealed=0; Progress->SetPercent(1); PlayLabel->SetText(FText::FromString(TEXT("재생 완료  /  LAST_ENCORE.wav"))); StatusText->SetText(FText::FromString(TEXT("파일 끝부분이 손상되어 있습니다."))); UE_LOG(LogTemp,Display,TEXT("PROLOGUE: Dialogue"));
}
void UPrologueMessageWidget::ReplayAttachment()
{
 if(SequenceState!=TEXT("Ready")) return;
 SequenceState=TEXT("Waiting"); ConfirmButton->SetIsEnabled(false); ReplayButton->SetVisibility(ESlateVisibility::Collapsed); DialogueText->SetText(FText::GetEmpty()); Progress->SetPercent(0); PlayAttachment();
}
void UPrologueMessageWidget::ConfirmMessage()
{
 if(SequenceState!=TEXT("Ready")) return;
 SequenceState=TEXT("Closing"); PhaseTime=0; ConfirmButton->SetIsEnabled(false); ReplayButton->SetIsEnabled(false); UGameplayStatics::PlaySound2D(this,ClickSound,.3f); UE_LOG(LogTemp,Display,TEXT("PROLOGUE: Closing"));
}
void UPrologueMessageWidget::NativeTick(const FGeometry& G,float Dt)
{
 Super::NativeTick(G,Dt); Elapsed+=Dt; PhaseTime+=Dt;
 if(!Notified && Elapsed>.5f) { Notified=true; if(bPlayNotify) UGameplayStatics::PlaySound2D(this,NotifySound,.5f); }
 if(SequenceState==TEXT("Playing")) { Progress->SetPercent(FMath::Clamp(PhaseTime/AttachmentDuration,0.f,1.f)); StatusText->SetText(FText::FromString(PhaseTime<5.f ? TEXT("오래된 멜로디가 들려온다…") : TEXT("신호 손상  /  복원할 수 없는 구간"))); }
 if(SequenceState==TEXT("Dialogue")) {
  int32 Count=FMath::Min(Dialogue.Len(),FMath::FloorToInt(PhaseTime*16));
  if(Count!=Revealed) { Revealed=Count; DialogueText->SetText(FText::FromString(Dialogue.Left(Count))); }
  if(PhaseTime>Dialogue.Len()/16.f+1.0f) { SequenceState=TEXT("Ready"); ConfirmButton->SetIsEnabled(true); ConfirmLabel->SetText(FText::FromString(TEXT("확인  /  공연장으로"))); ReplayButton->SetVisibility(ESlateVisibility::Visible); ConfirmButton->SetKeyboardFocus(); UE_LOG(LogTemp,Display,TEXT("PROLOGUE: Ready")); }
 }
 if(SequenceState==TEXT("Closing")) { SetRenderOpacity(1.f-FMath::Clamp(PhaseTime/.9f,0.f,1.f)); if(PhaseTime>=.9f) FinishClose(); }
}
void UPrologueMessageWidget::FinishClose()
{
 SequenceState=TEXT("Complete");
 if(auto* PC=GetOwningPlayer()) { PC->SetIgnoreMoveInput(false); PC->SetIgnoreLookInput(false); PC->bShowMouseCursor=false; PC->SetInputMode(FInputModeGameOnly()); PC->SetViewTargetWithBlend(PC->GetPawn(),.5f); }
 UE_LOG(LogTemp,Display,TEXT("PROLOGUE: Complete; player control restored"));
 auto* Root=Cast<UCanvasPanel>(WidgetTree->RootWidget); Root->ClearChildren();
 if(!bShowOwnObjective) { SetVisibility(ESlateVisibility::Collapsed); return; }
 auto* Objective=WidgetTree->ConstructWidget<UTextBlock>(); Objective->SetText(FText::FromString(TEXT("공연장 안으로 들어가세요\nWASD 이동  /  마우스 시점"))); Objective->SetFont(FCoreStyle::GetDefaultFontStyle("Regular",22)); Objective->SetColorAndOpacity(FSlateColor(FLinearColor::White)); Objective->SetShadowOffset(FVector2D(1,2)); Objective->SetShadowColorAndOpacity(FLinearColor::Black);
 auto* S=Root->AddChildToCanvas(Objective); S->SetPosition(FVector2D(40,40)); S->SetSize(FVector2D(650,100)); SetRenderOpacity(1); SetVisibility(ESlateVisibility::HitTestInvisible);
}
void UPrologueMessageWidget::NativeDestruct()
{
 if(Playback) { Playback->OnAudioFinished.RemoveAll(this); Playback->Stop(); Playback->DestroyComponent(); }
 Super::NativeDestruct();
}
FReply UPrologueMessageWidget::NativeOnKeyDown(const FGeometry& G,const FKeyEvent& E)
{
 if(E.GetKey()==EKeys::Enter || E.GetKey()==EKeys::SpaceBar) { if(SequenceState==TEXT("Waiting")) PlayAttachment(); else if(SequenceState==TEXT("Ready")) ConfirmMessage(); return FReply::Handled(); }
 if(E.GetKey()==EKeys::R && SequenceState==TEXT("Ready")) { ReplayAttachment(); return FReply::Handled(); }
 return Super::NativeOnKeyDown(G,E);
}
// [AI] 끝
