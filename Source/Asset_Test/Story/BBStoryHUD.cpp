#include "Story/BBStoryHUD.h"

#include "Story/BBInteractSpot.h"
#include "Story/BBObjectiveMarker.h"
#include "Story/BBStorySubsystem.h"
#include "World/BBRadioPortrait.h"
#include "Components/Image.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Blueprint/WidgetLayoutLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Engine/Texture.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/GameInstance.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FLinearColor White(0.90f, 0.92f, 0.97f, 1.f);
	const FLinearColor Muted(0.45f, 0.50f, 0.60f, 1.f);
	const FLinearColor Cyan(0.25f, 0.75f, 1.f, 1.f);
	const FLinearColor Amber(1.f, 0.62f, 0.22f, 1.f);
	const FLinearColor Violet(0.72f, 0.45f, 1.f, 1.f);
	const FLinearColor Green(0.35f, 1.f, 0.55f, 1.f);
	const FLinearColor Yellow(1.f, 0.86f, 0.45f, 1.f);
	const FLinearColor Red(1.f, 0.36f, 0.30f, 1.f);

	// Beat guide geometry (canvas units).
	constexpr float GuideW = 760.f;
	constexpr float GuideH = 120.f;
	constexpr float RailY = 56.f;
	constexpr float BeatSpacing = 84.f;   // pixels per beat on each side of the ring
	constexpr int32 BeatsAhead = 4;
	constexpr float RingSize = 48.f;
	constexpr float BarW = 560.f;

	struct FStyleInfo
	{
		FLinearColor Accent;
		FLinearColor TextColor;
		const TCHAR* DefaultTag;
		float RevealSpeed;   // chars / s, 0 = at once
		bool bNoise;
	};

	FStyleInfo GetStyleInfo(EBBLineStyle Style)
	{
		switch (Style)
		{
		case EBBLineStyle::PastRecord: return { Amber, FLinearColor(1.f, 0.88f, 0.72f, 1.f), TEXT("복원된 음성  ·  사고 당일 기록"), 26.f, true };
		case EBBLineStyle::RecentMemo: return { Violet, FLinearColor(0.90f, 0.84f, 1.f, 1.f), TEXT("최근 음성 메모"), 34.f, false };
		case EBBLineStyle::Radio:      return { Green, White, TEXT("무전"), 0.f, false };
		case EBBLineStyle::Machine:    return { Cyan, FLinearColor(0.78f, 0.92f, 1.f, 1.f), TEXT("ECHO 시스템 음성"), 48.f, false };
		case EBBLineStyle::System:     return { Yellow, Yellow, TEXT(""), 0.f, false };
		case EBBLineStyle::LiveLink:   return { Violet, White, TEXT("실시간 연결"), 0.f, false };
		case EBBLineStyle::Record:     return { Cyan, White, TEXT("기록 확인"), 0.f, false };
		default:                       return { Cyan, White, TEXT(""), 0.f, false };
		}
	}

	UTextBlock* MakeText(UWidgetTree* Tree, int32 Size, const FLinearColor& Color, const TCHAR* Typeface = TEXT("Regular"))
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>();
		T->SetFont(FCoreStyle::GetDefaultFontStyle(Typeface, Size));
		T->SetColorAndOpacity(FSlateColor(Color));
		T->SetShadowOffset(FVector2D(1.f, 1.5f));
		T->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.85f));
		return T;
	}

	UBorder* MakeBox(UWidgetTree* Tree, const FLinearColor& Color)
	{
		UBorder* B = Tree->ConstructWidget<UBorder>();
		B->SetBrushColor(Color);
		B->SetPadding(FMargin(0.f));
		return B;
	}

	USizeBox* Sized(UWidgetTree* Tree, UWidget* Child, float W, float H)
	{
		USizeBox* S = Tree->ConstructWidget<USizeBox>();
		if (W > 0.f) { S->SetWidthOverride(W); }
		if (H > 0.f) { S->SetHeightOverride(H); }
		if (Child) { S->AddChild(Child); }
		return S;
	}

	FSlateBrush RoundBrush(const FLinearColor& Fill, const FLinearColor& Outline, float Radius, float Width)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(Radius, Radius, Radius, Radius), FSlateColor(Outline), Width);
		return B;
	}

	UCanvasPanelSlot* Place(UCanvasPanel* Canvas, UWidget* W, const FVector2D& Anchor, const FVector2D& Align, const FVector2D& Pos)
	{
		UCanvasPanelSlot* S = Canvas->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(Anchor.X, Anchor.Y));
		S->SetAlignment(Align);
		S->SetPosition(Pos);
		S->SetAutoSize(true);
		return S;
	}

	float Smooth01(float X)
	{
		X = FMath::Clamp(X, 0.f, 1.f);
		return X * X * (3.f - 2.f * X);
	}
}

UBBStorySubsystem* UBBStoryHUD::GetStory() const
{
	UGameInstance* GI = GetGameInstance();
	return GI ? GI->GetSubsystem<UBBStorySubsystem>() : nullptr;
}

TSharedRef<SWidget> UBBStoryHUD::RebuildWidget()
{
	if (!WidgetTree)
	{
		WidgetTree = NewObject<UWidgetTree>(this, TEXT("WidgetTree"));
	}
	if (!WidgetTree->RootWidget)
	{
		Build();
	}
	return Super::RebuildWidget();
}

void UBBStoryHUD::Build()
{
	UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>();
	WidgetTree->RootWidget = Root;

	// ---- Flashback: letterbox bars + caption, under everything else ----
	for (int32 i = 0; i < 2; ++i)
	{
		UBorder* Bar = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 1.f));
		UCanvasPanelSlot* S = Root->AddChildToCanvas(Bar);
		S->SetAnchors(i == 0 ? FAnchors(0.f, 0.f, 1.f, 0.f) : FAnchors(0.f, 1.f, 1.f, 1.f));
		S->SetAlignment(FVector2D(0.f, i == 0 ? 0.f : 1.f));
		S->SetOffsets(FMargin(0.f, 0.f, 0.f, 0.f));
		Bar->SetVisibility(ESlateVisibility::Collapsed);
		(i == 0 ? FlashbackBarTop : FlashbackBarBottom) = Bar;
	}
	FlashbackCaption = MakeText(WidgetTree, 17, FLinearColor(1.f, 0.82f, 0.58f, 1.f), TEXT("Bold"));
	FlashbackCaption->SetText(FText::FromString(TEXT("회상  ·  사고 당일, 마지막 공연")));
	Place(Root, FlashbackCaption, FVector2D(0.f, 0.f), FVector2D(0.f, 0.f), FVector2D(48.f, 30.f));
	FlashbackCaption->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Objective marker: a diamond over the goal + label/distance under it (positioned every tick) ----
	{
		UVerticalBox* MarkerBox = WidgetTree->ConstructWidget<UVerticalBox>();
		MarkerDiamond = MakeBox(WidgetTree, Cyan);
		MarkerDiamond->SetBrush(RoundBrush(FLinearColor(0.25f, 0.75f, 1.f, 0.85f), FLinearColor(1.f, 1.f, 1.f, 0.9f), 3.f, 2.f));
		MarkerDiamond->SetRenderTransformAngle(45.f);
		MarkerBox->AddChildToVerticalBox(Sized(WidgetTree, MarkerDiamond, 18.f, 18.f))->SetHorizontalAlignment(HAlign_Center);
		MarkerText = MakeText(WidgetTree, 15, White, TEXT("Bold"));
		MarkerText->SetJustification(ETextJustify::Center);
		UVerticalBoxSlot* TextSlot = MarkerBox->AddChildToVerticalBox(MarkerText);
		TextSlot->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
		TextSlot->SetHorizontalAlignment(HAlign_Center);
		MarkerRoot = MarkerBox;
		Place(Root, MarkerBox, FVector2D(0.f, 0.f), FVector2D(0.5f, 0.15f), FVector2D(-500.f, -500.f));
		MarkerBox->SetVisibility(ESlateVisibility::Collapsed);
	}

	// ---- Objective tracker, top-left: [bar][CUE 05 · 목표 / text] ----
	ObjectivePanel = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.38f));
	UHorizontalBox* ObjRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	ObjectivePanel->AddChild(ObjRow);
	ObjectiveBar = MakeBox(WidgetTree, Cyan);
	ObjRow->AddChildToHorizontalBox(Sized(WidgetTree, ObjectiveBar, 3.f, 0.f))->SetVerticalAlignment(VAlign_Fill);
	UVerticalBox* ObjBox = WidgetTree->ConstructWidget<UVerticalBox>();
	ObjRow->AddChildToHorizontalBox(ObjBox)->SetPadding(FMargin(16.f, 9.f, 24.f, 11.f));
	UHorizontalBox* ObjHead = WidgetTree->ConstructWidget<UHorizontalBox>();
	ObjBox->AddChildToVerticalBox(ObjHead)->SetPadding(FMargin(0.f, 0.f, 0.f, 2.f));
	ObjectiveCueText = MakeText(WidgetTree, 13, Cyan, TEXT("Bold"));
	ObjHead->AddChildToHorizontalBox(ObjectiveCueText);
	ObjectiveStateText = MakeText(WidgetTree, 13, Muted);
	ObjHead->AddChildToHorizontalBox(ObjectiveStateText)->SetPadding(FMargin(10.f, 0.f, 0.f, 0.f));
	ObjectiveText = MakeText(WidgetTree, 22, White);
	ObjBox->AddChildToVerticalBox(ObjectiveText);
	Place(Root, ObjectivePanel, FVector2D(0.f, 0.f), FVector2D(0.f, 0.f), FVector2D(40.f, 36.f));
	ObjectivePanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Objective banner (new cue), upper centre ----
	BannerPanel = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.02f, 0.58f));
	UVerticalBox* BannerBox = WidgetTree->ConstructWidget<UVerticalBox>();
	BannerPanel->AddChild(BannerBox);
	BannerBox->AddChildToVerticalBox(Sized(WidgetTree, MakeBox(WidgetTree, Cyan), 0.f, 2.f));
	BannerHeader = MakeText(WidgetTree, 15, Cyan, TEXT("Bold"));
	BannerHeader->SetJustification(ETextJustify::Center);
	BannerBox->AddChildToVerticalBox(BannerHeader)->SetPadding(FMargin(70.f, 12.f, 70.f, 4.f));
	BannerText = MakeText(WidgetTree, 30, White, TEXT("Bold"));
	BannerText->SetJustification(ETextJustify::Center);
	BannerBox->AddChildToVerticalBox(BannerText)->SetPadding(FMargin(70.f, 0.f, 70.f, 14.f));
	BannerBox->AddChildToVerticalBox(Sized(WidgetTree, MakeBox(WidgetTree, FLinearColor(Cyan.R, Cyan.G, Cyan.B, 0.35f)), 0.f, 1.f));
	Place(Root, BannerPanel, FVector2D(0.5f, 0.2f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	BannerPanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Beat performance bar (top centre) and beat guide (bottom centre) ----
	BuildSession(Root);
	BuildBeatGuide(Root);

	// ---- Record screen (terminal data), centre. Below the subtitle so comments on a record play over it. ----
	RecordBackdrop = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.01f, 0.55f));
	UCanvasPanelSlot* BackdropSlot = Root->AddChildToCanvas(RecordBackdrop);
	BackdropSlot->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	BackdropSlot->SetOffsets(FMargin(0.f));
	RecordBackdrop->SetVisibility(ESlateVisibility::Collapsed);

	RecordPanel = MakeBox(WidgetTree, FLinearColor(0.01f, 0.025f, 0.05f, 0.92f));
	UVerticalBox* RecordOuter = WidgetTree->ConstructWidget<UVerticalBox>();
	RecordPanel->AddChild(RecordOuter);
	RecordOuter->AddChildToVerticalBox(Sized(WidgetTree, MakeBox(WidgetTree, Cyan), 0.f, 3.f));
	USizeBox* RecordSize = Sized(WidgetTree, nullptr, 960.f, 0.f);
	RecordSize->SetMinDesiredHeight(300.f);
	UVerticalBox* RecordBox = WidgetTree->ConstructWidget<UVerticalBox>();
	RecordSize->AddChild(RecordBox);
	RecordOuter->AddChildToVerticalBox(RecordSize)->SetPadding(FMargin(40.f, 26.f, 40.f, 22.f));
	RecordHeader = MakeText(WidgetTree, 15, Cyan, TEXT("Bold"));
	RecordBox->AddChildToVerticalBox(RecordHeader)->SetPadding(FMargin(0.f, 0.f, 0.f, 10.f));
	RecordTitle = MakeText(WidgetTree, 30, White, TEXT("Bold"));
	RecordTitle->SetAutoWrapText(true);
	RecordBox->AddChildToVerticalBox(RecordTitle)->SetPadding(FMargin(0.f, 0.f, 0.f, 18.f));
	RecordBody = MakeText(WidgetTree, 23, FLinearColor(0.80f, 0.88f, 0.96f, 1.f));
	RecordBody->SetAutoWrapText(true);
	RecordBox->AddChildToVerticalBox(RecordBody)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
	RecordHint = MakeText(WidgetTree, 14, Muted);
	RecordHint->SetJustification(ETextJustify::Right);
	RecordBox->AddChildToVerticalBox(RecordHint)->SetPadding(FMargin(0.f, 18.f, 0.f, 0.f));
	Place(Root, RecordPanel, FVector2D(0.5f, 0.42f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	RecordPanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Subtitle, bottom centre: [accent bar][speaker  tag / line / advance mark] ----
	SubtitlePanel = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.02f, 0.6f));
	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>();
	SubtitlePanel->AddChild(Row);
	AccentBar = MakeBox(WidgetTree, Cyan);
	Row->AddChildToHorizontalBox(Sized(WidgetTree, AccentBar, 4.f, 0.f))->SetVerticalAlignment(VAlign_Fill);
	USizeBox* TextSize = WidgetTree->ConstructWidget<USizeBox>();
	TextSize->SetMaxDesiredWidth(1180.f);
	TextSize->SetMinDesiredWidth(620.f);
	UVerticalBox* TextBox = WidgetTree->ConstructWidget<UVerticalBox>();
	TextSize->AddChild(TextBox);
	Row->AddChildToHorizontalBox(TextSize)->SetPadding(FMargin(24.f, 12.f, 26.f, 10.f));
	UHorizontalBox* SpeakerRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	TextBox->AddChildToVerticalBox(SpeakerRow)->SetPadding(FMargin(0.f, 0.f, 0.f, 4.f));
	SpeakerText = MakeText(WidgetTree, 20, Cyan, TEXT("Bold"));
	SpeakerRow->AddChildToHorizontalBox(SpeakerText)->SetVerticalAlignment(VAlign_Bottom);
	TagText = MakeText(WidgetTree, 13, Amber);
	UHorizontalBoxSlot* TagSlot = SpeakerRow->AddChildToHorizontalBox(TagText);
	TagSlot->SetPadding(FMargin(14.f, 0.f, 0.f, 2.f));
	TagSlot->SetVerticalAlignment(VAlign_Bottom);
	LineText = MakeText(WidgetTree, 26, White);
	LineText->SetAutoWrapText(false);
	LineText->SetWrapTextAt(1120.f);
	TextBox->AddChildToVerticalBox(LineText);
	HintText = MakeText(WidgetTree, 13, Muted);
	HintText->SetJustification(ETextJustify::Right);
	TextBox->AddChildToVerticalBox(HintText)->SetPadding(FMargin(0.f, 2.f, 0.f, 0.f));
	Place(Root, SubtitlePanel, FVector2D(0.5f, 1.f), FVector2D(0.5f, 1.f), FVector2D(0.f, -64.f));
	SubtitlePanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Radio call portrait, left middle: [● 무전  CH 03] / live picture / name · state ----
	{
		RadioPanel = MakeBox(WidgetTree, FLinearColor(0.f, 0.015f, 0.01f, 0.78f));
		RadioPanel->SetPadding(FMargin(8.f, 8.f, 8.f, 10.f));
		UVerticalBox* RBox = WidgetTree->ConstructWidget<UVerticalBox>();
		RadioPanel->AddChild(RBox);
		UHorizontalBox* RHead = WidgetTree->ConstructWidget<UHorizontalBox>();
		RBox->AddChildToVerticalBox(RHead)->SetPadding(FMargin(4.f, 0.f, 4.f, 6.f));
		UTextBlock* RTag = MakeText(WidgetTree, 14, Green, TEXT("Bold"));
		RTag->SetText(FText::FromString(TEXT("●  무전")));
		RHead->AddChildToHorizontalBox(RTag);
		UTextBlock* RCh = MakeText(WidgetTree, 13, Muted);
		RCh->SetText(FText::FromString(TEXT("CH 03  ·  ECHO 운영 채널")));
		RHead->AddChildToHorizontalBox(RCh)->SetPadding(FMargin(12.f, 1.f, 0.f, 0.f));
		UBorder* Frame = WidgetTree->ConstructWidget<UBorder>();
		Frame->SetBrush(RoundBrush(FLinearColor(0.f, 0.f, 0.f, 1.f), FLinearColor(Green.R, Green.G, Green.B, 0.55f), 2.f, 1.5f));
		Frame->SetPadding(FMargin(2.f));
		RadioImage = WidgetTree->ConstructWidget<UImage>();
		Frame->AddChild(RadioImage);
		RBox->AddChildToVerticalBox(Sized(WidgetTree, Frame, 250.f, 300.f));
		UHorizontalBox* RFoot = WidgetTree->ConstructWidget<UHorizontalBox>();
		RBox->AddChildToVerticalBox(RFoot)->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
		RadioBar = MakeBox(WidgetTree, Green);
		RFoot->AddChildToHorizontalBox(Sized(WidgetTree, RadioBar, 4.f, 0.f))->SetVerticalAlignment(VAlign_Fill);
		UVerticalBox* RText = WidgetTree->ConstructWidget<UVerticalBox>();
		RFoot->AddChildToHorizontalBox(RText)->SetPadding(FMargin(10.f, 0.f, 0.f, 0.f));
		RadioName = MakeText(WidgetTree, 21, White, TEXT("Bold"));
		RText->AddChildToVerticalBox(RadioName);
		RadioState = MakeText(WidgetTree, 13, Muted);
		RText->AddChildToVerticalBox(RadioState);
		Place(Root, RadioPanel, FVector2D(0.f, 0.5f), FVector2D(0.f, 0.5f), FVector2D(40.f, -20.f));
		RadioPanel->SetVisibility(ESlateVisibility::Collapsed);
	}

	SkipHint = MakeText(WidgetTree, 13, Muted);
	SkipHint->SetText(FText::FromString(TEXT("Tab   건너뛰기")));
	Place(Root, SkipHint, FVector2D(1.f, 0.f), FVector2D(1.f, 0.f), FVector2D(-40.f, 38.f));
	SkipHint->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Yes/no choice, lower middle ----
	ChoicePanel = MakeBox(WidgetTree, FLinearColor(0.01f, 0.02f, 0.04f, 0.88f));
	ChoicePanel->SetPadding(FMargin(36.f, 22.f, 36.f, 20.f));
	UVerticalBox* ChoiceBox = WidgetTree->ConstructWidget<UVerticalBox>();
	ChoicePanel->AddChild(ChoiceBox);
	ChoiceQuestion = MakeText(WidgetTree, 26, White, TEXT("Bold"));
	ChoiceQuestion->SetJustification(ETextJustify::Center);
	ChoiceBox->AddChildToVerticalBox(ChoiceQuestion)->SetPadding(FMargin(0.f, 0.f, 0.f, 16.f));
	UHorizontalBox* OptionRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	ChoiceBox->AddChildToVerticalBox(OptionRow)->SetHorizontalAlignment(HAlign_Center);
	for (int32 i = 0; i < 2; ++i)
	{
		UBorder* Option = WidgetTree->ConstructWidget<UBorder>();
		Option->SetPadding(FMargin(26.f, 8.f));
		UTextBlock* OptionText = MakeText(WidgetTree, 22, White);
		Option->AddChild(OptionText);
		OptionRow->AddChildToHorizontalBox(Option)->SetPadding(FMargin(12.f, 0.f));
		(i == 0 ? ChoiceOptionA : ChoiceOptionB) = Option;
		(i == 0 ? ChoiceTextA : ChoiceTextB) = OptionText;
	}
	UTextBlock* ChoiceHint = MakeText(WidgetTree, 13, Muted);
	ChoiceHint->SetText(FText::FromString(TEXT("← → 선택     F / Enter  확인     Tab  취소")));
	ChoiceHint->SetJustification(ETextJustify::Center);
	ChoiceBox->AddChildToVerticalBox(ChoiceHint)->SetPadding(FMargin(0.f, 14.f, 0.f, 0.f));
	Place(Root, ChoicePanel, FVector2D(0.5f, 0.7f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	ChoicePanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Interaction prompt: [ F ] key cap + text ----
	PromptPanel = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.5f));
	PromptPanel->SetPadding(FMargin(10.f, 7.f, 18.f, 7.f));
	UHorizontalBox* PromptRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	PromptPanel->AddChild(PromptRow);
	UBorder* KeyCap = WidgetTree->ConstructWidget<UBorder>();
	KeyCap->SetBrush(RoundBrush(FLinearColor(0.9f, 0.95f, 1.f, 0.95f), FLinearColor(1.f, 1.f, 1.f, 1.f), 5.f, 1.f));
	KeyCap->SetPadding(FMargin(10.f, 1.f));
	UTextBlock* KeyText = MakeText(WidgetTree, 18, FLinearColor(0.02f, 0.03f, 0.06f, 1.f), TEXT("Bold"));
	KeyText->SetShadowColorAndOpacity(FLinearColor::Transparent);
	KeyText->SetText(FText::FromString(TEXT("F")));
	KeyCap->AddChild(KeyText);
	PromptRow->AddChildToHorizontalBox(KeyCap)->SetVerticalAlignment(VAlign_Center);
	PromptText = MakeText(WidgetTree, 21, White);
	UHorizontalBoxSlot* PromptTextSlot = PromptRow->AddChildToHorizontalBox(PromptText);
	PromptTextSlot->SetPadding(FMargin(12.f, 0.f, 0.f, 0.f));
	PromptTextSlot->SetVerticalAlignment(VAlign_Center);
	Place(Root, PromptPanel, FVector2D(0.5f, 1.f), FVector2D(0.5f, 1.f), FVector2D(0.f, -250.f));
	PromptPanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Toast, upper middle ----
	ToastPanel = MakeBox(WidgetTree, FLinearColor(0.f, 0.05f, 0.09f, 0.78f));
	ToastPanel->SetPadding(FMargin(28.f, 9.f));
	ToastText = MakeText(WidgetTree, 19, FLinearColor(0.75f, 0.92f, 1.f, 1.f), TEXT("Bold"));
	ToastText->SetJustification(ETextJustify::Center);
	ToastPanel->AddChild(ToastText);
	Place(Root, ToastPanel, FVector2D(0.5f, 0.3f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	ToastPanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Full-screen flash (flashback in/out), on top ----
	FlashOverlay = MakeBox(WidgetTree, FLinearColor(1.f, 0.95f, 0.85f, 1.f));
	UCanvasPanelSlot* FlashSlot = Root->AddChildToCanvas(FlashOverlay);
	FlashSlot->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	FlashSlot->SetOffsets(FMargin(0.f));
	FlashOverlay->SetVisibility(ESlateVisibility::Collapsed);

	// ---- (2026-12-13) Full-screen movie: black backdrop, the picture scaled to fit (16:9), skip hint bottom right ----
	MovieRoot = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 1.f));
	UCanvasPanelSlot* MovieSlot = Root->AddChildToCanvas(MovieRoot);
	MovieSlot->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	MovieSlot->SetOffsets(FMargin(0.f));
	{
		UScaleBox* Fit = WidgetTree->ConstructWidget<UScaleBox>();
		Fit->SetStretch(EStretch::ScaleToFit);
		MovieImage = WidgetTree->ConstructWidget<UImage>();
		MovieImage->SetDesiredSizeOverride(FVector2D(1600.f, 900.f));
		Fit->AddChild(MovieImage);
		MovieRoot->SetHorizontalAlignment(HAlign_Fill);
		MovieRoot->SetVerticalAlignment(VAlign_Fill);
		MovieRoot->AddChild(Fit);
	}
	MovieRoot->SetVisibility(ESlateVisibility::Collapsed);
	MovieHint = MakeText(WidgetTree, 15, FLinearColor(0.8f, 0.82f, 0.9f, 1.f));
	MovieHint->SetText(FText::FromString(TEXT("Tab   건너뛰기")));
	Place(Root, MovieHint, FVector2D(1.f, 1.f), FVector2D(1.f, 1.f), FVector2D(-34.f, -26.f));
	MovieHint->SetVisibility(ESlateVisibility::Collapsed);

	SetVisibility(ESlateVisibility::HitTestInvisible);

	if (bHasPendingObjective)
	{
		bHasPendingObjective = false;
		SetObjective(PendingObjective, PendingCue, false);
	}
}

void UBBStoryHUD::BuildSession(UCanvasPanel* Root)
{
	SessionPanel = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.f));
	UVerticalBox* Box = WidgetTree->ConstructWidget<UVerticalBox>();
	SessionPanel->AddChild(Box);
	UHorizontalBox* Head = WidgetTree->ConstructWidget<UHorizontalBox>();
	Box->AddChildToVerticalBox(Head)->SetHorizontalAlignment(HAlign_Center);
	SessionTitle = MakeText(WidgetTree, 21, Cyan, TEXT("Bold"));
	Head->AddChildToHorizontalBox(SessionTitle)->SetVerticalAlignment(VAlign_Bottom);
	SessionSub = MakeText(WidgetTree, 14, Muted);
	UHorizontalBoxSlot* SubSlot = Head->AddChildToHorizontalBox(SessionSub);
	SubSlot->SetPadding(FMargin(12.f, 0.f, 0.f, 2.f));
	SubSlot->SetVerticalAlignment(VAlign_Bottom);

	UBorder* Track = MakeBox(WidgetTree, FLinearColor(1.f, 1.f, 1.f, 0.12f));
	Track->SetPadding(FMargin(2.f));
	UHorizontalBox* TrackRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	Track->AddChild(TrackRow);
	SessionFill = MakeBox(WidgetTree, Cyan);
	SessionFillSize = Sized(WidgetTree, SessionFill, 0.f, 8.f);
	TrackRow->AddChildToHorizontalBox(SessionFillSize);
	Box->AddChildToVerticalBox(Sized(WidgetTree, Track, BarW + 4.f, 12.f))->SetPadding(FMargin(0.f, 6.f, 0.f, 4.f));
	SessionValue = MakeText(WidgetTree, 13, Muted);
	SessionValue->SetJustification(ETextJustify::Center);
	Box->AddChildToVerticalBox(SessionValue)->SetHorizontalAlignment(HAlign_Center);
	Place(Root, SessionPanel, FVector2D(0.5f, 0.f), FVector2D(0.5f, 0.f), FVector2D(0.f, 30.f));
	SessionPanel->SetVisibility(ESlateVisibility::Collapsed);
}

void UBBStoryHUD::BuildBeatGuide(UCanvasPanel* Root)
{
	BeatCanvas = WidgetTree->ConstructWidget<UCanvasPanel>();
	UCanvasPanelSlot* GuideSlot = Root->AddChildToCanvas(BeatCanvas);
	GuideSlot->SetAnchors(FAnchors(0.5f, 1.f));
	GuideSlot->SetAlignment(FVector2D(0.5f, 1.f));
	GuideSlot->SetSize(FVector2D(GuideW, GuideH));
	GuideSlot->SetPosition(FVector2D(0.f, -18.f));

	// Rail: a thin line, brighter towards the centre.
	for (int32 Side = 0; Side < 2; ++Side)
	{
		UBorder* Rail = MakeBox(WidgetTree, FLinearColor(1.f, 1.f, 1.f, 0.16f));
		UCanvasPanelSlot* S = BeatCanvas->AddChildToCanvas(Rail);
		S->SetSize(FVector2D(BeatSpacing * BeatsAhead, 2.f));
		S->SetAlignment(FVector2D(Side == 0 ? 1.f : 0.f, 0.5f));
		S->SetPosition(FVector2D(GuideW * 0.5f + (Side == 0 ? -RingSize * 0.5f : RingSize * 0.5f), RailY));
	}

	// Markers: BeatsAhead on each side, closing in on the ring.
	for (int32 i = 0; i < BeatsAhead * 2; ++i)
	{
		UBorder* M = WidgetTree->ConstructWidget<UBorder>();
		M->SetBrush(RoundBrush(FLinearColor::White, FLinearColor::Transparent, 3.f, 0.f));
		M->SetBrushColor(Cyan);
		UCanvasPanelSlot* S = BeatCanvas->AddChildToCanvas(M);
		S->SetAlignment(FVector2D(0.5f, 0.5f));
		S->SetSize(FVector2D(6.f, 22.f));
		BeatMarkers.Add(M);
	}

	// Blue wave (PERFECT / GOOD) behind the ring, and the ring itself (the drum head).
	BeatWave = WidgetTree->ConstructWidget<UBorder>();
	BeatWave->SetBrush(RoundBrush(FLinearColor(0.2f, 0.65f, 1.f, 0.35f), FLinearColor(0.4f, 0.85f, 1.f, 1.f), RingSize * 0.5f, 2.f));
	UCanvasPanelSlot* WaveSlot = BeatCanvas->AddChildToCanvas(BeatWave);
	WaveSlot->SetAlignment(FVector2D(0.5f, 0.5f));
	WaveSlot->SetSize(FVector2D(RingSize, RingSize));
	WaveSlot->SetPosition(FVector2D(GuideW * 0.5f, RailY));
	BeatWave->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
	BeatWave->SetRenderOpacity(0.f);

	BeatRing = WidgetTree->ConstructWidget<UBorder>();
	BeatRing->SetBrush(RoundBrush(FLinearColor(0.02f, 0.06f, 0.1f, 0.55f), Cyan, RingSize * 0.5f, 3.f));
	UCanvasPanelSlot* RingSlot = BeatCanvas->AddChildToCanvas(BeatRing);
	RingSlot->SetAlignment(FVector2D(0.5f, 0.5f));
	RingSlot->SetSize(FVector2D(RingSize, RingSize));
	RingSlot->SetPosition(FVector2D(GuideW * 0.5f, RailY));
	BeatRing->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));

	JudgeText = MakeText(WidgetTree, 24, Cyan, TEXT("Bold"));
	JudgeText->SetJustification(ETextJustify::Center);
	UCanvasPanelSlot* JudgeSlot = BeatCanvas->AddChildToCanvas(JudgeText);
	JudgeSlot->SetAutoSize(true);
	JudgeSlot->SetAlignment(FVector2D(0.5f, 0.5f));
	JudgeSlot->SetPosition(FVector2D(GuideW * 0.5f, 14.f));
	JudgeText->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
	JudgeText->SetRenderOpacity(0.f);

	ComboText = MakeText(WidgetTree, 18, White, TEXT("Bold"));
	UCanvasPanelSlot* ComboSlot = BeatCanvas->AddChildToCanvas(ComboText);
	ComboSlot->SetAutoSize(true);
	ComboSlot->SetAlignment(FVector2D(0.f, 0.5f));
	ComboSlot->SetPosition(FVector2D(GuideW * 0.5f + RingSize * 0.5f + BeatSpacing * BeatsAhead + 14.f, RailY));

	BeatLabelText = MakeText(WidgetTree, 12, Muted);
	UCanvasPanelSlot* LabelSlot = BeatCanvas->AddChildToCanvas(BeatLabelText);
	LabelSlot->SetAutoSize(true);
	LabelSlot->SetAlignment(FVector2D(0.5f, 0.5f));
	LabelSlot->SetPosition(FVector2D(GuideW * 0.5f, RailY + 52.f));

	BeatCanvas->SetVisibility(ESlateVisibility::Collapsed);
}

// ------------------------------------------------------------------ objective

void UBBStoryHUD::SetObjective(const FString& Text, int32 Cue, bool bAnnounce)
{
	if (!ObjectiveText)
	{
		PendingObjective = Text;
		PendingCue = Cue;
		bHasPendingObjective = true;
		return;
	}
	if (Text.IsEmpty())
	{
		if (!ShownObjective.IsEmpty() && bAnnounce)
		{
			// Cleared: show the old cue as done for a moment, then hide.
			ObjectiveStateText->SetText(FText::FromString(TEXT("완료")));
			ObjectiveStateText->SetColorAndOpacity(FSlateColor(Green));
			ObjectiveCueText->SetColorAndOpacity(FSlateColor(Green));
			ObjectiveBar->SetBrushColor(Green);
			ObjectiveText->SetColorAndOpacity(FSlateColor(Muted));
			ObjectiveDoneTime = 0.f;
		}
		else
		{
			ObjectivePanel->SetVisibility(ESlateVisibility::Collapsed);
		}
		ShownObjective.Reset();
		return;
	}
	const bool bHadPrevious = !ShownObjective.IsEmpty() && ShownCue > 0 && ShownCue != Cue;
	const int32 PreviousCue = ShownCue;
	ShownObjective = Text;
	ShownCue = Cue;
	ObjectiveDoneTime = -1.f;
	const FString CueLabel = Cue > 0 ? FString::Printf(TEXT("CUE %02d"), Cue) : FString(TEXT("CUE"));
	ObjectiveCueText->SetText(FText::FromString(CueLabel));
	ObjectiveCueText->SetColorAndOpacity(FSlateColor(Cyan));
	ObjectiveStateText->SetText(FText::FromString(TEXT("목표")));
	ObjectiveStateText->SetColorAndOpacity(FSlateColor(Muted));
	ObjectiveBar->SetBrushColor(Cyan);
	ObjectiveText->SetText(FText::FromString(Text));
	ObjectiveText->SetColorAndOpacity(FSlateColor(White));
	ObjectivePanel->SetVisibility(ESlateVisibility::HitTestInvisible);
	ObjectivePanel->SetRenderOpacity(1.f);
	if (bAnnounce)
	{
		// The previous cue is reported as done in the same banner (no separate pop-up).
		BannerHeader->SetText(FText::FromString(bHadPrevious
			? FString::Printf(TEXT("CUE %02d 완료    →    %s 새 목표"), PreviousCue, *CueLabel)
			: FString::Printf(TEXT("%s   ·   새 목표"), *CueLabel)));
		BannerText->SetText(FText::FromString(Text));
		BannerTime = 0.f;
		ObjectiveFlash = 1.f;
	}
}

void UBBStoryHUD::TickObjective(float Dt)
{
	// The fight HUD owns the top of the screen during a beat fight.
	const UBBStorySubsystem* Story = GetStory();
	// Cutscene bars: the screen belongs to the scene, the tracker steps aside too.
	const bool bFight = (Story && Story->IsFightActive()) || bCinematicOn;
	ObjectivePanel->SetRenderOpacity(FMath::FInterpTo(ObjectivePanel->GetRenderOpacity(), bFight ? 0.f : 1.f, Dt, 8.f));
	if (BannerTime >= 0.f)
	{
		BannerTime += Dt;
		const float In = Smooth01(BannerTime / 0.22f);
		const float Out = 1.f - Smooth01((BannerTime - 2.8f) / 0.45f);
		const bool bRecordUp = RecordPanel->GetVisibility() != ESlateVisibility::Collapsed;
		BannerPanel->SetVisibility(bRecordUp ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
		BannerPanel->SetRenderOpacity(In * Out);
		BannerPanel->SetRenderScale(FVector2D(1.08f - 0.08f * In, 1.f));
		if (BannerTime > 3.3f)
		{
			BannerTime = -1.f;
			BannerPanel->SetVisibility(ESlateVisibility::Collapsed);
		}
	}
	if (ObjectiveFlash > 0.f)
	{
		// The tracker lights up once the banner has handed the cue over to it.
		const float Wait = BannerTime >= 0.f && BannerTime < 2.8f ? 1.f : 0.f;
		if (Wait == 0.f)
		{
			ObjectiveFlash = FMath::Max(0.f, ObjectiveFlash - Dt * 0.9f);
		}
		const float F = Wait > 0.f ? 0.f : ObjectiveFlash;
		ObjectivePanel->SetBrushColor(FLinearColor(0.05f * F, 0.22f * F, 0.35f * F, 0.38f + 0.3f * F));
	}
	if (ObjectiveDoneTime >= 0.f)
	{
		ObjectiveDoneTime += Dt;
		ObjectivePanel->SetRenderOpacity(1.f - Smooth01((ObjectiveDoneTime - 1.6f) / 0.5f));
		if (ObjectiveDoneTime > 2.1f)
		{
			ObjectiveDoneTime = -1.f;
			ObjectivePanel->SetVisibility(ESlateVisibility::Collapsed);
		}
	}
}

// ------------------------------------------------------------------ subtitles

void UBBStoryHUD::ShowLine(const FBBLine& Line)
{
	if (!LineText)
	{
		return;
	}
	const FStyleInfo Info = GetStyleInfo(Line.Style);
	UpdateRadio(&Line);

	if (Line.Style == EBBLineStyle::Record)
	{
		// Record screen: replaces the previous record; the subtitle box is hidden until the next spoken line.
		RecordHeader->SetText(FText::FromString(Line.Tag.IsEmpty() ? FString(Info.DefaultTag) : Line.Tag));
		RecordTitle->SetText(FText::FromString(Line.Speaker));
		RecordTitle->SetVisibility(Line.Speaker.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
		RecordBody->SetText(FText::FromString(Line.Text));
		RecordHint->SetText(FText::FromString(Line.Duration < 0.f ? TEXT("F / Enter   확인") : TEXT("")));
		RecordBackdrop->SetVisibility(ESlateVisibility::HitTestInvisible);
		RecordPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
		SubtitlePanel->SetVisibility(ESlateVisibility::Collapsed);
		RecordFade = 0.f;
		return;
	}

	// (2026-12-12) a spoken line closes the record screen: it used to stay up over the following conversation and
	// covered the middle of the shot (user feedback). The record is read with F; the talk about it plays on the picture.
	RecordPanel->SetVisibility(ESlateVisibility::Collapsed);
	RecordBackdrop->SetVisibility(ESlateVisibility::Collapsed);

	// (2026-12-12) One subtitle over several shots: the next line has the same speaker and text -> the box stays as it
	// is (no new typewriter / fade), only the camera cuts. Used by the flashbacks (one line of text, 2-4 quick shots).
	if (!Line.bNoSubtitle && SubtitlePanel->GetVisibility() != ESlateVisibility::Collapsed && FullLine == Line.Text
		&& SpeakerText->GetText().ToString() == Line.Speaker)
	{
		HintText->SetText(FText::FromString(Line.Duration < 0.f ? TEXT("F   확인") : TEXT("▼")));
		return;
	}

	LineAccent = Info.Accent;
	HintText->SetText(FText::FromString(Line.Duration < 0.f ? TEXT("F   확인") : TEXT("▼")));
	AccentBar->SetBrushColor(Info.Accent);

	const FString Tag = Line.Tag.IsEmpty() ? FString(Info.DefaultTag) : Line.Tag;
	TagText->SetText(FText::FromString(Tag));
	TagText->SetColorAndOpacity(FSlateColor(Info.Accent * FLinearColor(1.f, 1.f, 1.f, 0.85f)));
	TagText->SetVisibility(Tag.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);

	SpeakerText->SetText(FText::FromString(Line.Speaker));
	SpeakerText->SetColorAndOpacity(FSlateColor(Info.Accent));
	SpeakerText->SetVisibility(Line.Speaker.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);

	// Past records are "restored" on screen: the text decodes out of noise, like the damaged record being repaired.
	SubtitlePanel->SetBrushColor(Line.Style == EBBLineStyle::PastRecord ? FLinearColor(0.07f, 0.035f, 0.f, 0.66f) : FLinearColor(0.f, 0.f, 0.02f, 0.6f));
	FullLine = Line.Text;
	RevealSpeed = Info.RevealSpeed;
	bRevealNoise = Info.bNoise;
	RevealChars = RevealSpeed > 0.f ? 0.f : static_cast<float>(FullLine.Len());
	LineText->SetText(FText::FromString(RevealSpeed > 0.f ? FString() : FullLine));
	LineText->SetColorAndOpacity(FSlateColor(Info.TextColor));
	LineText->SetJustification(Line.Style == EBBLineStyle::System ? ETextJustify::Center : ETextJustify::Left);

	SubtitlePanel->SetVisibility(Line.bNoSubtitle ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	LineFade = 0.f;
	HintClock = 0.f;
}

void UBBStoryHUD::HideLine()
{
	UpdateRadio(nullptr);
	if (SubtitlePanel)
	{
		SubtitlePanel->SetVisibility(ESlateVisibility::Collapsed);
		RecordPanel->SetVisibility(ESlateVisibility::Collapsed);
		RecordBackdrop->SetVisibility(ESlateVisibility::Collapsed);
	}
}

void UBBStoryHUD::TickSubtitle(float Dt, const UBBStorySubsystem* Story)
{
	const bool bLineUp = SubtitlePanel->GetVisibility() != ESlateVisibility::Collapsed;
	const bool bRecordUp = RecordPanel->GetVisibility() != ESlateVisibility::Collapsed;
	SkipHint->SetVisibility(bLineUp || bRecordUp || (Story && Story->IsPlayingLines()) ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);

	if (LineFade < 1.f)
	{
		LineFade = FMath::Min(1.f, LineFade + Dt * 6.f);
		SubtitlePanel->SetRenderOpacity(LineFade);
	}
	if (RecordFade < 1.f)
	{
		RecordFade = FMath::Min(1.f, RecordFade + Dt * 4.f);
		RecordPanel->SetRenderOpacity(RecordFade);
	}
	if (!bLineUp)
	{
		return;
	}

	// Typewriter / decode.
	if (RevealChars < FullLine.Len())
	{
		RevealChars = FMath::Min(static_cast<float>(FullLine.Len()), RevealChars + Dt * RevealSpeed);
		NoiseClock += Dt;
		const int32 Shown = FMath::FloorToInt(RevealChars);
		FString Out = FullLine.Left(Shown);
		if (bRevealNoise)
		{
			static const TCHAR Noise[] = TEXT("#%&*+=/\\<>?_");
			const int32 NoiseLen = FMath::Min(5, FullLine.Len() - Shown);
			for (int32 i = 0; i < NoiseLen; ++i)
			{
				const TCHAR Src = FullLine[Shown + i];
				Out.AppendChar(Src == TEXT(' ') || Src == TEXT('\n') ? Src : Noise[FMath::RandRange(0, UE_ARRAY_COUNT(Noise) - 2)]);
			}
		}
		LineText->SetText(FText::FromString(Out));
	}

	// Advance mark blinks once the line is fully shown.
	HintClock += Dt;
	const bool bDone = RevealChars >= FullLine.Len();
	HintText->SetRenderOpacity(bDone ? 0.35f + 0.65f * (0.5f + 0.5f * FMath::Cos(HintClock * 5.f)) : 0.f);

	// While music with a beat clock plays the accent bar pulses on the beat: the dialogue sits inside the song.
	float Pulse = 0.f;
	if (Story && Story->IsBeatClockRunning())
	{
		const double Pos = Story->GetBeatPosition();
		Pulse = FMath::Exp(-6.f * static_cast<float>(Pos - FMath::FloorToDouble(Pos)));
	}
	AccentBar->SetBrushColor(LineAccent * (0.65f + 0.6f * Pulse));
}

// ------------------------------------------------------------------ radio call portrait

void UBBStoryHUD::UpdateRadio(const FBBLine* Line)
{
	if (!RadioPanel)
	{
		return;
	}
	const bool bRadio = Line && Line->Style == EBBLineStyle::Radio;
	ABBRadioPortrait* Caller = nullptr;
	if (bRadio)
	{
		for (TActorIterator<ABBRadioPortrait> It(GetWorld()); It; ++It)
		{
			if (It->Speaker == Line->Speaker)
			{
				Caller = *It;
				break;
			}
		}
	}
	// A radio line by someone without a portrait (Leon answering): the caller stays on screen, listening.
	ABBRadioPortrait* Shown = Caller ? Caller : (bRadio ? RadioPortrait.Get() : nullptr);
	if (RadioPortrait.IsValid() && RadioPortrait.Get() != Shown)
	{
		RadioPortrait->SetCallState(false, false);
	}
	if (!Shown)
	{
		RadioPortrait = nullptr;
		return;
	}
	const bool bTalking = Caller != nullptr;
	if (RadioPortrait.Get() != Shown || bTalking != bRadioTalking)
	{
		RadioFlicker = RadioPortrait.Get() != Shown ? 0.45f : 0.22f;   // static over the cut (and over the arm moving)
	}
	RadioPortrait = Shown;
	bRadioTalking = bTalking;
	Shown->SetCallState(true, bTalking);
	if (UTextureRenderTarget2D* T = Shown->GetTarget())
	{
		RadioImage->SetBrushResourceObject(T);
	}
	RadioName->SetText(FText::FromString(Shown->Speaker));
	RadioState->SetText(FText::FromString(bTalking ? TEXT("송신 중") : TEXT("수신 중")));
}

void UBBStoryHUD::TickRadio(float Dt)
{
	if (!RadioPanel)
	{
		return;
	}
	RadioClock += Dt;
	RadioAlpha = FMath::FInterpConstantTo(RadioAlpha, RadioPortrait.IsValid() ? 1.f : 0.f, Dt, 4.f);
	RadioPanel->SetVisibility(RadioAlpha > 0.f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	if (RadioAlpha <= 0.f)
	{
		return;
	}
	const float In = Smooth01(RadioAlpha);
	if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(RadioPanel->Slot))
	{
		S->SetPosition(FVector2D(40.f - 70.f * (1.f - In), -20.f));
	}
	float Op = In;
	if (RadioFlicker > 0.f)
	{
		RadioFlicker -= Dt;
		Op *= FMath::FRand() < 0.5f ? 0.35f : 1.f;
	}
	RadioPanel->SetRenderOpacity(Op);
	RadioImage->SetColorAndOpacity(RadioFlicker > 0.f ? FLinearColor(0.6f, 1.f, 0.7f, 1.f) : FLinearColor::White);
	// voice level on the side bar while the caller talks
	const float Level = bRadioTalking ? 0.55f + 0.45f * FMath::Abs(FMath::Sin(RadioClock * 11.f) * FMath::Sin(RadioClock * 4.3f + 1.f)) : 0.25f;
	RadioBar->SetBrushColor(FLinearColor(Green.R, Green.G, Green.B, Level));
}

// ------------------------------------------------------------------ prompt / choice

void UBBStoryHUD::SetPrompt(const FString& Text)
{
	if (!PromptText)
	{
		return;
	}
	if (Text.IsEmpty())
	{
		PromptPanel->SetVisibility(ESlateVisibility::Collapsed);
		return;
	}
	PromptText->SetText(FText::FromString(Text));
	PromptPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UBBStoryHUD::ShowChoice(const FString& Question, const FString& Yes, const FString& No, int32 Selected)
{
	if (!ChoicePanel)
	{
		return;
	}
	ChoiceQuestion->SetText(FText::FromString(Question));
	const FString* Texts[2] = { &Yes, &No };
	UBorder* Options[2] = { ChoiceOptionA, ChoiceOptionB };
	UTextBlock* OptionTexts[2] = { ChoiceTextA, ChoiceTextB };
	for (int32 i = 0; i < 2; ++i)
	{
		const bool bSel = i == Selected;
		OptionTexts[i]->SetText(FText::FromString(FString::Printf(TEXT("%s%d  %s"), bSel ? TEXT("▶ ") : TEXT("   "), i + 1, **Texts[i])));
		OptionTexts[i]->SetColorAndOpacity(FSlateColor(bSel ? White : Muted));
		Options[i]->SetBrushColor(bSel ? FLinearColor(0.10f, 0.35f, 0.55f, 0.85f) : FLinearColor(0.f, 0.f, 0.f, 0.35f));
	}
	ChoicePanel->SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UBBStoryHUD::HideChoice()
{
	if (ChoicePanel)
	{
		ChoicePanel->SetVisibility(ESlateVisibility::Collapsed);
	}
}

// ------------------------------------------------------------------ beat guide

void UBBStoryHUD::ShowJudge(EBBBeatJudge Judge, int32 Combo, float Offset)
{
	if (!JudgeText)
	{
		return;
	}
	const TCHAR* Word = TEXT("MISS");
	JudgeColor = FLinearColor(0.55f, 0.58f, 0.65f, 1.f);
	if (Judge == EBBBeatJudge::Perfect)
	{
		Word = TEXT("PERFECT");
		JudgeColor = Cyan;
	}
	else if (Judge == EBBBeatJudge::Good)
	{
		Word = TEXT("GOOD");
		JudgeColor = Green;
	}
	else if (Judge == EBBBeatJudge::Bad)
	{
		Word = TEXT("BAD");
		JudgeColor = FLinearColor(1.f, 0.62f, 0.25f, 1.f);
	}
	// Early / late hint under MISS and GOOD helps players learn the beat (Dead-as-Disco-style games hide this).
	FString Text = Word;
	if (Judge != EBBBeatJudge::Perfect && FMath::Abs(Offset) > 0.005f)
	{
		Text += Offset < 0.f ? TEXT("  ·  빠름") : TEXT("  ·  느림");
	}
	JudgeText->SetText(FText::FromString(Text));
	JudgeText->SetColorAndOpacity(FSlateColor(JudgeColor));
	JudgeTime = 0.f;
	if (Judge == EBBBeatJudge::Perfect || Judge == EBBBeatJudge::Good)
	{
		WaveTime = 0.f;
	}
	ComboText->SetText(FText::FromString(Combo >= 2 ? FString::Printf(TEXT("%d  COMBO"), Combo) : FString()));
}

void UBBStoryHUD::TickBeatGuide(float Dt, const UBBStorySubsystem* Story)
{
	const bool bRecordUp = RecordPanel->GetVisibility() != ESlateVisibility::Collapsed;
	const bool bWant = Story && Story->ShouldShowBeatGuide() && !bRecordUp;
	GuideAlpha = FMath::FInterpConstantTo(GuideAlpha, bWant ? 1.f : 0.f, Dt, 4.f);
	BeatCanvas->SetVisibility(GuideAlpha > 0.f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	BeatCanvas->SetRenderOpacity(GuideAlpha);

	// Subtitles step up above the guide while it is shown.
	if (UCanvasPanelSlot* SubSlot = Cast<UCanvasPanelSlot>(SubtitlePanel->Slot))
	{
		SubSlot->SetPosition(FVector2D(0.f, -64.f - 100.f * Smooth01(GuideAlpha)));
	}
	if (GuideAlpha <= 0.f || !Story || !Story->IsBeatClockRunning())
	{
		return;
	}

	const double Pos = Story->GetBeatPosition();
	const double Base = FMath::FloorToDouble(Pos);
	const float Frac = static_cast<float>(Pos - Base);
	for (int32 i = 0; i < BeatsAhead * 2; ++i)
	{
		UBorder* M = BeatMarkers[i];
		const int32 Ahead = i % BeatsAhead + 1;
		const double Beat = Base + Ahead;
		const float Dist = static_cast<float>(Beat - Pos);                // 0..BeatsAhead beats away
		const bool bDown = FMath::RoundToInt(Beat) % 4 == 0;
		const float Side = i < BeatsAhead ? -1.f : 1.f;
		// Beats on which the opponent strikes are red: the guide also reads the enemy's rhythm.
		const bool bDanger = Story->IsDangerBeat(FMath::RoundToInt(Beat));
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(M->Slot))
		{
			S->SetPosition(FVector2D(GuideW * 0.5f + Side * (RingSize * 0.5f + Dist * BeatSpacing - 4.f), RailY));
			S->SetSize(bDanger ? FVector2D(9.f, 34.f) : bDown ? FVector2D(7.f, 30.f) : FVector2D(5.f, 18.f));
		}
		M->SetBrushColor(bDanger ? FLinearColor(1.f, 0.18f, 0.12f, 1.f) : bDown ? FLinearColor(0.75f, 0.92f, 1.f, 1.f) : Cyan);
		M->SetRenderOpacity(FMath::Clamp(1.f - (Dist - 0.6f) / (BeatsAhead - 0.6f), 0.f, 1.f));
	}

	// The ring kicks on every beat, harder on the downbeat.
	const bool bDownNow = FMath::RoundToInt(Base) % 4 == 0;
	const float Kick = FMath::Exp(-7.f * Frac) * (bDownNow ? 1.f : 0.6f);
	BeatRing->SetRenderScale(FVector2D(1.f + 0.2f * Kick));
	BeatRing->SetBrushColor(FLinearColor(1.f, 1.f, 1.f, 0.65f + 0.35f * Kick));

	BeatLabelText->SetText(FText::FromString(FString::Printf(TEXT("%s%s%d BPM"), *Story->GetBeatLabel(), Story->GetBeatLabel().IsEmpty() ? TEXT("") : TEXT("   ·   "), FMath::RoundToInt(Story->GetBpm()))));

	if (JudgeTime >= 0.f)
	{
		JudgeTime += Dt;
		const float Pop = 1.f - Smooth01(JudgeTime / 0.12f);
		JudgeText->SetRenderScale(FVector2D(1.f + 0.35f * Pop));
		JudgeText->SetRenderOpacity(1.f - Smooth01((JudgeTime - 0.45f) / 0.3f));
		if (JudgeTime > 0.75f)
		{
			JudgeTime = -1.f;
		}
	}
	if (WaveTime >= 0.f)
	{
		WaveTime += Dt;
		const float T = FMath::Clamp(WaveTime / 0.4f, 0.f, 1.f);
		BeatWave->SetRenderScale(FVector2D(1.f + 1.1f * T));
		BeatWave->SetRenderOpacity(0.9f * (1.f - T));
		if (T >= 1.f)
		{
			WaveTime = -1.f;
		}
	}
	if (Story->GetCombo() < 2)
	{
		ComboText->SetText(FText::GetEmpty());
	}
}

// ------------------------------------------------------------------ beat performance bar

void UBBStoryHUD::TickSession(float Dt, const UBBStorySubsystem* Story)
{
	const ABBInteractSpot* Spot = Story ? Story->GetSessionSpot() : nullptr;
	SessionAlpha = FMath::FInterpConstantTo(SessionAlpha, Spot ? 1.f : 0.f, Dt, 3.f);
	SessionPanel->SetVisibility(SessionAlpha > 0.f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	SessionPanel->SetRenderOpacity(SessionAlpha);
	if (!Spot)
	{
		return;
	}
	const bool bRestore = Spot->BeatMode == EBBBeatMode::Restore;
	const float Goal = FMath::Max(Spot->BeatGoal, 1.f);
	const float Points = Story->GetSessionProgress();
	// Boss: health left. Eve: record restored (she has no health; nothing about her goes down).
	const float Target = bRestore ? Points / Goal : 1.f - Points / Goal;
	SessionShown = FMath::FInterpTo(SessionShown, Target, Dt, 10.f);
	SessionFillSize->SetWidthOverride(FMath::Max(BarW * SessionShown, 0.f));
	const FLinearColor Col = bRestore ? Cyan : Red;
	SessionFill->SetBrushColor(Col);
	SessionTitle->SetText(FText::FromString(Spot->BeatTitle));
	SessionTitle->SetColorAndOpacity(FSlateColor(Col));
	SessionSub->SetText(FText::FromString(Spot->BeatSubtitle));
	SessionValue->SetText(FText::FromString(bRestore
		? FString::Printf(TEXT("%d / %d"), FMath::RoundToInt(Points), FMath::RoundToInt(Goal))
		: FString::Printf(TEXT("%d%%"), FMath::RoundToInt(100.f * Target))));
}

// ------------------------------------------------------------------ toast

void UBBStoryHUD::ShowToast(const FString& Text)
{
	if (!ToastText)
	{
		return;
	}
	ToastText->SetText(FText::FromString(Text));
	ToastTime = 0.f;
}

// ------------------------------------------------------------------ flashback

void UBBStoryHUD::ShowMovie(UTexture* Texture)
{
	if (!MovieRoot || !MovieImage)
	{
		return;
	}
	FSlateBrush B;
	B.SetResourceObject(Texture);
	B.ImageSize = FVector2D(1600.f, 900.f);
	B.DrawAs = ESlateBrushDrawType::Image;
	MovieImage->SetBrush(B);
	MovieRoot->SetVisibility(ESlateVisibility::HitTestInvisible);
	MovieClock = 0.f;
}

void UBBStoryHUD::HideMovie()
{
	if (MovieRoot)
	{
		MovieRoot->SetVisibility(ESlateVisibility::Collapsed);
		MovieImage->SetBrush(FSlateBrush());
	}
	if (MovieHint)
	{
		MovieHint->SetVisibility(ESlateVisibility::Collapsed);
	}
	MovieClock = -1.f;
}

void UBBStoryHUD::SetFlashback(bool bOn)
{
	if (bFlashbackOn == bOn)
	{
		return;
	}
	bFlashbackOn = bOn;
	FlashTime = 0.f;   // white flash both into and out of the memory
}

void UBBStoryHUD::TickFlashback(float Dt)
{
	if (!FlashOverlay)
	{
		return;
	}
	FlashbackBlend = FMath::FInterpTo(FlashbackBlend, bFlashbackOn ? 1.f : 0.f, Dt, 4.f);
	CinematicBlend = FMath::FInterpTo(CinematicBlend, bCinematicOn ? 1.f : 0.f, Dt, 3.f);
	const float BarH = 92.f * Smooth01(FMath::Max(FlashbackBlend, CinematicBlend));
	const bool bBars = BarH > 0.5f;
	for (UBorder* Bar : { FlashbackBarTop.Get(), FlashbackBarBottom.Get() })
	{
		Bar->SetVisibility(bBars ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(Bar->Slot))
		{
			S->SetOffsets(FMargin(0.f, 0.f, 0.f, BarH));
		}
	}
	FlashbackCaption->SetVisibility(bBars && FlashbackBlend > 0.01f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	// Caption sits inside the top bar and breathes slowly, like an old projector.
	FlashbackClock += Dt;
	FlashbackCaption->SetRenderOpacity(Smooth01(FlashbackBlend * 1.4f - 0.4f) * (0.78f + 0.22f * FMath::Sin(FlashbackClock * 2.1f)));

	if (FlashTime >= 0.f)
	{
		FlashTime += Dt;
		const float A = FlashTime < 0.06f ? FlashTime / 0.06f : 1.f - Smooth01((FlashTime - 0.06f) / 0.55f);
		FlashOverlay->SetVisibility(ESlateVisibility::HitTestInvisible);
		FlashOverlay->SetRenderOpacity(0.85f * A);
		if (FlashTime > 0.62f)
		{
			FlashTime = -1.f;
			FlashOverlay->SetVisibility(ESlateVisibility::Collapsed);
		}
	}
}

void UBBStoryHUD::TickMarker(float Dt, const UBBStorySubsystem* Story)
{
	if (!MarkerRoot)
	{
		return;
	}
	MarkerClock += Dt;
	APlayerController* PC = GetOwningPlayer();
	const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	const bool bBlocked = !Story || !Pawn || Story->IsPlayingLines() || Story->IsFightActive() || Story->IsShotActive()
		|| Story->IsHUDHidden() || Story->IsChoosing() || Story->IsInFlashback();

	const ABBObjectiveMarker* Marker = nullptr;
	if (!bBlocked)
	{
		for (TActorIterator<ABBObjectiveMarker> It(GetWorld()); It; ++It)
		{
			if (It->IsActive(Story))
			{
				Marker = *It;
				break;
			}
		}
	}

	float Target = 0.f;
	if (Marker)
	{
		const FVector World = Marker->GetMarkerLocation();
		const float Dist = FVector::Dist(Pawn->GetActorLocation(), World);
		if (Dist > Marker->HideWithin)
		{
			Target = 1.f;
			int32 VX = 0, VY = 0;
			PC->GetViewportSize(VX, VY);
			const float Scale = FMath::Max(UWidgetLayoutLibrary::GetViewportScale(this), 0.01f);
			const FVector2D Size = FVector2D(VX, VY) / Scale;
			const FVector2D Centre = Size * 0.5f;

			FVector CamLoc;
			FRotator CamRot;
			PC->GetPlayerViewPoint(CamLoc, CamRot);
			const FVector Local = CamRot.UnrotateVector(World - CamLoc);   // X forward, Y right, Z up

			FVector2D Screen;
			const bool bProjected = Local.X > 1.f && PC->ProjectWorldLocationToScreen(World, Screen, true);
			Screen /= Scale;
			const FVector2D Margin(70.f, 80.f);
			const bool bInside = bProjected && Screen.X > Margin.X && Screen.X < Size.X - Margin.X
				&& Screen.Y > Margin.Y && Screen.Y < Size.Y - Margin.Y;
			if (!bInside)
			{
				// Stick to the screen edge on the side the goal is on.
				FVector2D Dir = bProjected ? Screen - Centre : FVector2D(Local.Y, -Local.Z);
				if (!bProjected && FMath::Abs(Dir.X) < 1.f && FMath::Abs(Dir.Y) < 1.f)
				{
					Dir = FVector2D(0.f, 1.f);
				}
				Dir.Normalize();
				const FVector2D Half = Centre - Margin;
				const float T = FMath::Min(Dir.X != 0.f ? Half.X / FMath::Abs(Dir.X) : BIG_NUMBER, Dir.Y != 0.f ? Half.Y / FMath::Abs(Dir.Y) : BIG_NUMBER);
				Screen = Centre + Dir * T;
			}
			if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(MarkerRoot->Slot))
			{
				S->SetPosition(Screen + FVector2D(0.f, -4.f * FMath::Sin(MarkerClock * 3.2f)));
			}
			MarkerText->SetText(FText::FromString(FString::Printf(TEXT("%s  %dm"), *Marker->Label, FMath::RoundToInt(Dist / 100.f))));
		}
	}
	MarkerAlpha = FMath::FInterpConstantTo(MarkerAlpha, Target, Dt, 3.f);
	MarkerRoot->SetVisibility(MarkerAlpha > 0.01f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	MarkerRoot->SetRenderOpacity(MarkerAlpha * (0.8f + 0.2f * FMath::Sin(MarkerClock * 3.2f)));
}

void UBBStoryHUD::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (!ObjectivePanel)
	{
		return;
	}
	const UBBStorySubsystem* Story = GetStory();
	TickObjective(InDeltaTime);
	TickSubtitle(InDeltaTime, Story);
	TickBeatGuide(InDeltaTime, Story);
	TickSession(InDeltaTime, Story);

	TickFlashback(InDeltaTime);
	TickMarker(InDeltaTime, Story);
	TickRadio(InDeltaTime);

	if (MovieClock >= 0.f && MovieHint)
	{
		// skip hint: in after 0.6 s, out after 4 s
		MovieClock += InDeltaTime;
		const float A = Smooth01((MovieClock - 0.6f) / 0.4f) * (1.f - Smooth01((MovieClock - 4.f) / 0.8f));
		MovieHint->SetRenderOpacity(0.75f * A);
		MovieHint->SetVisibility(A > 0.f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}

	if (ToastTime >= 0.f)
	{
		ToastTime += InDeltaTime;
		ToastPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
		ToastPanel->SetRenderOpacity(Smooth01(ToastTime / 0.15f) * (1.f - Smooth01((ToastTime - 2.2f) / 0.4f)));
		if (ToastTime > 2.6f)
		{
			ToastTime = -1.f;
			ToastPanel->SetVisibility(ESlateVisibility::Collapsed);
		}
	}
}
