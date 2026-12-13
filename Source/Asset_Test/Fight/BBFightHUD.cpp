// [AI: Claude, ChatGPT] 시작 - 전투 HUD(판정 표시·게이지·점수·공연 평가) 코드 초안 생성 후 팀원이 수정
#include "Fight/BBFightHUD.h"

#include "Fight/BBBeatFight.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Styling/CoreStyle.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Blueprint/WidgetLayoutLibrary.h"

namespace
{
	const FLinearColor FWhite(0.92f, 0.94f, 0.98f, 1.f);
	const FLinearColor FMuted(0.50f, 0.55f, 0.65f, 1.f);
	const FLinearColor FCyan(0.25f, 0.78f, 1.f, 1.f);
	const FLinearColor FLeon(0.30f, 0.85f, 1.f, 1.f);

	const FLinearColor FGold(1.f, 0.8f, 0.3f, 1.f);
	const FLinearColor FMagenta(1.f, 0.4f, 0.85f, 1.f);

	constexpr float BossBarW = 760.f;
	constexpr float GaugeBarW = 320.f;
	constexpr float NoteSize = 92.f;
	constexpr float NoteSpread = 135.f;   // rings sit around the opponent's chest (head up, chest left, hand right, foot down)
	constexpr int32 MeterSegCount = 20;
	constexpr float MeterSegW = 13.f;
	constexpr float MeterGap = 3.f;
	constexpr float MeterMaxH = 34.f;

	/** Resting height of a meter segment: a gentle volume wedge from left to right. */
	float MeterBaseH(int32 i)
	{
		return 11.f + 11.f * static_cast<float>(i) / (MeterSegCount - 1);
	}

	FString KeyLabel(const FString& K)
	{
		if (K == TEXT("LMB")) { return TEXT("좌클릭"); }
		if (K == TEXT("RMB")) { return TEXT("우클릭"); }
		return K;
	}

	FKey KeyOf(const FString& K)
	{
		if (K == TEXT("LMB")) { return EKeys::LeftMouseButton; }
		if (K == TEXT("RMB")) { return EKeys::RightMouseButton; }
		if (K == TEXT("Space")) { return EKeys::SpaceBar; }
		return FKey(*K);
	}

	UTextBlock* FText_(UWidgetTree* Tree, int32 Size, const FLinearColor& Color, const TCHAR* Face = TEXT("Bold"))
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>();
		T->SetFont(FCoreStyle::GetDefaultFontStyle(Face, Size));
		T->SetColorAndOpacity(FSlateColor(Color));
		T->SetShadowOffset(FVector2D(1.5f, 2.f));
		T->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.9f));
		return T;
	}

	UBorder* FBox_(UWidgetTree* Tree, const FLinearColor& Color)
	{
		UBorder* B = Tree->ConstructWidget<UBorder>();
		B->SetBrushColor(Color);
		B->SetPadding(FMargin(0.f));
		return B;
	}

	USizeBox* FSized(UWidgetTree* Tree, UWidget* Child, float W, float H)
	{
		USizeBox* S = Tree->ConstructWidget<USizeBox>();
		if (W > 0.f) { S->SetWidthOverride(W); }
		if (H > 0.f) { S->SetHeightOverride(H); }
		if (Child) { S->AddChild(Child); }
		return S;
	}

	UCanvasPanelSlot* FPlace(UCanvasPanel* Canvas, UWidget* W, const FVector2D& Anchor, const FVector2D& Align, const FVector2D& Pos)
	{
		UCanvasPanelSlot* S = Canvas->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(Anchor.X, Anchor.Y));
		S->SetAlignment(Align);
		S->SetPosition(Pos);
		S->SetAutoSize(true);
		return S;
	}

	UBorder* FFull(UWidgetTree* Tree, UCanvasPanel* Canvas, const FLinearColor& Color)
	{
		UBorder* B = FBox_(Tree, Color);
		UCanvasPanelSlot* S = Canvas->AddChildToCanvas(B);
		S->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
		S->SetOffsets(FMargin(0.f));
		B->SetVisibility(ESlateVisibility::Collapsed);
		return B;
	}

	FSlateBrush EdgeBrush(const FLinearColor& Color, float Width)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(FLinearColor::Transparent);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(0.f, 0.f, 0.f, 0.f), FSlateColor(Color), Width);
		return B;
	}

	FSlateBrush FrameBrush(const FLinearColor& Fill, const FLinearColor& Outline, float Width)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(3.f, 3.f, 3.f, 3.f), FSlateColor(Outline), Width);
		return B;
	}

	FSlateBrush CircleBrush(const FLinearColor& Fill, const FLinearColor& Outline, float Width)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(0.f, 0.f, 0.f, 0.f), FSlateColor(Outline), Width);
		B.OutlineSettings.RoundingType = ESlateBrushRoundingType::HalfHeightRadius;
		return B;
	}

	FLinearColor KeyColor(const FString& K)
	{
		if (K == TEXT("RMB")) { return FCyan; }
		if (K == TEXT("Q")) { return FMagenta; }
		if (K == TEXT("R")) { return FLinearColor(1.f, 0.3f, 0.25f, 1.f); }
		return FGold;
	}

	FLinearColor JudgeColor(int32 J)
	{
		switch (J)
		{
		case 0: return FCyan;
		case 1: return FLinearColor(0.35f, 0.55f, 1.f, 1.f);
		case 2: return FLinearColor(1.f, 0.62f, 0.25f, 1.f);
		default: return FLinearColor(0.5f, 0.5f, 0.55f, 1.f);
		}
	}

	const TCHAR* JudgeWord(int32 J)
	{
		static const TCHAR* W[4] = { TEXT("PERFECT"), TEXT("GOOD"), TEXT("BAD"), TEXT("MISS") };
		return W[FMath::Clamp(J, 0, 3)];
	}

	float S01(float X)
	{
		X = FMath::Clamp(X, 0.f, 1.f);
		return X * X * (3.f - 2.f * X);
	}

	/** Bar = [trail (white) under fill (color)] inside a dark frame. */
	UOverlay* MakeBar(UWidgetTree* Tree, float W, float H, TObjectPtr<USizeBox>& OutTrail, TObjectPtr<USizeBox>& OutFill, TObjectPtr<UBorder>& OutFillBox, const FLinearColor& Color)
	{
		UOverlay* O = Tree->ConstructWidget<UOverlay>();
		UBorder* Back = FBox_(Tree, FLinearColor(0.02f, 0.02f, 0.04f, 0.75f));
		O->AddChildToOverlay(FSized(Tree, Back, W, H));
		OutTrail = FSized(Tree, FBox_(Tree, FLinearColor(1.f, 0.95f, 0.85f, 0.85f)), W, H);
		UOverlaySlot* TS = O->AddChildToOverlay(OutTrail);
		TS->SetHorizontalAlignment(HAlign_Left);
		OutFillBox = FBox_(Tree, Color);
		OutFill = FSized(Tree, OutFillBox, W, H);
		UOverlaySlot* FS = O->AddChildToOverlay(OutFill);
		FS->SetHorizontalAlignment(HAlign_Left);
		// Gloss line on top of the bar.
		UOverlaySlot* GS = O->AddChildToOverlay(FSized(Tree, FBox_(Tree, FLinearColor(1.f, 1.f, 1.f, 0.18f)), W, 2.f));
		GS->SetVerticalAlignment(VAlign_Top);
		return O;
	}
}

TSharedRef<SWidget> UBBFightHUD::RebuildWidget()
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

void UBBFightHUD::Build()
{
	RootCanvas = WidgetTree->ConstructWidget<UCanvasPanel>();
	WidgetTree->RootWidget = RootCanvas;
	UCanvasPanel* Root = RootCanvas;

	// ---- hurt vignette (under the bars) ----
	HurtEdgeSoft = FFull(WidgetTree, Root, FLinearColor::White);
	HurtEdgeSoft->SetBrush(EdgeBrush(FLinearColor(0.85f, 0.02f, 0.02f, 0.28f), 120.f));
	HurtEdge = FFull(WidgetTree, Root, FLinearColor::White);
	HurtEdge->SetBrush(EdgeBrush(FLinearColor(1.f, 0.05f, 0.03f, 0.55f), 34.f));

	// ---- Leon, top-left corner: volume meter + echo pips ----
	PlayerPanel = WidgetTree->ConstructWidget<UBorder>();
	PlayerPanel->SetBrush(FrameBrush(FLinearColor(0.01f, 0.02f, 0.04f, 0.55f), FLinearColor(FLeon.R, FLeon.G, FLeon.B, 0.25f), 1.f));
	PlayerPanel->SetPadding(FMargin(14.f, 10.f, 16.f, 10.f));
	UVerticalBox* PBox = WidgetTree->ConstructWidget<UVerticalBox>();
	PlayerPanel->AddChild(PBox);
	UHorizontalBox* PHead = WidgetTree->ConstructWidget<UHorizontalBox>();
	PBox->AddChildToVerticalBox(PHead)->SetPadding(FMargin(0.f, 0.f, 0.f, 6.f));
	UTextBlock* PName = FText_(WidgetTree, 20, FLeon);
	PName->SetText(FText::FromString(TEXT("레온")));
	PHead->AddChildToHorizontalBox(PName)->SetVerticalAlignment(VAlign_Bottom);
	UTextBlock* PSub = FText_(WidgetTree, 11, FMuted, TEXT("Regular"));
	PSub->SetText(FText::FromString(TEXT("LEON  ·  VOLUME")));
	UHorizontalBoxSlot* PSubSlot = PHead->AddChildToHorizontalBox(PSub);
	PSubSlot->SetPadding(FMargin(10.f, 0.f, 0.f, 3.f));
	PSubSlot->SetVerticalAlignment(VAlign_Bottom);
	PSubSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
	PlayerValue = FText_(WidgetTree, 17, FWhite);
	PHead->AddChildToHorizontalBox(PlayerValue)->SetVerticalAlignment(VAlign_Bottom);
	// 20 level segments, rising like a volume wedge, bottom-aligned so they can jump on the beat.
	USizeBox* MeterHolder = WidgetTree->ConstructWidget<USizeBox>();
	MeterHolder->SetHeightOverride(MeterMaxH + 10.f);
	UHorizontalBox* Meter = WidgetTree->ConstructWidget<UHorizontalBox>();
	MeterHolder->AddChild(Meter);
	for (int32 i = 0; i < MeterSegCount; ++i)
	{
		UBorder* Seg = FBox_(WidgetTree, FLeon);
		USizeBox* SegSize = FSized(WidgetTree, Seg, MeterSegW, MeterBaseH(i));
		UHorizontalBoxSlot* SS = Meter->AddChildToHorizontalBox(SegSize);
		SS->SetVerticalAlignment(VAlign_Bottom);
		SS->SetPadding(FMargin(0.f, 0.f, MeterGap, 0.f));
		MeterSizes.Add(SegSize);
		MeterSegs.Add(Seg);
	}
	PBox->AddChildToVerticalBox(MeterHolder);
	// Echo pips (just-dodge counter stack).
	UHorizontalBox* ERow = WidgetTree->ConstructWidget<UHorizontalBox>();
	PBox->AddChildToVerticalBox(ERow)->SetPadding(FMargin(0.f, 7.f, 0.f, 0.f));
	EchoLabel = FText_(WidgetTree, 11, FMuted);
	EchoLabel->SetText(FText::FromString(TEXT("ECHO")));
	ERow->AddChildToHorizontalBox(EchoLabel)->SetVerticalAlignment(VAlign_Center);
	for (int32 i = 0; i < 3; ++i)
	{
		UBorder* Pip = FBox_(WidgetTree, FLinearColor(0.15f, 0.2f, 0.28f, 0.8f));
		USizeBox* PipSize = FSized(WidgetTree, Pip, 9.f, 9.f);
		PipSize->SetRenderTransformAngle(45.f);
		PipSize->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		UHorizontalBoxSlot* PS = ERow->AddChildToHorizontalBox(PipSize);
		PS->SetPadding(FMargin(i == 0 ? 10.f : 7.f, 0.f, 0.f, 0.f));
		PS->SetVerticalAlignment(VAlign_Center);
		EchoPips.Add(Pip);
	}
	UTextBlock* EchoHint = FText_(WidgetTree, 10, FMuted, TEXT("Regular"));
	EchoHint->SetText(FText::FromString(TEXT("타격 박자에 회피 → 다음 박자 반격")));
	ERow->AddChildToHorizontalBox(EchoHint)->SetPadding(FMargin(12.f, 0.f, 0.f, 0.f));
	FPlace(Root, PlayerPanel, FVector2D(0.f, 0.f), FVector2D(0.f, 0.f), FVector2D(28.f, 24.f));

	// ---- Rehearsal cue card (tutorial), under Leon's meter ----
	TutPanel = WidgetTree->ConstructWidget<UBorder>();
	TutPanel->SetBrush(FrameBrush(FLinearColor(0.01f, 0.03f, 0.06f, 0.72f), FLinearColor(FCyan.R, FCyan.G, FCyan.B, 0.45f), 1.5f));
	TutPanel->SetPadding(FMargin(16.f, 12.f, 18.f, 14.f));
	UVerticalBox* TBox = WidgetTree->ConstructWidget<UVerticalBox>();
	TutPanel->AddChild(TBox);
	TutStep = FText_(WidgetTree, 11, FCyan);
	TBox->AddChildToVerticalBox(TutStep);
	UHorizontalBox* TTitleRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	TBox->AddChildToVerticalBox(TTitleRow)->SetPadding(FMargin(0.f, 2.f, 0.f, 8.f));
	TutTitle = FText_(WidgetTree, 24, FWhite);
	TTitleRow->AddChildToHorizontalBox(TutTitle)->SetVerticalAlignment(VAlign_Bottom);
	TutCount = FText_(WidgetTree, 18, FCyan);
	UHorizontalBoxSlot* TCS = TTitleRow->AddChildToHorizontalBox(TutCount);
	TCS->SetPadding(FMargin(16.f, 0.f, 0.f, 2.f));
	TCS->SetVerticalAlignment(VAlign_Bottom);
	TutKeysRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	TBox->AddChildToVerticalBox(TutKeysRow);
	TutDotsRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	TBox->AddChildToVerticalBox(TutDotsRow)->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
	for (int32 i = 0; i < 12; ++i)
	{
		UBorder* Dot = FBox_(WidgetTree, FLinearColor(0.2f, 0.24f, 0.3f, 0.8f));
		TutDotsRow->AddChildToHorizontalBox(FSized(WidgetTree, Dot, 18.f, 8.f))->SetPadding(FMargin(0.f, 0.f, 4.f, 0.f));
		TutDotBoxes.Add(Dot);
	}
	TutHint = FText_(WidgetTree, 13, FMuted, TEXT("Regular"));
	TutHint->SetAutoWrapText(true);
	TutHint->SetWrapTextAt(360.f);
	TBox->AddChildToVerticalBox(TutHint)->SetPadding(FMargin(0.f, 9.f, 0.f, 0.f));
	FPlace(Root, TutPanel, FVector2D(0.f, 0.f), FVector2D(0.f, 0.f), FVector2D(28.f, 150.f));
	TutPanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Opponent / progress, top-centre ----
	BossPanel = FBox_(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.f));
	UVerticalBox* BBox = WidgetTree->ConstructWidget<UVerticalBox>();
	BossPanel->AddChild(BBox);
	UHorizontalBox* BHead = WidgetTree->ConstructWidget<UHorizontalBox>();
	BBox->AddChildToVerticalBox(BHead)->SetPadding(FMargin(2.f, 0.f, 2.f, 6.f));
	BossName = FText_(WidgetTree, 22, FWhite);
	BHead->AddChildToHorizontalBox(BossName)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
	BossSection = FText_(WidgetTree, 14, FMuted);
	BHead->AddChildToHorizontalBox(BossSection)->SetVerticalAlignment(VAlign_Bottom);
	BossFrame = WidgetTree->ConstructWidget<UBorder>();
	BossFrame->SetBrush(FrameBrush(FLinearColor(0.f, 0.f, 0.f, 0.f), FLinearColor(1.f, 1.f, 1.f, 0.3f), 1.5f));
	BossFrame->SetPadding(FMargin(3.f));
	BossFrame->AddChild(MakeBar(WidgetTree, BossBarW, 18.f, BossTrailSize, BossFillSize, BossFill, FLinearColor(1.f, 0.2f, 0.1f, 1.f)));
	BBox->AddChildToVerticalBox(BossFrame);
	BossValue = FText_(WidgetTree, 13, FMuted, TEXT("Regular"));
	BossValue->SetJustification(ETextJustify::Right);
	BBox->AddChildToVerticalBox(BossValue)->SetPadding(FMargin(0.f, 4.f, 2.f, 0.f));
	FPlace(Root, BossPanel, FVector2D(0.5f, 0.f), FVector2D(0.5f, 0.f), FVector2D(0.f, 36.f));

	// ---- BREAK gauge, bottom-right ----
	GaugePanel = WidgetTree->ConstructWidget<UBorder>();
	GaugePanel->SetBrush(FrameBrush(FLinearColor(0.01f, 0.02f, 0.04f, 0.6f), FLinearColor(FGold.R, FGold.G, FGold.B, 0.3f), 1.f));
	GaugePanel->SetPadding(FMargin(16.f, 10.f, 18.f, 12.f));
	UVerticalBox* GBox = WidgetTree->ConstructWidget<UVerticalBox>();
	GaugePanel->AddChild(GBox);
	UHorizontalBox* GHead = WidgetTree->ConstructWidget<UHorizontalBox>();
	GBox->AddChildToVerticalBox(GHead)->SetPadding(FMargin(0.f, 0.f, 0.f, 6.f));
	UTextBlock* GName = FText_(WidgetTree, 20, FGold);
	GName->SetText(FText::FromString(TEXT("BREAK")));
	GHead->AddChildToHorizontalBox(GName)->SetVerticalAlignment(VAlign_Bottom);
	UTextBlock* GSub = FText_(WidgetTree, 11, FMuted, TEXT("Regular"));
	GSub->SetText(FText::FromString(TEXT("특수 공격 게이지")));
	UHorizontalBoxSlot* GSubSlot = GHead->AddChildToHorizontalBox(GSub);
	GSubSlot->SetPadding(FMargin(10.f, 0.f, 0.f, 3.f));
	GSubSlot->SetVerticalAlignment(VAlign_Bottom);
	GSubSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
	GaugeValue = FText_(WidgetTree, 17, FWhite);
	GHead->AddChildToHorizontalBox(GaugeValue)->SetVerticalAlignment(VAlign_Bottom);
	GaugeFrame = WidgetTree->ConstructWidget<UBorder>();
	GaugeFrame->SetBrush(FrameBrush(FLinearColor(0.f, 0.f, 0.f, 0.f), FLinearColor(1.f, 1.f, 1.f, 0.3f), 1.5f));
	GaugeFrame->SetPadding(FMargin(3.f));
	GaugeFrame->AddChild(MakeBar(WidgetTree, GaugeBarW, 16.f, GaugeTrailSize, GaugeFillSize, GaugeFill, FGold));
	GBox->AddChildToVerticalBox(GaugeFrame);
	UHorizontalBox* GRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	GaugeKeyRow = GRow;
	GBox->AddChildToVerticalBox(GRow)->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
	GaugeKey = WidgetTree->ConstructWidget<UBorder>();
	GaugeKey->SetPadding(FMargin(10.f, 3.f));
	UTextBlock* GKeyText = FText_(WidgetTree, 15, FWhite);
	GKeyText->SetText(FText::FromString(TEXT("Q")));
	GaugeKey->AddChild(GKeyText);
	GRow->AddChildToHorizontalBox(GaugeKey)->SetVerticalAlignment(VAlign_Center);
	GaugeHint = FText_(WidgetTree, 13, FMuted, TEXT("Regular"));
	UHorizontalBoxSlot* GHintSlot = GRow->AddChildToHorizontalBox(GaugeHint);
	GHintSlot->SetPadding(FMargin(10.f, 0.f, 0.f, 0.f));
	GHintSlot->SetVerticalAlignment(VAlign_Center);
	// E: key cap + cooldown bar + text.
	UHorizontalBox* ESkRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	SkillERow = ESkRow;
	GBox->AddChildToVerticalBox(ESkRow)->SetPadding(FMargin(0.f, 8.f, 0.f, 0.f));
	SkillEKey = WidgetTree->ConstructWidget<UBorder>();
	SkillEKey->SetPadding(FMargin(11.f, 3.f));
	UTextBlock* EKeyText = FText_(WidgetTree, 15, FWhite);
	EKeyText->SetText(FText::FromString(TEXT("E")));
	SkillEKey->AddChild(EKeyText);
	ESkRow->AddChildToHorizontalBox(SkillEKey)->SetVerticalAlignment(VAlign_Center);
	UOverlay* EBar = WidgetTree->ConstructWidget<UOverlay>();
	EBar->AddChildToOverlay(FSized(WidgetTree, FBox_(WidgetTree, FLinearColor(0.08f, 0.1f, 0.14f, 0.9f)), 90.f, 6.f));
	SkillEFill = FSized(WidgetTree, FBox_(WidgetTree, FLinearColor(1.f, 0.62f, 0.25f, 1.f)), 90.f, 6.f);
	EBar->AddChildToOverlay(SkillEFill)->SetHorizontalAlignment(HAlign_Left);
	UHorizontalBoxSlot* EBarSlot = ESkRow->AddChildToHorizontalBox(EBar);
	EBarSlot->SetPadding(FMargin(10.f, 0.f, 0.f, 0.f));
	EBarSlot->SetVerticalAlignment(VAlign_Center);
	SkillEText = FText_(WidgetTree, 13, FMuted, TEXT("Regular"));
	UHorizontalBoxSlot* ETextSlot = ESkRow->AddChildToHorizontalBox(SkillEText);
	ETextSlot->SetPadding(FMargin(10.f, 0.f, 0.f, 0.f));
	ETextSlot->SetVerticalAlignment(VAlign_Center);
	// R: (2026-12-08) only a big glowing key cap, no words - it pulses on the beat once revealed.
	UHorizontalBox* RRowU = WidgetTree->ConstructWidget<UHorizontalBox>();
	UltRow = RRowU;
	GBox->AddChildToVerticalBox(RRowU)->SetPadding(FMargin(0.f, 10.f, 0.f, 2.f));
	// (2026-12-08) [Q] ▶ before the R cap: the order of the keys, without words.
	UltChainQ = WidgetTree->ConstructWidget<UBorder>();
	UltChainQ->SetPadding(FMargin(10.f, 3.f));
	UltChainQ->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
	UTextBlock* ChainQText = FText_(WidgetTree, 15, FWhite);
	ChainQText->SetText(FText::FromString(TEXT("Q")));
	UltChainQ->AddChild(ChainQText);
	RRowU->AddChildToHorizontalBox(UltChainQ)->SetVerticalAlignment(VAlign_Center);
	UltChainArrow = FText_(WidgetTree, 16, FMuted);
	UltChainArrow->SetText(FText::FromString(TEXT("▶")));
	UHorizontalBoxSlot* ArrowSlot = RRowU->AddChildToHorizontalBox(UltChainArrow);
	ArrowSlot->SetPadding(FMargin(8.f, 0.f, 8.f, 0.f));
	ArrowSlot->SetVerticalAlignment(VAlign_Center);
	UltKey = WidgetTree->ConstructWidget<UBorder>();
	UltKey->SetPadding(FMargin(18.f, 4.f));
	UltKey->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
	UltKeyText = FText_(WidgetTree, 26, FWhite);
	UltKeyText->SetText(FText::FromString(TEXT("R")));
	UltKey->AddChild(UltKeyText);
	RRowU->AddChildToHorizontalBox(UltKey)->SetVerticalAlignment(VAlign_Center);
	UltText = FText_(WidgetTree, 13, FMuted, TEXT("Regular"));
	UHorizontalBoxSlot* UltTextSlot = RRowU->AddChildToHorizontalBox(UltText);
	UltTextSlot->SetPadding(FMargin(12.f, 0.f, 0.f, 0.f));
	UltTextSlot->SetVerticalAlignment(VAlign_Center);
	FPlace(Root, GaugePanel, FVector2D(1.f, 1.f), FVector2D(1.f, 1.f), FVector2D(-32.f, -36.f));

	// Controls reminder above the gauge.
	UTextBlock* Controls = FText_(WidgetTree, 12, FMuted, TEXT("Regular"));
	ControlsText = Controls;
	Controls->SetText(FText::FromString(TEXT("좌클릭 공격 (박자에 맞춰 · 4번째 = 피니시)     우클릭 회피 (타격 박자 = 반격)     E 회전 킥     Q 비트 브레이크     Space 점프")));
	FPlace(Root, Controls, FVector2D(1.f, 1.f), FVector2D(1.f, 1.f), FVector2D(-36.f, -212.f));

	// ---- Score, top-right ----
	ScorePanel = WidgetTree->ConstructWidget<UBorder>();
	ScorePanel->SetBrush(FrameBrush(FLinearColor(0.01f, 0.02f, 0.04f, 0.5f), FLinearColor(1.f, 1.f, 1.f, 0.12f), 1.f));
	ScorePanel->SetPadding(FMargin(16.f, 8.f, 18.f, 10.f));
	UVerticalBox* ScBox = WidgetTree->ConstructWidget<UVerticalBox>();
	ScorePanel->AddChild(ScBox);
	UTextBlock* ScLabel = FText_(WidgetTree, 11, FMuted);
	ScLabel->SetText(FText::FromString(TEXT("SCORE")));
	ScBox->AddChildToVerticalBox(ScLabel)->SetHorizontalAlignment(HAlign_Right);
	ScoreValue = FText_(WidgetTree, 34, FWhite);
	ScoreValue->SetRenderTransformPivot(FVector2D(1.f, 0.5f));
	ScBox->AddChildToVerticalBox(ScoreValue)->SetHorizontalAlignment(HAlign_Right);
	ScoreCounts = FText_(WidgetTree, 11, FMuted, TEXT("Regular"));
	ScBox->AddChildToVerticalBox(ScoreCounts)->SetHorizontalAlignment(HAlign_Right);
	FPlace(Root, ScorePanel, FVector2D(1.f, 0.f), FVector2D(1.f, 0.f), FVector2D(-28.f, 62.f));

	// ---- BEAT BREAK notes: target ring + closing approach ring + key, placed on the opponent each frame ----
	// (4 notes + the R ENCORE note, drawn big in the middle.)
	for (int32 i = 0; i < 5; ++i)
	{
		UOverlay* O = WidgetTree->ConstructWidget<UOverlay>();
		UBorder* A = WidgetTree->ConstructWidget<UBorder>();
		A->SetBrush(CircleBrush(FLinearColor::Transparent, FLinearColor::White, 4.f));
		USizeBox* AS = FSized(WidgetTree, A, NoteSize, NoteSize);
		UOverlaySlot* ASl = O->AddChildToOverlay(AS);
		ASl->SetHorizontalAlignment(HAlign_Center);
		ASl->SetVerticalAlignment(VAlign_Center);
		UBorder* T = WidgetTree->ConstructWidget<UBorder>();
		T->SetBrush(CircleBrush(FLinearColor(0.02f, 0.02f, 0.05f, 0.55f), FGold, 3.f));
		UOverlaySlot* TSl = O->AddChildToOverlay(FSized(WidgetTree, T, NoteSize, NoteSize));
		TSl->SetHorizontalAlignment(HAlign_Center);
		TSl->SetVerticalAlignment(VAlign_Center);
		UTextBlock* K = FText_(WidgetTree, 17, FWhite);
		K->SetJustification(ETextJustify::Center);
		UOverlaySlot* KSl = O->AddChildToOverlay(K);
		KSl->SetHorizontalAlignment(HAlign_Center);
		KSl->SetVerticalAlignment(VAlign_Center);
		UTextBlock* J = FText_(WidgetTree, 22, FWhite);
		J->SetJustification(ETextJustify::Center);
		UOverlaySlot* JSl = O->AddChildToOverlay(J);
		JSl->SetHorizontalAlignment(HAlign_Center);
		JSl->SetVerticalAlignment(VAlign_Top);
		JSl->SetPadding(FMargin(0.f, 18.f, 0.f, 0.f));
		USizeBox* Holder = FSized(WidgetTree, O, NoteSize * 2.8f, NoteSize * 2.8f);
		UCanvasPanelSlot* CS = FPlace(Root, Holder, FVector2D(0.f, 0.f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
		Holder->SetVisibility(ESlateVisibility::Collapsed);
		NoteRoots.Add(O);
		NoteSlots.Add(CS);
		NoteApproachSizes.Add(AS);
		NoteApproach.Add(A);
		NoteTarget.Add(T);
		NoteKeys.Add(K);
		NoteJudges.Add(J);
	}

	// ---- Tutorial explanation card, left-middle (the robot stands still meanwhile) ----
	ExPanel = WidgetTree->ConstructWidget<UBorder>();
	ExPanel->SetBrush(FrameBrush(FLinearColor(0.01f, 0.03f, 0.06f, 0.86f), FLinearColor(FCyan.R, FCyan.G, FCyan.B, 0.6f), 2.f));
	ExPanel->SetPadding(FMargin(26.f, 18.f, 28.f, 18.f));
	UVerticalBox* XBox = WidgetTree->ConstructWidget<UVerticalBox>();
	ExPanel->AddChild(XBox);
	ExStep = FText_(WidgetTree, 12, FCyan);
	XBox->AddChildToVerticalBox(ExStep);
	ExTitle = FText_(WidgetTree, 34, FWhite);
	XBox->AddChildToVerticalBox(ExTitle)->SetPadding(FMargin(0.f, 2.f, 0.f, 10.f));
	ExBody = FText_(WidgetTree, 17, FLinearColor(0.85f, 0.9f, 0.97f, 1.f), TEXT("Regular"));
	ExBody->SetAutoWrapText(true);
	ExBody->SetWrapTextAt(640.f);
	ExBody->SetLineHeightPercentage(1.15f);
	XBox->AddChildToVerticalBox(ExBody);
	ExKeysRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	XBox->AddChildToVerticalBox(ExKeysRow)->SetPadding(FMargin(0.f, 14.f, 0.f, 0.f));
	UOverlay* XBar = WidgetTree->ConstructWidget<UOverlay>();
	XBar->AddChildToOverlay(FSized(WidgetTree, FBox_(WidgetTree, FLinearColor(0.1f, 0.14f, 0.2f, 0.9f)), 640.f, 4.f));
	ExBarSize = FSized(WidgetTree, FBox_(WidgetTree, FCyan), 0.f, 4.f);
	XBar->AddChildToOverlay(ExBarSize)->SetHorizontalAlignment(HAlign_Left);
	XBox->AddChildToVerticalBox(XBar)->SetPadding(FMargin(0.f, 16.f, 0.f, 0.f));
	UTextBlock* XHint = FText_(WidgetTree, 12, FMuted, TEXT("Regular"));
	XHint->SetText(FText::FromString(TEXT("Enter  —  바로 연습 시작          설명 중에는 로봇이 움직이지 않습니다")));
	XBox->AddChildToVerticalBox(XHint)->SetPadding(FMargin(0.f, 6.f, 0.f, 0.f));
	FPlace(Root, ExPanel, FVector2D(0.f, 0.5f), FVector2D(0.f, 0.5f), FVector2D(28.f, 40.f));
	ExPanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Name card, left-middle ----
	NameCard = FBox_(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.62f));
	UHorizontalBox* CRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	NameCard->AddChild(CRow);
	CRow->AddChildToHorizontalBox(FSized(WidgetTree, FBox_(WidgetTree, FLinearColor(1.f, 0.2f, 0.1f, 1.f)), 6.f, 0.f))->SetVerticalAlignment(VAlign_Fill);
	UVerticalBox* CBox = WidgetTree->ConstructWidget<UVerticalBox>();
	CRow->AddChildToHorizontalBox(CBox)->SetPadding(FMargin(26.f, 16.f, 60.f, 18.f));
	CardTitle = FText_(WidgetTree, 16, FMuted);
	CBox->AddChildToVerticalBox(CardTitle);
	CardBig = FText_(WidgetTree, 72, FWhite);
	CBox->AddChildToVerticalBox(CardBig)->SetPadding(FMargin(0.f, -6.f, 0.f, -6.f));
	CardName = FText_(WidgetTree, 22, FWhite, TEXT("Regular"));
	CBox->AddChildToVerticalBox(CardName);
	FPlace(Root, NameCard, FVector2D(0.f, 0.5f), FVector2D(0.f, 0.5f), FVector2D(0.f, 40.f));
	NameCard->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Centre text ----
	UVerticalBox* CenterBox = WidgetTree->ConstructWidget<UVerticalBox>();
	CenterText = FText_(WidgetTree, 96, FWhite);
	CenterText->SetJustification(ETextJustify::Center);
	CenterBox->AddChildToVerticalBox(CenterText)->SetHorizontalAlignment(HAlign_Center);
	CenterSub = FText_(WidgetTree, 22, FWhite, TEXT("Regular"));
	CenterSub->SetJustification(ETextJustify::Center);
	CenterBox->AddChildToVerticalBox(CenterSub)->SetHorizontalAlignment(HAlign_Center);
	FPlace(Root, CenterBox, FVector2D(0.5f, 0.4f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);

	// ---- R reveal stamp (2026-12-08): two burst rings + a big key cap with "R" ----
	{
		UOverlay* O = WidgetTree->ConstructWidget<UOverlay>();
		RStamp = O;
		RStampRing = WidgetTree->ConstructWidget<UBorder>();
		RStampRing->SetBrush(CircleBrush(FLinearColor::Transparent, FLinearColor(1.f, 0.35f, 0.3f, 1.f), 6.f));
		RStampRingSize = FSized(WidgetTree, RStampRing, 160.f, 160.f);
		UOverlaySlot* R1 = O->AddChildToOverlay(RStampRingSize);
		R1->SetHorizontalAlignment(HAlign_Center);
		R1->SetVerticalAlignment(VAlign_Center);
		RStampRing2 = WidgetTree->ConstructWidget<UBorder>();
		RStampRing2->SetBrush(CircleBrush(FLinearColor::Transparent, FLinearColor(1.f, 0.85f, 0.4f, 1.f), 3.f));
		RStampRing2Size = FSized(WidgetTree, RStampRing2, 160.f, 160.f);
		UOverlaySlot* R2 = O->AddChildToOverlay(RStampRing2Size);
		R2->SetHorizontalAlignment(HAlign_Center);
		R2->SetVerticalAlignment(VAlign_Center);
		RStampKey = WidgetTree->ConstructWidget<UBorder>();
		RStampKey->SetPadding(FMargin(0.f));
		RStampLetter = FText_(WidgetTree, 92, FWhite);
		RStampLetter->SetText(FText::FromString(TEXT("R")));
		RStampLetter->SetJustification(ETextJustify::Center);
		RStampKey->SetHorizontalAlignment(HAlign_Center);
		RStampKey->SetVerticalAlignment(VAlign_Center);
		RStampKey->AddChild(RStampLetter);
		UOverlaySlot* KS = O->AddChildToOverlay(FSized(WidgetTree, RStampKey, 150.f, 150.f));
		KS->SetHorizontalAlignment(HAlign_Center);
		KS->SetVerticalAlignment(VAlign_Center);
		RStampSlot = FPlace(Root, O, FVector2D(0.5f, 0.42f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
		O->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		O->SetVisibility(ESlateVisibility::Collapsed);
	}

	RetryText = FText_(WidgetTree, 22, FWhite);
	RetryText->SetJustification(ETextJustify::Center);
	FPlace(Root, RetryText, FVector2D(0.5f, 0.62f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	RetryText->SetVisibility(ESlateVisibility::Collapsed);

	// ---- Result ("공연 평가"), centre ----
	ResultPanel = WidgetTree->ConstructWidget<UBorder>();
	ResultPanel->SetBrush(FrameBrush(FLinearColor(0.01f, 0.02f, 0.04f, 0.86f), FLinearColor(FGold.R, FGold.G, FGold.B, 0.55f), 2.f));
	ResultPanel->SetPadding(FMargin(40.f, 24.f, 44.f, 24.f));
	UVerticalBox* RBox = WidgetTree->ConstructWidget<UVerticalBox>();
	ResultPanel->AddChild(RBox);
	UTextBlock* RTitle = FText_(WidgetTree, 16, FGold);
	RTitle->SetText(FText::FromString(TEXT("공연 평가   ·   PERFORMANCE")));
	RBox->AddChildToVerticalBox(RTitle);
	UHorizontalBox* RRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	RBox->AddChildToVerticalBox(RRow)->SetPadding(FMargin(0.f, 6.f, 0.f, 0.f));
	ResultRank = FText_(WidgetTree, 120, FGold);
	ResultRank->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
	RRow->AddChildToHorizontalBox(FSized(WidgetTree, ResultRank, 130.f, 0.f))->SetVerticalAlignment(VAlign_Center);
	UVerticalBox* RCol = WidgetTree->ConstructWidget<UVerticalBox>();
	UHorizontalBoxSlot* RColSlot = RRow->AddChildToHorizontalBox(RCol);
	RColSlot->SetPadding(FMargin(26.f, 0.f, 0.f, 0.f));
	RColSlot->SetVerticalAlignment(VAlign_Center);
	ResultScore = FText_(WidgetTree, 44, FWhite);
	RCol->AddChildToVerticalBox(ResultScore);
	ResultLines = FText_(WidgetTree, 16, FLinearColor(0.8f, 0.85f, 0.95f, 1.f), TEXT("Regular"));
	ResultLines->SetLineHeightPercentage(1.2f);
	RCol->AddChildToVerticalBox(ResultLines)->SetPadding(FMargin(0.f, 6.f, 0.f, 0.f));
	ResultHint = FText_(WidgetTree, 13, FMuted, TEXT("Regular"));
	RBox->AddChildToVerticalBox(ResultHint)->SetPadding(FMargin(0.f, 14.f, 0.f, 0.f));
	FPlace(Root, ResultPanel, FVector2D(0.5f, 0.5f), FVector2D(0.5f, 0.5f), FVector2D(0.f, 40.f));
	ResultPanel->SetVisibility(ESlateVisibility::Collapsed);

	// ---- hit flash, on top ----
	FlashBox = FFull(WidgetTree, Root, FLinearColor::White);

	SetVisibility(ESlateVisibility::HitTestInvisible);
	SetRenderOpacity(0.f);
}

void UBBFightHUD::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	const ABBBeatFight* F = Fight.Get();
	if (!F || !RootCanvas)
	{
		SetRenderOpacity(0.f);
		return;
	}
	const float Dt = InDeltaTime;
	using EState = ABBBeatFight::EState;
	const EState St = F->GetState();
	const bool bBars = St == EState::Count || St == EState::Fight || St == EState::Down || St == EState::Retry || St == EState::Won;
	Alpha = FMath::FInterpTo(Alpha, F->IsFightUIVisible() ? 1.f : 0.f, Dt, 6.f);
	SetRenderOpacity(Alpha);

	const ESlateVisibility BarVis = bBars ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed;
	PlayerPanel->SetVisibility(BarVis);
	BossPanel->SetVisibility(BarVis);
	GaugePanel->SetVisibility(BarVis);
	ScorePanel->SetVisibility(BarVis);

	const FBBFightSection* Sec = F->GetSection();
	const FLinearColor SecColor = Sec ? Sec->Color : F->OpponentColor;
	const bool bRestore = F->Mode == EBBFightMode::Restore;

	// ---- Leon ----
	const float PF = FMath::Clamp(F->GetPlayerHealthFraction(), 0.f, 1.f);
	TickMeter(F, Dt, bBars);
	TickTutorial(F, Dt);

	// ---- Opponent / restore ----
	const float BF = FMath::Clamp(bRestore ? F->GetSectionProgressFraction() : F->GetOpponentFraction(), 0.f, 1.f);
	BossShown = FMath::FInterpTo(BossShown, BF, Dt, 14.f);
	if (bRestore)
	{
		BossTrail = BossShown;
	}
	else
	{
		BossTrail = BossTrail > BossShown ? FMath::FInterpConstantTo(BossTrail, BossShown, Dt, 0.25f) : BossShown;
	}
	BossFillSize->SetWidthOverride(FMath::Max(BossBarW * BossShown, 0.f));
	BossTrailSize->SetWidthOverride(FMath::Max(BossBarW * BossTrail, 0.f));
	BossFill->SetBrushColor(bRestore ? FCyan : SecColor);
	const bool bShow = F->bNoDefeat;   // the finale: a performance, the bar is the song
	BossName->SetText(FText::FromString(bShow
		? FString::Printf(TEXT("%s  ·  LAST ENCORE"), *F->OpponentName)
		: bRestore
		? FString::Printf(TEXT("%s  ·  기록 복원"), *F->OpponentName)
		: (F->OpponentCardName.IsEmpty() ? F->OpponentName : FString::Printf(TEXT("%s   %s"), *F->OpponentName, *F->OpponentCardName))));
	// (A label that already says "n / m" - Eve's "기록 복원 1 / 3" - is not given the count a second time.)
	BossSection->SetText(FText::FromString(Sec
		? (Sec->Label.Contains(TEXT(" / ")) ? Sec->Label : FString::Printf(TEXT("%s    %d / %d"), *Sec->Label, F->GetSectionIndex() + 1, F->GetSectionCount()))
		: FString()));
	BossSection->SetColorAndOpacity(FSlateColor(FMath::Lerp(FMuted, SecColor, 0.6f)));
	BossValue->SetText(FText::FromString(bShow
		? FString::Printf(TEXT("곡 %d%%"), FMath::RoundToInt(100.f * BF))
		: bRestore
		? FString::Printf(TEXT("복원 %d%%"), FMath::RoundToInt(100.f * BF))
		: FString::Printf(TEXT("%d"), FMath::RoundToInt(F->GetOpponentHealthValue()))));
	// Frame pulses with the beat (stronger on the bar's first beat).
	const float Pulse = F->BeatPulse * (F->bDownbeatPulse ? 1.f : 0.55f);
	BossFrame->SetBrush(FrameBrush(FLinearColor(0.f, 0.f, 0.f, 0.f),
		FLinearColor(FMath::Lerp(1.f, SecColor.R, 0.5f), FMath::Lerp(1.f, SecColor.G, 0.5f), FMath::Lerp(1.f, SecColor.B, 0.5f), 0.25f + 0.7f * Pulse), 1.5f + 2.f * Pulse));
	BossPanel->SetRenderScale(FVector2D(1.f + 0.012f * Pulse));

	// ---- BREAK gauge, score, break notes, result ----
	TickGaugeAndScore(F, Dt, bBars);
	TickBreakNotes(F);
	TickResult(F);

	// ---- Centre text with a pop ----
	if (F->CenterText != LastCenter)
	{
		LastCenter = F->CenterText;
	}
	const float Age = F->CenterAge;
	const float Hold = F->bCenterBig ? 0.75f : 1.6f;
	const float CA = F->CenterText.IsEmpty() ? 0.f : S01(Age / 0.05f) * (1.f - S01((Age - Hold) / 0.3f));
	CenterText->SetText(FText::FromString(F->CenterText));
	CenterText->SetFont(FCoreStyle::GetDefaultFontStyle(TEXT("Bold"), F->bCenterBig ? 104 : 46));
	CenterText->SetColorAndOpacity(FSlateColor(F->CenterColor));
	CenterText->SetRenderOpacity(CA);
	const float Pop = F->bCenterBig ? 1.f + 0.6f * FMath::Exp(-Age * 14.f) : 1.f + 0.15f * FMath::Exp(-Age * 12.f);
	CenterText->SetRenderScale(FVector2D(Pop));
	CenterSub->SetText(FText::FromString(F->CenterSub));
	CenterSub->SetRenderOpacity(CA);
	// During a BEAT BREAK the banners move up, out of the rings around the opponent.
	const FVector2D Lift(0.f, F->IsBreakActive() ? -230.f : 0.f);
	CenterText->SetRenderTranslation(Lift);
	CenterSub->SetRenderTranslation(Lift);

	// ---- Name card: slides in, holds, fades ----
	const float NA = F->NameCardAge;
	if (NA >= 0.f && NA < 4.2f)
	{
		NameCard->SetVisibility(ESlateVisibility::HitTestInvisible);
		const float In = S01(NA / 0.35f);
		NameCard->SetRenderTranslation(FVector2D(-420.f * (1.f - In), 0.f));
		NameCard->SetRenderOpacity(In * (1.f - S01((NA - 3.6f) / 0.6f)));
		CardTitle->SetText(FText::FromString(F->OpponentTitle));
		CardBig->SetText(FText::FromString(F->OpponentCardName.IsEmpty() ? F->OpponentName : F->OpponentCardName));
		CardBig->SetColorAndOpacity(FSlateColor(FMath::Lerp(FWhite, F->OpponentColor, 0.35f)));
		CardName->SetText(FText::FromString(F->OpponentCardName.IsEmpty() ? FString() : F->OpponentName));
	}
	else
	{
		NameCard->SetVisibility(ESlateVisibility::Collapsed);
	}

	// ---- Retry ----
	RetryText->SetVisibility(F->RetryHint.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	RetryText->SetText(FText::FromString(F->RetryHint));

	// ---- Flash / hurt ----
	const float FA = F->FlashStrength * (1.f - S01(F->FlashAge / 0.28f));
	FlashBox->SetVisibility(FA > 0.01f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	FlashBox->SetBrushColor(FLinearColor(F->FlashColor.R, F->FlashColor.G, F->FlashColor.B, 1.f));
	FlashBox->SetRenderOpacity(FMath::Clamp(FA, 0.f, 0.9f));

	const float Low = PF < 0.3f && bBars ? 0.35f + 0.25f * FMath::Sin(GetWorld()->GetTimeSeconds() * 6.f) : 0.f;
	const float HA = FMath::Max(1.f - S01(F->HurtAge / 0.7f), Low);
	HurtEdge->SetVisibility(HA > 0.01f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	HurtEdgeSoft->SetVisibility(HurtEdge->GetVisibility());
	HurtEdge->SetRenderOpacity(HA);
	HurtEdgeSoft->SetRenderOpacity(HA);
}

void UBBFightHUD::TickMeter(const ABBBeatFight* F, float Dt, bool bBars)
{
	const float PF = FMath::Clamp(F->GetPlayerHealthFraction(), 0.f, 1.f);
	PlayerShown = FMath::FInterpTo(PlayerShown, PF, Dt, 18.f);
	PlayerTrail = PlayerTrail > PlayerShown ? FMath::FInterpConstantTo(PlayerTrail, PlayerShown, Dt, 0.35f) : PlayerShown;
	PlayerValue->SetText(FText::FromString(FString::Printf(TEXT("%d"), FMath::RoundToInt(F->GetPlayerHealth()))));
	if (F->BeatPulse > PrevPulse + 0.4f)
	{
		++BeatSeed;
	}
	PrevPulse = F->BeatPulse;
	const float T = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
	const bool bLow = PF < 0.3f;
	const FLinearColor LowCol = FMath::Lerp(FLinearColor(1.f, 0.25f, 0.2f, 1.f), FLeon, 0.5f + 0.5f * FMath::Sin(T * 9.f));
	const float Lit = PlayerShown * MeterSegCount;
	const float Trail = PlayerTrail * MeterSegCount;
	const float Pulse = F->BeatPulse * F->BeatPulse * (F->bDownbeatPulse ? 1.f : 0.7f);
	for (int32 i = 0; i < MeterSegs.Num(); ++i)
	{
		const float Base = MeterBaseH(i);
		const bool bOn = i < Lit;
		// Equalizer jump on the beat: a different shape every beat, only lit segments jump.
		const float Shape = 0.45f + 0.55f * FMath::Abs(FMath::Sin(i * 1.37f + BeatSeed * 2.11f));
		const float H = bOn ? FMath::Min(Base * (1.f + 0.55f * Pulse * Shape), MeterMaxH) : Base;
		MeterSizes[i]->SetHeightOverride(H);
		FLinearColor C;
		if (bOn)
		{
			const bool bPeak = i == FMath::CeilToInt(Lit) - 1;
			C = bLow ? LowCol : (bPeak ? FMath::Lerp(FLeon, FLinearColor::White, 0.55f) : FLeon);
			C.A = (i + 1 > Lit) ? FMath::Clamp(Lit - i, 0.25f, 1.f) : 1.f;
		}
		else if (i < Trail)
		{
			C = FLinearColor(1.f, 0.95f, 0.85f, 0.85f);
		}
		else
		{
			C = FLinearColor(0.06f, 0.08f, 0.12f, 0.75f);
		}
		MeterSegs[i]->SetBrushColor(C);
	}
	const int32 Stack = F->GetEchoStack();
	for (int32 i = 0; i < EchoPips.Num(); ++i)
	{
		const bool bOn = i < Stack;
		EchoPips[i]->SetBrushColor(bOn ? FMath::Lerp(FCyan, FLinearColor::White, 0.5f * F->EchoFlash) : FLinearColor(0.15f, 0.2f, 0.28f, 0.8f));
		EchoPips[i]->SetRenderScale(FVector2D(bOn ? 1.f + 0.5f * F->EchoFlash : 1.f));
	}
	EchoLabel->SetColorAndOpacity(FSlateColor(Stack > 0 ? FCyan : FMuted));
	(void)bBars;
}

void UBBFightHUD::RebuildKeys(UHorizontalBox* Row, const TArray<FString>& Keys, TArray<TObjectPtr<UBorder>>& Boxes, TArray<TObjectPtr<UTextBlock>>& Texts, int32 FontSize)
{
	Row->ClearChildren();
	Boxes.Reset();
	Texts.Reset();
	for (const FString& K : Keys)
	{
		UBorder* Cap = WidgetTree->ConstructWidget<UBorder>();
		Cap->SetPadding(FMargin(12.f, 5.f));
		UTextBlock* Txt = FText_(WidgetTree, FontSize, FWhite);
		Txt->SetText(FText::FromString(KeyLabel(K)));
		Cap->AddChild(Txt);
		Row->AddChildToHorizontalBox(Cap)->SetPadding(FMargin(0.f, 0.f, 8.f, 0.f));
		Boxes.Add(Cap);
		Texts.Add(Txt);
	}
}

void UBBFightHUD::TickKeys(const ABBBeatFight* F, const TArray<FString>& Keys, TArray<TObjectPtr<UBorder>>& Boxes, TArray<TObjectPtr<UTextBlock>>& Texts)
{
	// Key caps light up while held and breathe with the beat.
	const APlayerController* PC = GetOwningPlayer();
	const float Pulse = F->BeatPulse;
	for (int32 i = 0; i < Boxes.Num() && i < Keys.Num() && i < Texts.Num(); ++i)
	{
		const bool bHeld = PC && PC->IsInputKeyDown(KeyOf(Keys[i]));
		Boxes[i]->SetBrush(FrameBrush(bHeld ? FLinearColor(FCyan.R, FCyan.G, FCyan.B, 0.85f) : FLinearColor(0.03f, 0.06f, 0.1f, 0.9f),
			FLinearColor(FCyan.R, FCyan.G, FCyan.B, 0.5f + 0.5f * Pulse), bHeld ? 2.5f : 1.5f));
		Texts[i]->SetColorAndOpacity(FSlateColor(bHeld ? FLinearColor(0.02f, 0.05f, 0.1f, 1.f) : FWhite));
		Boxes[i]->SetRenderScale(FVector2D(bHeld ? 0.94f : 1.f + 0.05f * Pulse));
	}
}

void UBBFightHUD::TickTutorial(const ABBBeatFight* F, float Dt)
{
	ABBBeatFight::FTutorialCard Card;
	if (!F->GetTutorialCard(Card))
	{
		TutPanel->SetVisibility(ESlateVisibility::Collapsed);
		ExPanel->SetVisibility(ESlateVisibility::Collapsed);
		TutKeysShown.Reset();
		TutTitleShown.Reset();
		ExKeysShown.Reset();
		ExTitleShown.Reset();
		return;
	}

	// ---- Explanation: big card, the small cue card waits ----
	if (Card.bExplain)
	{
		TutPanel->SetVisibility(ESlateVisibility::Collapsed);
		TutTitleShown.Reset();
		ExPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
		if (Card.Title != ExTitleShown)
		{
			ExTitleShown = Card.Title;
			ExSlide = 0.f;
		}
		ExSlide = FMath::Min(1.f, ExSlide + Dt / 0.35f);
		ExPanel->SetRenderTranslation(FVector2D(-80.f * (1.f - S01(ExSlide)), 0.f));
		ExPanel->SetRenderOpacity(S01(ExSlide));
		ExStep->SetText(FText::FromString(FString::Printf(TEXT("%s   ·   설명"), *Card.Step)));
		ExTitle->SetText(FText::FromString(Card.Title));
		ExBody->SetText(FText::FromString(Card.Body));
		const FString KeysJoined = FString::Join(Card.Keys, TEXT(" "));
		if (KeysJoined != ExKeysShown)
		{
			ExKeysShown = KeysJoined;
			RebuildKeys(ExKeysRow, Card.Keys, ExKeyBoxes, ExKeyTexts, 18);
		}
		TickKeys(F, Card.Keys, ExKeyBoxes, ExKeyTexts);
		ExBarSize->SetWidthOverride(640.f * Card.ExplainFrac);
		return;
	}
	ExPanel->SetVisibility(ESlateVisibility::Collapsed);
	ExTitleShown.Reset();

	// ---- Practice: small cue card under Leon's meter ----
	TutPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
	if (Card.Title != TutTitleShown)
	{
		TutTitleShown = Card.Title;
		TutSlide = 0.f;
	}
	TutSlide = FMath::Min(1.f, TutSlide + Dt / 0.3f);
	TutPanel->SetRenderTranslation(FVector2D(-60.f * (1.f - S01(TutSlide)), 0.f));
	TutPanel->SetRenderOpacity(S01(TutSlide));
	TutStep->SetText(FText::FromString(Card.Step));
	TutTitle->SetText(FText::FromString(Card.Title));
	TutHint->SetText(FText::FromString(Card.Hint));
	const bool bDone = Card.DoneAge >= 0.f;
	FString CountText;
	if (bDone)
	{
		CountText = TEXT("CLEAR");
	}
	else if (Card.bGaugeStep)
	{
		CountText = FString::Printf(TEXT("%d%%"), FMath::Min(Card.Count, 100));
	}
	else if (Card.Goal > 0)
	{
		CountText = FString::Printf(TEXT("%d / %d"), FMath::Min(Card.Count, Card.Goal), Card.Goal);
	}
	TutCount->SetText(FText::FromString(CountText));
	TutCount->SetColorAndOpacity(FSlateColor(bDone ? FLinearColor(0.4f, 1.f, 0.55f, 1.f) : Card.bGaugeStep ? FGold : FCyan));

	const FString KeysJoined = FString::Join(Card.Keys, TEXT(" "));
	if (KeysJoined != TutKeysShown)
	{
		TutKeysShown = KeysJoined;
		RebuildKeys(TutKeysRow, Card.Keys, TutKeyBoxes, TutKeyTexts, 15);
	}
	TickKeys(F, Card.Keys, TutKeyBoxes, TutKeyTexts);

	// Beat practice: one dot per attempt in its judge colour (PERFECT cyan, GOOD blue, BAD orange, MISS grey).
	const bool bDots = Card.Dots.Num() > 0;
	TutDotsRow->SetVisibility(bDots ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	for (int32 i = 0; i < TutDotBoxes.Num(); ++i)
	{
		TutDotBoxes[i]->SetBrushColor(Card.Dots.IsValidIndex(i) ? JudgeColor(Card.Dots[i]) : FLinearColor(0.2f, 0.24f, 0.3f, 0.8f));
	}
}

void UBBFightHUD::TickGaugeAndScore(const ABBBeatFight* F, float Dt, bool bBars)
{
	const float G = FMath::Clamp(F->GetBreakGauge(), 0.f, 1.f);
	GaugeShown = G < GaugeShown ? G : FMath::FInterpTo(GaugeShown, G, Dt, 10.f);
	GaugeFillSize->SetWidthOverride(GaugeBarW * GaugeShown);
	GaugeTrailSize->SetWidthOverride(GaugeBarW * G);
	const bool bReady = F->IsBreakReady();
	const bool bActive = F->IsBreakActive();
	const float T = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
	const float Pulse = F->BeatPulse;
	const float Fl = F->BreakFlash;
	GaugeValue->SetText(FText::FromString(bActive ? FString(TEXT("BREAK!")) : bReady ? FString(TEXT("READY")) : FString::Printf(TEXT("%d%%"), FMath::FloorToInt(G * 100.f))));
	GaugeValue->SetColorAndOpacity(FSlateColor(bReady || bActive ? FGold : FWhite));
	GaugeFill->SetBrushColor(bReady ? FMath::Lerp(FGold, FLinearColor::White, 0.25f + 0.25f * FMath::Sin(T * 8.f)) : FGold);
	GaugeFrame->SetBrush(FrameBrush(FLinearColor(0.f, 0.f, 0.f, 0.f),
		bReady ? FLinearColor(FGold.R, FGold.G, FGold.B, 0.6f + 0.4f * Pulse) : FLinearColor(1.f, 1.f, 1.f, 0.25f), bReady ? 2.f + 1.5f * Pulse : 1.5f));
	GaugePanel->SetRenderScale(FVector2D(1.f + 0.08f * Fl + (bReady ? 0.015f * Pulse : 0.f)));
	GaugeKey->SetBrush(FrameBrush(bReady ? FLinearColor(FGold.R, FGold.G, FGold.B, 0.85f) : FLinearColor(0.03f, 0.06f, 0.1f, 0.9f),
		bReady ? FGold : FLinearColor(0.35f, 0.4f, 0.5f, 0.7f), 1.5f));
	GaugeHint->SetText(FText::FromString(bActive ? FString(TEXT("원이 안쪽 선에 닿는 박자에 원 안의 키"))
		: bReady ? FString(TEXT("Q — 비트 브레이크!")) : FString(TEXT("박자 맞춰 때리면 차오름 · 가득 차면 Q"))));
	GaugeHint->SetColorAndOpacity(FSlateColor(bReady || bActive ? FGold : FMuted));

	// (2026-12-07 home) What the player can use: E only when turned on, Q and R rows from their tutorial step on.
	{
		const bool bE = F->bEnableSkillE;
		const bool bQ = F->IsTaughtForHUD(1);
		// R ENCORE is a hidden skill: its row and key only show once three BEAT BREAKs revealed it (or during it).
		const bool bR = F->IsUltimateUnlocked() || F->IsEncoreRunning();
		SkillERow->SetVisibility(bE ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		GaugeKeyRow->SetVisibility(bQ ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		UltRow->SetVisibility(bR ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		FString Ctl = TEXT("좌클릭 공격 (박자에 맞춰 · 4번째 = 피니시)");
		if (F->IsTaughtForHUD(0))
		{
			Ctl += TEXT("     우클릭 회피 (타격 박자 = 반격)");
		}
		if (bE)
		{
			Ctl += TEXT("     E 회전 킥");
		}
		if (bQ)
		{
			Ctl += TEXT("     Q 비트 브레이크");
		}
		// (2026-12-08) R gets no line here: its glowing key cap under the gauge says it.
		Ctl += TEXT("     Space 점프");
		ControlsText->SetText(FText::FromString(Ctl));
	}
	// E spin kick: cooldown bar fills back up, the key lights when ready (flash when it comes back).
	{
		const FLinearColor EOrange(1.f, 0.62f, 0.25f, 1.f);
		const float CdF = FMath::Clamp(F->GetCooldownFraction(1), 0.f, 1.f);
		const bool bEReady = CdF <= 0.f;
		const float EFl = F->GetSkillFlash(1);
		SkillEFill->SetWidthOverride(90.f * (1.f - CdF));
		SkillEKey->SetBrush(FrameBrush(bEReady ? FLinearColor(EOrange.R, EOrange.G, EOrange.B, 0.55f + 0.4f * EFl) : FLinearColor(0.03f, 0.06f, 0.1f, 0.9f),
			bEReady ? EOrange : FLinearColor(0.35f, 0.4f, 0.5f, 0.7f), 1.5f));
		SkillEKey->SetRenderScale(FVector2D(1.f + 0.2f * EFl));
		SkillEText->SetText(FText::FromString(bEReady ? FString(TEXT("회전 킥  READY")) : FString::Printf(TEXT("회전 킥  %.1f초"), F->GetCooldownRemaining(1))));
		SkillEText->SetColorAndOpacity(FSlateColor(bEReady ? EOrange : FMuted));
	}
	// R ENCORE: locked (breaks n / 3) or unlocked (glows; burns during the encore).
	{
		const FLinearColor Red(1.f, 0.35f, 0.3f, 1.f);
		const bool bUnlocked = F->IsUltimateUnlocked();
		const bool bEnc = F->IsEncoreRunning();
		// (2026-12-08) Rhythm-game style: no words. The key cap glows and swells on every beat (more on the bar's
		// first beat), burns white-hot during the ENCORE, and shakes when R is pressed outside a BEAT BREAK.
		const float BeatP = F->BeatPulse * (F->bDownbeatPulse ? 1.f : 0.6f);
		const float Glow = bEnc ? 0.5f + 0.5f * FMath::Sin(T * 18.f) : bUnlocked ? 0.35f + 0.65f * BeatP : 0.f;
		const FLinearColor Hot = FMath::Lerp(Red, FLinearColor(1.f, 0.9f, 0.6f, 1.f), bEnc ? 0.6f : 0.25f * BeatP);
		UltKey->SetBrush(FrameBrush(bUnlocked || bEnc ? FLinearColor(Hot.R, Hot.G, Hot.B, 0.35f + 0.6f * Glow) : FLinearColor(0.03f, 0.06f, 0.1f, 0.9f),
			bUnlocked || bEnc ? FLinearColor(1.f, 0.85f, 0.7f, 0.6f + 0.4f * Glow) : FLinearColor(0.3f, 0.32f, 0.38f, 0.6f), 2.f + 2.f * Glow));
		const float Poke = F->GetUltPokeAge();
		const float Shake = Poke >= 0.f && Poke < 0.35f ? FMath::Sin(Poke * 70.f) * 7.f * (1.f - Poke / 0.35f) : 0.f;
		UltKey->SetRenderTranslation(FVector2D(Shake, 0.f));
		UltKey->SetRenderScale(FVector2D(1.f + 0.16f * BeatP + (bEnc ? 0.12f : 0.f)));
		UltText->SetText(FText::GetEmpty());
		UltText->SetVisibility(ESlateVisibility::Collapsed);
		// While the reveal stamp is on screen the slot stays empty; the stamp lands in it.
		const float Rev = F->GetUltRevealAge();
		UltKey->SetRenderOpacity(Rev >= 0.f && Rev < UltStampEnd ? 0.f : 1.f);
		TickUltStamp(F, Rev);

		// [Q] ▶ [R]: the order, without words. Q lights gold when a BEAT BREAK can start (and during it);
		// pressing R too early flashes Q and the arrow ("Q first"); after the reveal the chain runs Q -> ▶ -> R
		// a few times like a tutorial light.
		const bool bQLit = bReady || bActive;
		const float PokeFl = Poke >= 0.f && Poke < 0.9f ? 0.5f + 0.5f * FMath::Cos(Poke * 21.f) : 0.f;
		float ChainQ = 0.f, ChainA = 0.f;
		if (Rev >= UltStampEnd && Rev < UltStampEnd + 4.f)
		{
			const float Ph = FMath::Fmod(Rev - UltStampEnd, 1.f);
			ChainQ = Ph < 0.35f ? 1.f : 0.f;
			ChainA = Ph >= 0.3f && Ph < 0.6f ? 1.f : 0.f;
		}
		const float QHot = FMath::Max3(bQLit ? 0.7f + 0.3f * BeatP : 0.f, PokeFl, ChainQ);
		UltChainQ->SetBrush(FrameBrush(QHot > 0.f ? FLinearColor(FGold.R, FGold.G, FGold.B, 0.25f + 0.65f * QHot) : FLinearColor(0.03f, 0.06f, 0.1f, 0.9f),
			QHot > 0.f ? FGold : FLinearColor(0.35f, 0.4f, 0.5f, 0.7f), 1.5f + QHot));
		UltChainQ->SetRenderScale(FVector2D(1.f + 0.22f * FMath::Max(PokeFl, ChainQ)));
		const float AHot = FMath::Max3(PokeFl, ChainA, bQLit ? 0.45f + 0.4f * BeatP : 0.f);
		UltChainArrow->SetColorAndOpacity(FSlateColor(FMath::Lerp(FMuted, FGold, AHot)));
		UltChainArrow->SetRenderTranslation(FVector2D(4.f * FMath::Max(PokeFl, ChainA), 0.f));
	}

	const ABBBeatFight::FScoreView V = F->GetScoreView();
	ScoreShown = V.Score < ScoreShown ? static_cast<float>(V.Score) : FMath::FInterpTo(ScoreShown, static_cast<float>(V.Score), Dt, 12.f);
	if (V.Score - ScoreShown < 1.f)
	{
		ScoreShown = static_cast<float>(V.Score);
	}
	ScoreValue->SetText(FText::FromString(FString::Printf(TEXT("%07d"), FMath::RoundToInt(ScoreShown))));
	ScoreValue->SetRenderScale(FVector2D(1.f + 0.12f * F->ScorePop));
	ScoreValue->SetColorAndOpacity(FSlateColor(FMath::Lerp(FWhite, FGold, F->ScorePop * 0.7f)));
	ScoreCounts->SetText(FText::FromString(FString::Printf(TEXT("PERFECT %d   GOOD %d   BAD %d   MISS %d   ·   COMBO %d"),
		V.Counts[0], V.Counts[1], V.Counts[2], V.Counts[3], F->GetCombo())));
	(void)bBars;
}

void UBBFightHUD::TickUltStamp(const ABBBeatFight* F, float Age)
{
	// (2026-12-08 v2) The reveal happens AT the R slot (bottom-right), never over the middle of the screen: the player
	// is still fighting on the beat right after the BEAT BREAK. A small key cap pops in (overshoot), two rings burst
	// around the slot, it beats twice and settles into the slot (the real key takes over at UltStampEnd).
	if (!RStamp)
	{
		return;
	}
	if (Age < 0.f || Age >= UltStampEnd || !UltKey || !RootCanvas)
	{
		RStamp->SetVisibility(ESlateVisibility::Collapsed);
		return;
	}
	// Where the R slot is, in the root canvas (the stamp is anchored at (0.5, 0.42) of it).
	const FGeometry& GR = RootCanvas->GetCachedGeometry();
	const FGeometry& GK = UltKey->GetCachedGeometry();
	if (GR.GetLocalSize().X < 1.f || GK.GetAbsoluteSize().X < 1.f)
	{
		RStamp->SetVisibility(ESlateVisibility::Hidden);   // the row has not been laid out yet (first frame)
		return;
	}
	const FVector2D KeyC = GR.AbsoluteToLocal(GK.GetAbsolutePosition() + GK.GetAbsoluteSize() * 0.5f);
	const FVector2D Offset = KeyC - GR.GetLocalSize() * FVector2D(0.5f, 0.42f);
	RStamp->SetVisibility(ESlateVisibility::HitTestInvisible);
	RStamp->SetRenderTranslation(Offset);

	const FLinearColor Red(1.f, 0.35f, 0.3f, 1.f);
	const FLinearColor Gold(1.f, 0.85f, 0.4f, 1.f);
	const float BeatP = F->BeatPulse * (F->bDownbeatPulse ? 1.f : 0.6f);
	// 150 px stamp: 0.36 = the size of the HUD key. Pop 0.75 -> 0.4 (0.18 s), beat at ~0.45, shrink into the slot.
	float S = 0.4f;
	if (Age < 0.18f)
	{
		const float A = Age / 0.18f;
		S = FMath::Lerp(0.75f, 0.38f, A * A);
	}
	else if (Age < 0.28f)
	{
		S = FMath::Lerp(0.38f, 0.44f, (Age - 0.18f) / 0.1f);
	}
	else if (Age < 1.f)
	{
		S = 0.44f + 0.06f * BeatP;
	}
	else
	{
		const float A = (Age - 1.f) / (UltStampEnd - 1.f);
		S = FMath::Lerp(0.44f, 0.36f, A);
	}
	RStamp->SetRenderScale(FVector2D(S));
	RStamp->SetRenderOpacity(FMath::Clamp(Age / 0.06f, 0.f, 1.f));

	const float Heat = Age < 0.18f ? 1.f : FMath::Clamp(1.f - (Age - 0.18f) / 0.35f, 0.f, 1.f);
	const FLinearColor Fill = FMath::Lerp(FLinearColor(Red.R, Red.G, Red.B, 0.8f), FLinearColor(1.f, 0.95f, 0.85f, 0.95f), Heat);
	RStampKey->SetBrush(FrameBrush(Fill, FLinearColor(1.f, 0.9f, 0.75f, 0.8f + 0.2f * BeatP), 6.f + 4.f * BeatP + 4.f * Heat));
	RStampLetter->SetColorAndOpacity(FSlateColor(FMath::Lerp(FWhite, FLinearColor(0.35f, 0.05f, 0.05f, 1.f), Heat * 0.8f)));

	// Rings around the slot (they scale with the stamp, so they stay a bottom-right effect).
	auto Ring = [](USizeBox* Box, UBorder* B, const FLinearColor& C, float Local, float Dur, float MaxScale, float W)
	{
		if (!Box || !B)
		{
			return;
		}
		if (Local < 0.f || Local > Dur)
		{
			Box->SetRenderOpacity(0.f);
			return;
		}
		const float A = Local / Dur;
		const float E = 1.f - (1.f - A) * (1.f - A);
		Box->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		Box->SetRenderScale(FVector2D(FMath::Lerp(0.9f, MaxScale, E)));
		Box->SetRenderOpacity(1.f - A);
		B->SetBrush(CircleBrush(FLinearColor::Transparent, C, W * (1.f - 0.6f * A)));
	};
	Ring(RStampRingSize, RStampRing, Red, Age - 0.12f, 0.5f, 3.4f, 12.f);
	Ring(RStampRing2Size, RStampRing2, Gold, Age - 0.22f, 0.55f, 4.4f, 7.f);
}
void UBBFightHUD::TickBreakNotes(const ABBBeatFight* F)
{
	TArray<ABBBeatFight::FBreakNoteView> Notes;
	const bool bAny = F->GetBreakNotes(Notes);
	APlayerController* PC = GetOwningPlayer();
	const float Scale = FMath::Max(UWidgetLayoutLibrary::GetViewportScale(this), 0.01f);
	// Leon stands right in front of the stunned opponent: rings drawn on the bones would pile up behind him, so they
	// are spread around the projected chest instead (each on the side of its body part), always readable.
	FVector2D Centre;
	const bool bCentre = bAny && PC && Notes.IsValidIndex(1) && PC->ProjectWorldLocationToScreen(Notes[1].World, Centre, true);
	static const FVector2D Dirs[4] = { FVector2D(0.f, -1.05f), FVector2D(-1.f, -0.1f), FVector2D(1.f, -0.1f), FVector2D(0.f, 1.1f) };
	for (int32 i = 0; i < NoteRoots.Num(); ++i)
	{
		UWidget* Holder = NoteSlots[i] ? NoteSlots[i]->Content : nullptr;
		const FVector2D Screen = Centre / Scale + Dirs[i % 4] * NoteSpread;
		if (!Holder || !bCentre || !Notes.IsValidIndex(i))
		{
			if (Holder)
			{
				Holder->SetVisibility(ESlateVisibility::Collapsed);
			}
			continue;
		}
		const ABBBeatFight::FBreakNoteView& N = Notes[i];
		const FLinearColor KC = KeyColor(N.Key);
		float Op = 1.f;
		// The R ENCORE ring: in the middle, twice the size, pulsing - it can not be missed.
		const FVector2D Pos = N.bUltimate ? Centre / Scale + FVector2D(0.f, -20.f) : Screen;
		const float Big = N.bUltimate ? 1.9f + 0.12f * F->BeatPulse : 1.f;
		if (N.Judge < 0)
		{
			// Waiting: shows up two beats ahead, the approach ring closes onto the target ring on the beat.
			if (N.BeatsLeft > 2.2f)
			{
				Holder->SetVisibility(ESlateVisibility::Collapsed);
				continue;
			}
			Op = S01((2.2f - N.BeatsLeft) / 0.35f);
			const float A = FMath::Clamp(N.BeatsLeft / 2.f, 0.f, 1.f);
			NoteApproachSizes[i]->SetWidthOverride(NoteSize * (1.f + 1.5f * A));
			NoteApproachSizes[i]->SetHeightOverride(NoteSize * (1.f + 1.5f * A));
			NoteApproach[i]->SetVisibility(ESlateVisibility::HitTestInvisible);
			NoteApproach[i]->SetBrush(CircleBrush(FLinearColor::Transparent, FLinearColor(KC.R, KC.G, KC.B, 0.35f + 0.65f * (1.f - A)), 3.f + 3.f * (1.f - A)));
			NoteTarget[i]->SetBrush(CircleBrush(FLinearColor(0.02f, 0.02f, 0.05f, 0.6f), FLinearColor(KC.R, KC.G, KC.B, 0.9f), 3.f));
			NoteTarget[i]->SetRenderScale(FVector2D(1.f + 0.06f * F->BeatPulse));
			NoteKeys[i]->SetText(FText::FromString(KeyLabel(N.Key)));
			NoteKeys[i]->SetColorAndOpacity(FSlateColor(FWhite));
			NoteKeys[i]->SetVisibility(ESlateVisibility::HitTestInvisible);
			NoteJudges[i]->SetVisibility(ESlateVisibility::Collapsed);
		}
		else
		{
			// Judged: the word pops above, the ring bursts (hit) or greys out (miss), then fades.
			if (N.JudgeAge > 0.7f)
			{
				Holder->SetVisibility(ESlateVisibility::Collapsed);
				continue;
			}
			Op = 1.f - S01((N.JudgeAge - 0.35f) / 0.35f);
			const bool bHit = N.Judge <= 2;
			const FLinearColor JC = JudgeColor(N.Judge);
			NoteApproach[i]->SetVisibility(ESlateVisibility::Collapsed);
			NoteTarget[i]->SetBrush(CircleBrush(bHit ? FLinearColor(JC.R, JC.G, JC.B, 0.35f * (1.f - N.JudgeAge / 0.7f)) : FLinearColor(0.1f, 0.1f, 0.12f, 0.5f), JC, bHit ? 5.f : 2.f));
			NoteTarget[i]->SetRenderScale(FVector2D(bHit ? 1.f + 0.9f * S01(N.JudgeAge / 0.3f) : 0.9f));
			NoteKeys[i]->SetVisibility(bHit ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
			NoteKeys[i]->SetColorAndOpacity(FSlateColor(FMuted));
			// A landed R: the big ENCORE banner says it already (the word would sit right under it).
			NoteJudges[i]->SetVisibility(N.bUltimate && bHit ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
			NoteJudges[i]->SetText(FText::FromString(JudgeWord(N.Judge)));
			NoteJudges[i]->SetColorAndOpacity(FSlateColor(JC));
			NoteJudges[i]->SetRenderTranslation(FVector2D(0.f, -14.f * S01(N.JudgeAge / 0.25f)));
		}
		NoteSlots[i]->SetPosition(Pos);
		Holder->SetVisibility(ESlateVisibility::HitTestInvisible);
		Holder->SetRenderOpacity(Op);
		Holder->SetRenderScale(FVector2D(Big));
	}
}

void UBBFightHUD::TickResult(const ABBBeatFight* F)
{
	const ABBBeatFight::FScoreView V = F->GetScoreView();
	if (V.ResultAge < 0.f)
	{
		ResultPanel->SetVisibility(ESlateVisibility::Collapsed);
		return;
	}
	const float Age = V.ResultAge;
	ResultPanel->SetVisibility(ESlateVisibility::HitTestInvisible);
	const float In = S01(Age / 0.35f);
	ResultPanel->SetRenderOpacity(In);
	ResultPanel->SetRenderTranslation(FVector2D(0.f, 30.f * (1.f - In)));
	// Score counts up, then the rank lands with a pop.
	const float Count = S01(Age / 0.9f);
	ResultScore->SetText(FText::FromString(FString::Printf(TEXT("%07d"), FMath::RoundToInt(V.Score * Count))));
	const bool bRank = Age > 0.9f;
	ResultRank->SetText(FText::FromString(bRank ? V.Rank : FString(TEXT(" "))));
	FLinearColor RC = FGold;
	if (V.Rank == TEXT("A")) { RC = FCyan; }
	else if (V.Rank == TEXT("B")) { RC = FLinearColor(0.45f, 1.f, 0.6f, 1.f); }
	else if (V.Rank == TEXT("C")) { RC = FWhite; }
	else if (V.Rank == TEXT("D")) { RC = FMuted; }
	ResultRank->SetColorAndOpacity(FSlateColor(RC));
	ResultRank->SetRenderScale(FVector2D(bRank ? 1.f + 1.4f * FMath::Exp(-(Age - 0.9f) * 9.f) : 1.f));
	ResultLines->SetText(FText::FromString(FString::Printf(
		TEXT("정확도  %d%%\nPERFECT %d    GOOD %d    BAD %d    MISS %d\n최대 콤보 %d    JUST 회피 %d    피격 %d"),
		FMath::RoundToInt(V.Accuracy * 100.f), V.Counts[0], V.Counts[1], V.Counts[2], V.Counts[3], V.MaxCombo, V.Just, V.Hurt)));
	ResultHint->SetText(FText::FromString(Age > 1.5f ? FString(TEXT("Enter · 클릭  —  계속")) : FString()));
}
// [AI] 끝
