#include "Title/BBTitleWidget.h"

#include "Title/BBTitleDirector.h"
#include "AudioDevice.h"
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
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Sound/SoundBase.h"
#include "Styling/CoreStyle.h"

// 2026-12-06 look ("우리 게임 분위기 + 음악에 어울리게, 배경이 움짤처럼 흔들리게"):
// the title menu now plays the lobby's LAST ENCORE loop (Exhilarate, 170 BPM rock, muffled - heard from outside the
// closed venue) and everything moves with it: the camera sways and pushes on the beat (BBTitleDirector), the title
// glitches into cyan / magenta copies on every bar, a beat meter under it counts 2 bars, an equalizer bounces in the
// corner, old-screen scanlines with a slowly rolling band, and a faint flash on each downbeat.
namespace
{
	const FLinearColor White(0.92f, 0.95f, 1.f, 1.f);
	const FLinearColor Dim(0.55f, 0.6f, 0.7f, 1.f);
	const FLinearColor Muted(0.36f, 0.42f, 0.53f, 1.f);
	const FLinearColor Cyan(0.2f, 0.74f, 1.f, 1.f);
	const FLinearColor Magenta(1.f, 0.18f, 0.55f, 1.f);
	const FLinearColor Amber(1.f, 0.66f, 0.28f, 1.f);
	constexpr int32 NumBeatCells = 8;
	constexpr int32 NumEqBars = 36;
	constexpr int32 NumScanlines = 216;

	FSlateFontInfo Font(const TCHAR* Style, int32 Size, int32 Spacing = 0)
	{
		FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(Style, Size);
		F.LetterSpacing = Spacing;
		return F;
	}

	UTextBlock* MakeLabel(UWidgetTree* Tree, const FString& S, const FSlateFontInfo& F, const FLinearColor& C, bool bShadow = true)
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>();
		T->SetText(FText::FromString(S));
		T->SetFont(F);
		T->SetColorAndOpacity(FSlateColor(C));
		if (bShadow)
		{
			T->SetShadowOffset(FVector2D(1.f, 2.f));
			T->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.7f));
		}
		return T;
	}

	UCanvasPanelSlot* Place(UCanvasPanel* Root, UWidget* W, FAnchors Anchors, FVector2D Alignment, FVector2D Pos, bool bAutoSize = true)
	{
		UCanvasPanelSlot* S = Root->AddChildToCanvas(W);
		S->SetAnchors(Anchors);
		S->SetAlignment(Alignment);
		S->SetPosition(Pos);
		S->SetAutoSize(bAutoSize);
		return S;
	}

	UBorder* MakeBox(UWidgetTree* Tree, const FLinearColor& C)
	{
		UBorder* B = Tree->ConstructWidget<UBorder>();
		B->SetBrushColor(C);
		B->SetVisibility(ESlateVisibility::HitTestInvisible);
		return B;
	}

	FLinearColor WithAlpha(FLinearColor C, float A)
	{
		C.A = A;
		return C;
	}
}

TSharedRef<SWidget> UBBTitleWidget::RebuildWidget()
{
	if (!WidgetTree)
	{
		WidgetTree = NewObject<UWidgetTree>(this, TEXT("WidgetTree"));
	}
	BuildScreen();
	return Super::RebuildWidget();
}

void UBBTitleWidget::BuildScreen()
{
	Rows.Reset();
	Markers.Reset();
	MarkerSizes.Reset();
	Labels.Reset();
	Values.Reset();
	BeatCells.Reset();
	EqBars.Reset();
	EqSizes.Reset();
	UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>();
	WidgetTree->RootWidget = Root;

	// Full-screen catcher so clicks anywhere reach this widget (and never the game).
	UBorder* Catcher = WidgetTree->ConstructWidget<UBorder>();
	Catcher->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 0.f));
	UCanvasPanelSlot* CS = Root->AddChildToCanvas(Catcher);
	CS->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	CS->SetOffsets(FMargin(0.f));

	// Downbeat flash (under everything else).
	Flash = MakeBox(WidgetTree, FLinearColor(0.35f, 0.55f, 1.f, 0.f));
	UCanvasPanelSlot* FS = Root->AddChildToCanvas(Flash);
	FS->SetAnchors(FAnchors(0.f, 0.f, 1.f, 1.f));
	FS->SetOffsets(FMargin(0.f));

	// Dark gradient from the left (title side) and from the bottom.
	// Overlapping strips from the left edge: each one starts at 0 and is a bit wider, so alpha builds up smoothly.
	for (int32 i = 0; i < 48; ++i)
	{
		UBorder* B = MakeBox(WidgetTree, FLinearColor(0.004f, 0.006f, 0.014f, 0.045f));
		UCanvasPanelSlot* S = Root->AddChildToCanvas(B);
		S->SetAnchors(FAnchors(0.f, 0.f, 0.f, 1.f));
		S->SetOffsets(FMargin(0.f, 0.f, 260.f + i * 17.f, 0.f));
	}
	for (int32 i = 0; i < 24; ++i)
	{
		UBorder* B = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.03f));
		UCanvasPanelSlot* S = Root->AddChildToCanvas(B);
		S->SetAnchors(FAnchors(0.f, 1.f, 1.f, 1.f));
		S->SetAlignment(FVector2D(0.f, 1.f));
		S->SetOffsets(FMargin(0.f, 0.f, 0.f, 40.f + i * 9.f));
	}

	// Old-screen scanlines + a faint bright band rolling down (the "recording of a dead venue" feel).
	for (int32 i = 0; i < NumScanlines; ++i)
	{
		const float Y = float(i) / NumScanlines;
		UBorder* B = MakeBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.11f));
		UCanvasPanelSlot* S = Root->AddChildToCanvas(B);
		S->SetAnchors(FAnchors(0.f, Y, 1.f, Y));
		S->SetOffsets(FMargin(0.f, 0.f, 0.f, 1.f));
	}
	RollBand = MakeBox(WidgetTree, FLinearColor(0.6f, 0.8f, 1.f, 0.03f));
	UCanvasPanelSlot* RS0 = Root->AddChildToCanvas(RollBand);
	RS0->SetAnchors(FAnchors(0.f, 0.f, 1.f, 0.f));
	RS0->SetOffsets(FMargin(0.f, -200.f, 0.f, 140.f));

	// Title block.
	UVerticalBox* TitleBox = WidgetTree->ConstructWidget<UVerticalBox>();
	TitleBox->SetVisibility(ESlateVisibility::HitTestInvisible);
	Place(Root, TitleBox, FAnchors(0.f, 0.5f), FVector2D(0.f, 1.f), FVector2D(120.f, -40.f));
	Kicker = MakeLabel(WidgetTree, TEXT("ECHO HALL   ·   3 YEARS AFTER THE ACCIDENT"), Font(TEXT("Regular"), 14, 260), Cyan);
	TitleBox->AddChildToVerticalBox(Kicker)->SetPadding(FMargin(4.f, 0.f, 0.f, 10.f));

	UOverlay* TitleStack = WidgetTree->ConstructWidget<UOverlay>();
	const FSlateFontInfo TitleFont = Font(TEXT("Bold"), 86, 90);
	GlitchA = MakeLabel(WidgetTree, TEXT("BEAT BREAKER"), TitleFont, WithAlpha(Cyan, 0.3f), false);
	GlitchB = MakeLabel(WidgetTree, TEXT("BEAT BREAKER"), TitleFont, WithAlpha(Magenta, 0.3f), false);
	TitleMain = MakeLabel(WidgetTree, TEXT("BEAT BREAKER"), TitleFont, White);
	TitleStack->AddChildToOverlay(GlitchA);
	TitleStack->AddChildToOverlay(GlitchB);
	TitleStack->AddChildToOverlay(TitleMain);
	TitleBox->AddChildToVerticalBox(TitleStack);

	// Beat meter: 8 cells = 2 bars, the lit cell walks with the music (downbeats amber).
	UHorizontalBox* Meter = WidgetTree->ConstructWidget<UHorizontalBox>();
	for (int32 i = 0; i < NumBeatCells; ++i)
	{
		UBorder* Cell = MakeBox(WidgetTree, WithAlpha(White, 0.1f));
		USizeBox* CellSize = WidgetTree->ConstructWidget<USizeBox>();
		CellSize->SetWidthOverride(46.f);
		CellSize->SetHeightOverride(5.f);
		CellSize->AddChild(Cell);
		Meter->AddChildToHorizontalBox(CellSize)->SetPadding(FMargin(0.f, 0.f, i == 3 ? 14.f : 6.f, 0.f));
		BeatCells.Add(Cell);
	}
	UVerticalBoxSlot* MS = TitleBox->AddChildToVerticalBox(Meter);
	MS->SetPadding(FMargin(6.f, 6.f, 0.f, 14.f));
	MS->SetHorizontalAlignment(HAlign_Left);
	Subtitle = MakeLabel(WidgetTree, TEXT("THE LAST ENCORE"), Font(TEXT("Regular"), 26, 420), Amber);
	TitleBox->AddChildToVerticalBox(Subtitle)->SetPadding(FMargin(6.f, 0.f, 0.f, 0.f));

	// Menu.
	UVerticalBox* Menu = WidgetTree->ConstructWidget<UVerticalBox>();
	Place(Root, Menu, FAnchors(0.f, 0.5f), FVector2D(0.f, 0.f), FVector2D(120.f, 50.f));
	MenuTitle = MakeLabel(WidgetTree, TEXT(""), Font(TEXT("Regular"), 14, 300), Muted);
	Menu->AddChildToVerticalBox(MenuTitle)->SetPadding(FMargin(4.f, 0.f, 0.f, 8.f));
	for (int32 i = 0; i < 3; ++i)
	{
		UBorder* Row = WidgetTree->ConstructWidget<UBorder>();
		Row->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 0.f));
		Row->SetPadding(FMargin(0.f, 6.f, 24.f, 6.f));
		UHorizontalBox* H = WidgetTree->ConstructWidget<UHorizontalBox>();
		Row->AddChild(H);
		UBorder* Mark = WidgetTree->ConstructWidget<UBorder>();
		Mark->SetBrushColor(Cyan);
		USizeBox* MarkSize = WidgetTree->ConstructWidget<USizeBox>();
		MarkSize->SetWidthOverride(4.f);
		MarkSize->SetHeightOverride(34.f);
		MarkSize->AddChild(Mark);
		H->AddChildToHorizontalBox(MarkSize)->SetVerticalAlignment(VAlign_Center);
		UTextBlock* L = MakeLabel(WidgetTree, TEXT(""), Font(TEXT("Bold"), 27, 60), Dim);
		UHorizontalBoxSlot* LS = H->AddChildToHorizontalBox(L);
		LS->SetPadding(FMargin(18.f, 0.f, 0.f, 0.f));
		LS->SetVerticalAlignment(VAlign_Center);
		UTextBlock* V = MakeLabel(WidgetTree, TEXT(""), Font(TEXT("Regular"), 21, 40), Cyan);
		UHorizontalBoxSlot* VS = H->AddChildToHorizontalBox(V);
		VS->SetPadding(FMargin(28.f, 0.f, 0.f, 0.f));
		VS->SetVerticalAlignment(VAlign_Center);
		UVerticalBoxSlot* RS = Menu->AddChildToVerticalBox(Row);
		RS->SetPadding(FMargin(0.f, 0.f, 0.f, 4.f));
		RS->SetHorizontalAlignment(HAlign_Left);
		Rows.Add(Row);
		Markers.Add(Mark);
		MarkerSizes.Add(MarkSize);
		Labels.Add(L);
		Values.Add(V);
	}

	Hint = MakeLabel(WidgetTree, TEXT(""), Font(TEXT("Regular"), 14, 80), Muted);
	Hint->SetVisibility(ESlateVisibility::HitTestInvisible);
	Place(Root, Hint, FAnchors(0.f, 1.f), FVector2D(0.f, 1.f), FVector2D(124.f, -48.f));

	// Bottom right: what is playing (the unfinished song), an equalizer, the build credit.
	UVerticalBox* Corner = WidgetTree->ConstructWidget<UVerticalBox>();
	Corner->SetVisibility(ESlateVisibility::HitTestInvisible);
	Place(Root, Corner, FAnchors(1.f, 1.f), FVector2D(1.f, 1.f), FVector2D(-60.f, -48.f));
	NowPlaying = MakeLabel(WidgetTree, TEXT("NOW PLAYING   ·   LAST ENCORE  (UNFINISHED)"), Font(TEXT("Regular"), 12, 200), Dim);
	UVerticalBoxSlot* NS = Corner->AddChildToVerticalBox(NowPlaying);
	NS->SetHorizontalAlignment(HAlign_Right);
	NS->SetPadding(FMargin(0.f, 0.f, 0.f, 8.f));
	USizeBox* EqBox = WidgetTree->ConstructWidget<USizeBox>();
	EqBox->SetHeightOverride(64.f);
	UHorizontalBox* Eq = WidgetTree->ConstructWidget<UHorizontalBox>();
	EqBox->AddChild(Eq);
	EqTarget.Init(0.f, NumEqBars);
	EqHeight.Init(0.f, NumEqBars);
	for (int32 i = 0; i < NumEqBars; ++i)
	{
		const float T = float(i) / (NumEqBars - 1);
		UBorder* Bar = MakeBox(WidgetTree, WithAlpha(FMath::Lerp(Cyan, Magenta, T), 0.6f));
		USizeBox* BarSize = WidgetTree->ConstructWidget<USizeBox>();
		BarSize->SetWidthOverride(6.f);
		BarSize->SetHeightOverride(4.f);
		BarSize->AddChild(Bar);
		UHorizontalBoxSlot* BS = Eq->AddChildToHorizontalBox(BarSize);
		BS->SetPadding(FMargin(0.f, 0.f, 3.f, 0.f));
		BS->SetVerticalAlignment(VAlign_Bottom);
		EqBars.Add(Bar);
		EqSizes.Add(BarSize);
	}
	UVerticalBoxSlot* ES = Corner->AddChildToVerticalBox(EqBox);
	ES->SetHorizontalAlignment(HAlign_Right);
	ES->SetPadding(FMargin(0.f, 0.f, 0.f, 12.f));
	UTextBlock* Credit = MakeLabel(WidgetTree, TEXT("DEMO BUILD   ·   BEAT BREAKER TEAM"), Font(TEXT("Regular"), 12, 200), Muted);
	Corner->AddChildToVerticalBox(Credit)->SetHorizontalAlignment(HAlign_Right);
	Refresh();
}

void UBBTitleWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
	SetVisibility(ESlateVisibility::Visible);
	MoveSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_UIMove.SW_BB_UIMove"));
	ConfirmSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_UIConfirm.SW_BB_UIConfirm"));
	if (UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr)
	{
		bFullscreen = GS->GetFullscreenMode() != EWindowMode::Windowed;
	}
	if (APlayerController* PC = GetOwningPlayer())
	{
		PC->bShowMouseCursor = true;
		FInputModeUIOnly Mode;
		Mode.SetWidgetToFocus(TakeWidget());
		Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		PC->SetInputMode(Mode);
	}
	SetKeyboardFocus();
	SetRenderOpacity(0.f);
}

void UBBTitleWidget::Refresh()
{
	if (Labels.Num() < 3)
	{
		return;
	}
	if (!bSettings)
	{
		MenuTitle->SetText(FText::FromString(TEXT("")));
		Labels[0]->SetText(FText::FromString(TEXT("게임 시작")));
		Labels[1]->SetText(FText::FromString(TEXT("설정")));
		Labels[2]->SetText(FText::FromString(TEXT("종료")));
		for (UTextBlock* V : Values)
		{
			V->SetText(FText::GetEmpty());
		}
		Hint->SetText(FText::FromString(TEXT("↑ ↓  선택      ENTER  결정      마우스 클릭")));
	}
	else
	{
		MenuTitle->SetText(FText::FromString(TEXT("SETTINGS")));
		Labels[0]->SetText(FText::FromString(TEXT("음량")));
		Labels[1]->SetText(FText::FromString(TEXT("화면")));
		Labels[2]->SetText(FText::FromString(TEXT("뒤로")));
		Values[0]->SetText(FText::FromString(FString::Printf(TEXT("◀  %d%%  ▶"), FMath::RoundToInt(Volume * 100.f))));
		Values[1]->SetText(FText::FromString(bFullscreen ? TEXT("◀  전체 화면  ▶") : TEXT("◀  창 모드  ▶")));
		Values[2]->SetText(FText::GetEmpty());
		Hint->SetText(FText::FromString(TEXT("↑ ↓  선택      ← →  바꾸기      ESC  뒤로")));
	}
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		const bool bOn = i == Selected;
		Rows[i]->SetBrushColor(bOn ? FLinearColor(0.2f, 0.74f, 1.f, 0.12f) : FLinearColor(0.f, 0.f, 0.f, 0.f));
		Markers[i]->SetBrushColor(bOn ? Cyan : FLinearColor(0.f, 0.f, 0.f, 0.f));
		Labels[i]->SetColorAndOpacity(FSlateColor(bOn ? White : Dim));
	}
}

void UBBTitleWidget::Select(int32 Index, bool bSound)
{
	Index = (Index + 3) % 3;
	if (Index == Selected)
	{
		return;
	}
	Selected = Index;
	if (bSound && MoveSound)
	{
		UGameplayStatics::PlaySound2D(this, MoveSound, 0.5f);
	}
	Refresh();
}

void UBBTitleWidget::ShowSettings(bool bShow)
{
	bSettings = bShow;
	Selected = bShow ? 0 : 1;
	Refresh();
}

void UBBTitleWidget::Adjust(int32 Dir)
{
	if (!bSettings)
	{
		return;
	}
	if (Selected == 0)
	{
		Volume = FMath::Clamp(Volume + 0.1f * Dir, 0.f, 1.f);
		if (UWorld* World = GetWorld())
		{
			if (FAudioDeviceHandle Device = World->GetAudioDevice())
			{
				Device->SetTransientPrimaryVolume(Volume);
			}
		}
	}
	else if (Selected == 1)
	{
		bFullscreen = !bFullscreen;
		// In the editor (PIE) only the label changes: resizing the editor window would be unexpected.
		if (!GIsEditor)
		{
			if (UGameUserSettings* GS = GEngine ? GEngine->GetGameUserSettings() : nullptr)
			{
				GS->SetFullscreenMode(bFullscreen ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed);
				GS->ApplySettings(false);
			}
		}
	}
	if (MoveSound)
	{
		UGameplayStatics::PlaySound2D(this, MoveSound, 0.5f);
	}
	Refresh();
}

void UBBTitleWidget::Activate(int32 Index)
{
	if (bLocked)
	{
		return;
	}
	Selected = FMath::Clamp(Index, 0, 2);
	Refresh();
	if (bSettings)
	{
		if (Selected == 2)
		{
			if (MoveSound)
			{
				UGameplayStatics::PlaySound2D(this, MoveSound, 0.5f);
			}
			ShowSettings(false);
		}
		else
		{
			Adjust(1);
		}
		return;
	}
	if (ConfirmSound)
	{
		UGameplayStatics::PlaySound2D(this, ConfirmSound, 0.6f);
	}
	if (Selected == 0)
	{
		bLocked = true;
		if (Director.IsValid())
		{
			Director->BeginGame();
		}
	}
	else if (Selected == 1)
	{
		ShowSettings(true);
	}
	else
	{
		bLocked = true;
		UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
	}
}

void UBBTitleWidget::SetBeat(float Phase, int32 BeatIndex)
{
	const bool bDown = BeatIndex >= 0 && (BeatIndex % 4) == 0;
	if (BeatIndex != Beat)
	{
		Beat = BeatIndex;
		// New equalizer targets for this beat: low bars (left) stronger, a bit of randomness per bar.
		FRandomStream R(BeatIndex * 7919 + 13);
		for (int32 i = 0; i < EqTarget.Num(); ++i)
		{
			const float Profile = 0.3f + 0.7f * FMath::Exp(-float(i) / 13.f);
			EqTarget[i] = Profile * (bDown ? 1.f : 0.72f) * R.FRandRange(0.5f, 1.f);
		}
		if (bDown)
		{
			// The title tears into cyan / magenta copies on every bar, harder every 8 bars (the loop's start).
			const bool bBig = (BeatIndex % 32) == 0;
			GlitchAmount = bBig ? 1.8f : 1.f;
			GlitchOffset = FVector2D(R.FRandRange(4.f, 9.f) * (R.FRand() < 0.5f ? -1.f : 1.f), R.FRandRange(-2.f, 2.f));
		}
	}
	const float P = FMath::Pow(1.f - FMath::Clamp(Phase, 0.f, 1.f), 3.f);
	Pulse = FMath::Max(Pulse * 0.9f, P * (bDown ? 1.f : 0.55f));
	DownPulse = FMath::Max(DownPulse * 0.9f, bDown ? P : 0.f);
}

void UBBTitleWidget::FadeOut(float Time)
{
	FadeTime = FMath::Max(Time, 0.05f);
	FadeLeft = FadeTime;
}

void UBBTitleWidget::NativeTick(const FGeometry& Geometry, float DeltaTime)
{
	Super::NativeTick(Geometry, DeltaTime);
	Age += DeltaTime;
	GlitchAmount *= FMath::Exp(-DeltaTime * 6.f);

	// Title: two colour copies a hair apart all the time, torn apart on the bar.
	if (GlitchA && GlitchB && TitleMain)
	{
		const float G = FMath::Min(GlitchAmount, 1.f);
		GlitchA->SetRenderTranslation(FVector2D(-2.f, 0.f) + GlitchOffset * GlitchAmount);
		GlitchB->SetRenderTranslation(FVector2D(2.f, 0.f) - GlitchOffset * GlitchAmount);
		GlitchA->SetColorAndOpacity(FSlateColor(WithAlpha(Cyan, 0.22f + 0.5f * G)));
		GlitchB->SetColorAndOpacity(FSlateColor(WithAlpha(Magenta, 0.22f + 0.5f * G)));
		TitleMain->SetRenderTranslation(GlitchAmount > 1.f ? FVector2D(FMath::FRandRange(-3.f, 3.f), FMath::FRandRange(-1.f, 1.f)) : FVector2D::ZeroVector);
	}

	// Beat meter.
	if (Beat >= 0)
	{
		const int32 Cur = Beat % NumBeatCells;
		for (int32 i = 0; i < BeatCells.Num(); ++i)
		{
			FLinearColor C;
			if (i == Cur)
			{
				C = WithAlpha((i % 4) == 0 ? Amber : Cyan, 0.55f + 0.45f * Pulse);
			}
			else if (i < Cur)
			{
				C = WithAlpha(Cyan, 0.3f);
			}
			else
			{
				C = WithAlpha(White, 0.1f);
			}
			BeatCells[i]->SetBrushColor(C);
		}
	}

	// Equalizer: jumps up to the beat's targets, falls back slowly, a little wobble so it never stands still.
	for (int32 i = 0; i < EqSizes.Num(); ++i)
	{
		const float Want = EqTarget[i] * (0.22f + 0.78f * Pulse) + 0.05f * (1.f + FMath::Sin(Age * 9.f + i * 1.7f));
		float& H = EqHeight[i];
		H = Want > H ? FMath::FInterpTo(H, Want, DeltaTime, 30.f) : FMath::FInterpTo(H, Want, DeltaTime, 5.f);
		EqSizes[i]->SetHeightOverride(4.f + 58.f * FMath::Clamp(H, 0.f, 1.f));
		const float T = float(i) / FMath::Max(EqSizes.Num() - 1, 1);
		EqBars[i]->SetBrushColor(WithAlpha(FMath::Lerp(Cyan, Magenta, T), 0.45f + 0.5f * FMath::Clamp(H, 0.f, 1.f)));
	}

	// Selected row's marker grows with the beat.
	for (int32 i = 0; i < MarkerSizes.Num(); ++i)
	{
		MarkerSizes[i]->SetWidthOverride(i == Selected ? 4.f + 7.f * Pulse : 4.f);
	}

	if (Subtitle)
	{
		Subtitle->SetColorAndOpacity(FSlateColor(WithAlpha(Amber, 0.7f + 0.3f * DownPulse)));
	}
	if (Flash)
	{
		Flash->SetBrushColor(FLinearColor(0.35f, 0.55f, 1.f, 0.07f * DownPulse));
	}

	// "ECHO HALL" flickers now and then like a failing sign.
	if (Kicker)
	{
		if (FlickerLeft <= 0.f && FMath::FRand() < DeltaTime * 0.15f)
		{
			FlickerLeft = FMath::FRandRange(0.2f, 0.45f);
		}
		float A = 1.f;
		if (FlickerLeft > 0.f)
		{
			FlickerLeft -= DeltaTime;
			A = FMath::Frac(Age * 17.f) < 0.5f ? 0.2f : 1.f;
		}
		Kicker->SetRenderOpacity(A);
	}

	// Rolling band, top to bottom every 9 s.
	if (RollBand)
	{
		const float H = FMath::Max(Geometry.GetLocalSize().Y, 1.f);
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(RollBand->Slot))
		{
			S->SetOffsets(FMargin(0.f, -200.f + FMath::Frac(Age / 9.f) * (H + 200.f), 0.f, 140.f));
		}
	}

	// A tiny shake of the whole screen on the downbeat.
	SetRenderTranslation(FVector2D(FMath::Sin(Age * 63.f) * 1.5f * DownPulse, FMath::Sin(Age * 51.f) * 0.8f * DownPulse));

	if (FadeLeft >= 0.f)
	{
		FadeLeft = FMath::Max(FadeLeft - DeltaTime, 0.f);
		SetRenderOpacity(FadeLeft / FadeTime);
	}
	else
	{
		SetRenderOpacity(FMath::Clamp((Age - 0.6f) / 1.4f, 0.f, 1.f));
	}
}

FReply UBBTitleWidget::NativeOnKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
	const FKey K = Event.GetKey();
	if (bLocked)
	{
		return FReply::Handled();
	}
	if (K == EKeys::Up || K == EKeys::W)
	{
		Select(Selected - 1, true);
	}
	else if (K == EKeys::Down || K == EKeys::S)
	{
		Select(Selected + 1, true);
	}
	else if (K == EKeys::Left || K == EKeys::A)
	{
		Adjust(-1);
	}
	else if (K == EKeys::Right || K == EKeys::D)
	{
		Adjust(1);
	}
	else if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::F)
	{
		Activate(Selected);
	}
	else if (K == EKeys::Escape && bSettings)
	{
		ShowSettings(false);
	}
	else
	{
		return Super::NativeOnKeyDown(Geometry, Event);
	}
	return FReply::Handled();
}

int32 UBBTitleWidget::RowUnder(const FVector2D& ScreenPos) const
{
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		if (Rows[i] && Rows[i]->GetCachedGeometry().IsUnderLocation(ScreenPos))
		{
			return i;
		}
	}
	return INDEX_NONE;
}

FReply UBBTitleWidget::NativeOnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event)
{
	const int32 Row = RowUnder(Event.GetScreenSpacePosition());
	if (Row != INDEX_NONE && !bLocked)
	{
		Select(Row, true);
	}
	return Super::NativeOnMouseMove(Geometry, Event);
}

FReply UBBTitleWidget::NativeOnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event)
{
	if (Event.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		const int32 Row = RowUnder(Event.GetScreenSpacePosition());
		if (Row != INDEX_NONE)
		{
			Activate(Row);
		}
		SetKeyboardFocus();
		return FReply::Handled();
	}
	return Super::NativeOnMouseButtonDown(Geometry, Event);
}
