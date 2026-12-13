#include "Title/BBPhoneScreenWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FLinearColor PWhite(0.93f, 0.94f, 0.98f, 1.f);
	const FLinearColor PMuted(0.52f, 0.56f, 0.66f, 1.f);
	const FLinearColor PViolet(0.66f, 0.46f, 1.f, 1.f);
	const FLinearColor PCyan(0.30f, 0.80f, 1.f, 1.f);

	constexpr float W = 640.f;
	constexpr float H = 1110.f;
	constexpr int32 NumBars = 30;

	FSlateBrush Rounded(const FLinearColor& Fill, const FLinearColor& Outline, float Radius, float Width)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(Radius, Radius, Radius, Radius), FSlateColor(Outline), Width);
		return B;
	}

	UTextBlock* Txt(UWidgetTree* T, const FString& S, int32 Size, const FLinearColor& C, const TCHAR* Face = TEXT("Regular"))
	{
		UTextBlock* X = T->ConstructWidget<UTextBlock>();
		X->SetText(FText::FromString(S));
		X->SetFont(FCoreStyle::GetDefaultFontStyle(Face, Size));
		X->SetColorAndOpacity(FSlateColor(C));
		return X;
	}

	UBorder* Box(UWidgetTree* T, const FLinearColor& C)
	{
		UBorder* B = T->ConstructWidget<UBorder>();
		B->SetBrushColor(C);
		B->SetPadding(FMargin(0.f));
		return B;
	}

	UCanvasPanelSlot* Put(UCanvasPanel* Canvas, UWidget* Wd, float X, float Y, float SX = 0.f, float SY = 0.f)
	{
		UCanvasPanelSlot* S = Canvas->AddChildToCanvas(Wd);
		S->SetAnchors(FAnchors(0.f, 0.f));
		S->SetPosition(FVector2D(X, Y));
		if (SX > 0.f || SY > 0.f)
		{
			S->SetAutoSize(false);
			S->SetSize(FVector2D(SX, SY));
		}
		else
		{
			S->SetAutoSize(true);
		}
		return S;
	}

	float Ease(float X)
	{
		X = FMath::Clamp(X, 0.f, 1.f);
		return X * X * (3.f - 2.f * X);
	}
}

TSharedRef<SWidget> UBBPhoneScreenWidget::RebuildWidget()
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

void UBBPhoneScreenWidget::Build()
{
	UWidgetTree* T = WidgetTree;
	Root = T->ConstructWidget<UCanvasPanel>();
	T->RootWidget = Root;

	Background = Box(T, FLinearColor(0.010f, 0.012f, 0.022f, 1.f));
	Put(Root, Background, 0.f, 0.f, W, H);
	// soft violet light at the top of the screen (wallpaper)
	Glow = Box(T, FLinearColor(0.20f, 0.08f, 0.36f, 0.38f));
	Glow->SetBrush(Rounded(FLinearColor(0.20f, 0.08f, 0.36f, 0.38f), FLinearColor(0.f, 0.f, 0.f, 0.f), 300.f, 0.f));
	Put(Root, Glow, -160.f, -420.f, 960.f, 820.f);

	// status bar
	StatusClock = Txt(T, TEXT("23:08"), 24, PWhite, TEXT("Bold"));
	Put(Root, StatusClock, 40.f, 22.f);
	Put(Root, Txt(T, TEXT("LTE   82%"), 20, PWhite), 470.f, 25.f);

	// ---------------- lock screen ----------------
	{
		UCanvasPanel* Lock = T->ConstructWidget<UCanvasPanel>();
		Put(Root, Lock, 0.f, 0.f, W, H);
		LockPanel = Lock;
		UTextBlock* Big = Txt(T, TEXT("23:08"), 118, PWhite, TEXT("Light"));
		Big->SetJustification(ETextJustify::Center);
		Put(Lock, Big, 0.f, 150.f, W, 170.f);
		UTextBlock* Date = Txt(T, TEXT("12월 10일 목요일"), 28, PWhite * FLinearColor(1.f, 1.f, 1.f, 0.8f));
		Date->SetJustification(ETextJustify::Center);
		Put(Lock, Date, 0.f, 320.f, W, 50.f);

		NotifyCard = Box(T, FLinearColor::White);
		NotifyCard->SetBrush(Rounded(FLinearColor(0.10f, 0.11f, 0.16f, 0.94f), FLinearColor(0.66f, 0.46f, 1.f, 0.55f), 28.f, 2.f));
		NotifyCard->SetPadding(FMargin(28.f, 22.f));
		UVerticalBox* Col = T->ConstructWidget<UVerticalBox>();
		NotifyCard->AddChild(Col);
		UHorizontalBox* Head = T->ConstructWidget<UHorizontalBox>();
		Col->AddChildToVerticalBox(Head)->SetPadding(FMargin(0.f, 0.f, 0.f, 10.f));
		Head->AddChildToHorizontalBox(Txt(T, TEXT("메시지"), 20, PMuted, TEXT("Bold")));
		UHorizontalBoxSlot* NowSlot = Head->AddChildToHorizontalBox(Txt(T, TEXT("지금"), 20, PMuted));
		NowSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
		NowSlot->SetHorizontalAlignment(HAlign_Right);
		Col->AddChildToVerticalBox(Txt(T, TEXT("이브"), 32, PWhite, TEXT("Bold")))->SetPadding(FMargin(0.f, 0.f, 0.f, 6.f));
		UTextBlock* Prev = Txt(T, TEXT("3년 전 그날 끝내지 못한 공연의 곡이 있어…"), 24, PWhite * FLinearColor(1.f, 1.f, 1.f, 0.82f));
		Prev->SetAutoWrapText(true);
		Col->AddChildToVerticalBox(Prev);
		Col->AddChildToVerticalBox(Txt(T, TEXT("첨부 파일 1개"), 20, PViolet))->SetPadding(FMargin(0.f, 10.f, 0.f, 0.f));
		Put(Lock, NotifyCard, 34.f, 470.f, W - 68.f, 0.f)->SetAutoSize(true);

		UTextBlock* Hint = Txt(T, TEXT("눌러서 열기"), 22, PMuted);
		Hint->SetJustification(ETextJustify::Center);
		Put(Lock, Hint, 0.f, 1010.f, W, 40.f);
	}

	// ---------------- chat ----------------
	{
		UCanvasPanel* Chat = T->ConstructWidget<UCanvasPanel>();
		Put(Root, Chat, 0.f, 0.f, W, H);
		ChatPanel = Chat;
		// header
		Put(Chat, Txt(T, TEXT("<"), 40, PCyan, TEXT("Bold")), 34.f, 82.f);
		UBorder* Avatar = Box(T, FLinearColor::White);
		Avatar->SetBrush(Rounded(FLinearColor(0.42f, 0.24f, 0.70f, 1.f), FLinearColor(0.80f, 0.66f, 1.f, 1.f), 32.f, 2.f));
		Avatar->SetHorizontalAlignment(HAlign_Center);
		Avatar->SetVerticalAlignment(VAlign_Center);
		Avatar->AddChild(Txt(T, TEXT("E"), 28, PWhite, TEXT("Bold")));
		Put(Chat, Avatar, 84.f, 80.f, 64.f, 64.f);
		Put(Chat, Txt(T, TEXT("이브"), 32, PWhite, TEXT("Bold")), 166.f, 76.f);
		Put(Chat, Txt(T, TEXT("메시지"), 20, PMuted), 168.f, 120.f);
		Put(Chat, Box(T, FLinearColor(1.f, 1.f, 1.f, 0.08f)), 0.f, 168.f, W, 2.f);
		Put(Chat, Txt(T, TEXT("오늘 오후 11:08"), 18, PMuted), 236.f, 196.f);

		Bubble = Box(T, FLinearColor::White);
		Bubble->SetBrush(Rounded(FLinearColor(0.17f, 0.12f, 0.27f, 1.f), FLinearColor(0.f, 0.f, 0.f, 0.f), 26.f, 0.f));
		Bubble->SetPadding(FMargin(28.f, 24.f));
		UTextBlock* Msg = Txt(T, TEXT("3년 전 그날 끝내지 못한\n공연의 곡이 있어.\n공연장으로 와서 완성시키자."), 31, PWhite);
		Msg->SetLineHeightPercentage(1.15f);
		Bubble->AddChild(Msg);
		Put(Chat, Bubble, 34.f, 244.f)->SetAutoSize(true);

		AttachCard = Box(T, FLinearColor::White);
		AttachCard->SetPadding(FMargin(24.f, 22.f));
		UVerticalBox* Col = T->ConstructWidget<UVerticalBox>();
		AttachCard->AddChild(Col);
		UHorizontalBox* Row = T->ConstructWidget<UHorizontalBox>();
		Col->AddChildToVerticalBox(Row);
		PlayDisc = Box(T, FLinearColor::White);
		PlayDisc->SetHorizontalAlignment(HAlign_Center);
		PlayDisc->SetVerticalAlignment(VAlign_Center);
		PlayGlyph = Txt(T, TEXT("▶"), 26, FLinearColor(0.02f, 0.03f, 0.06f, 1.f), TEXT("Bold"));
		PlayDisc->AddChild(PlayGlyph);
		USizeBox* DiscSize = T->ConstructWidget<USizeBox>();
		DiscSize->SetWidthOverride(70.f);
		DiscSize->SetHeightOverride(70.f);
		DiscSize->AddChild(PlayDisc);
		Row->AddChildToHorizontalBox(DiscSize)->SetVerticalAlignment(VAlign_Center);
		UVerticalBox* Names = T->ConstructWidget<UVerticalBox>();
		UHorizontalBoxSlot* NS = Row->AddChildToHorizontalBox(Names);
		NS->SetPadding(FMargin(20.f, 0.f, 0.f, 0.f));
		NS->SetVerticalAlignment(VAlign_Center);
		AttachTitle = Txt(T, TEXT("LAST_ENCORE.wav"), 28, PWhite, TEXT("Bold"));
		Names->AddChildToVerticalBox(AttachTitle);
		AttachSub = Txt(T, TEXT("미완성 공연 음원  ·  0:07"), 20, PMuted);
		Names->AddChildToVerticalBox(AttachSub)->SetPadding(FMargin(0.f, 4.f, 0.f, 0.f));

		// waveform
		UHorizontalBox* Wave = T->ConstructWidget<UHorizontalBox>();
		WaveRow = Wave;
		USizeBox* WaveH = T->ConstructWidget<USizeBox>();
		WaveH->SetHeightOverride(70.f);
		WaveH->AddChild(Wave);
		Col->AddChildToVerticalBox(WaveH)->SetPadding(FMargin(0.f, 20.f, 0.f, 8.f));
		for (int32 i = 0; i < NumBars; ++i)
		{
			UBorder* Fill = Box(T, PCyan);
			USizeBox* Bar = T->ConstructWidget<USizeBox>();
			Bar->SetWidthOverride(9.f);
			Bar->SetHeightOverride(20.f);
			Bar->AddChild(Fill);
			UHorizontalBoxSlot* S = Wave->AddChildToHorizontalBox(Bar);
			S->SetPadding(FMargin(i == 0 ? 0.f : 8.f, 0.f, 0.f, 0.f));
			S->SetVerticalAlignment(VAlign_Center);
			WaveBars.Add(Bar);
			WaveFills.Add(Fill);
		}
		// progress
		UBorder* Track = Box(T, FLinearColor(1.f, 1.f, 1.f, 0.14f));
		Track->SetHorizontalAlignment(HAlign_Left);
		ProgressFill = T->ConstructWidget<USizeBox>();
		ProgressFill->SetHeightOverride(6.f);
		ProgressFill->SetWidthOverride(0.f);
		ProgressFill->AddChild(Box(T, PCyan));
		Track->AddChild(ProgressFill);
		Col->AddChildToVerticalBox(Track)->SetPadding(FMargin(0.f, 6.f, 0.f, 8.f));
		UHorizontalBox* Foot = T->ConstructWidget<UHorizontalBox>();
		Col->AddChildToVerticalBox(Foot);
		TimeText = Txt(T, TEXT("0:00 / 0:07"), 19, PMuted);
		Foot->AddChildToHorizontalBox(TimeText);
		Put(Chat, AttachCard, 34.f, 516.f, W - 68.f, 0.f)->SetAutoSize(true);

		// confirm
		ConfirmButton = Box(T, FLinearColor::White);
		ConfirmButton->SetHorizontalAlignment(HAlign_Center);
		ConfirmButton->SetVerticalAlignment(VAlign_Center);
		// the key to press is on the button itself (no prompt in the corner of the screen)
		UHorizontalBox* BtnRow = T->ConstructWidget<UHorizontalBox>();
		ConfirmButton->AddChild(BtnRow);
		ConfirmKey = Box(T, FLinearColor::White);
		ConfirmKey->SetPadding(FMargin(16.f, 2.f));
		ConfirmKey->AddChild(Txt(T, TEXT("F"), 30, FLinearColor(0.02f, 0.04f, 0.08f, 1.f), TEXT("Bold")));
		UHorizontalBoxSlot* KS = BtnRow->AddChildToHorizontalBox(ConfirmKey);
		KS->SetVerticalAlignment(VAlign_Center);
		KS->SetPadding(FMargin(0.f, 0.f, 22.f, 0.f));
		ConfirmLabel = Txt(T, TEXT("확인"), 36, PWhite, TEXT("Bold"));
		BtnRow->AddChildToHorizontalBox(ConfirmLabel)->SetVerticalAlignment(VAlign_Center);
		Put(Chat, ConfirmButton, 70.f, 930.f, W - 140.f, 96.f);
	}

	Dimmer = Box(T, FLinearColor(0.f, 0.f, 0.f, 1.f));
	Put(Root, Dimmer, 0.f, 0.f, W, H);
	Refresh();
}

void UBBPhoneScreenWidget::SetScreen(EBBPhoneScreen InScreen)
{
	if (Screen == InScreen)
	{
		return;
	}
	Screen = InScreen;
	ScreenTime = 0.f;
	Refresh();
}

void UBBPhoneScreenWidget::SetPlayback(float InProgress)
{
	Progress = FMath::Clamp(InProgress, 0.f, 1.f);
}

void UBBPhoneScreenWidget::TapAttachment()
{
	TapTime = Clock;
}

void UBBPhoneScreenWidget::PressConfirm()
{
	PressTime = Clock;
}

void UBBPhoneScreenWidget::Refresh()
{
	if (!Root)
	{
		return;
	}
	const bool bLock = Screen == EBBPhoneScreen::Notify;
	const bool bChat = Screen == EBBPhoneScreen::Message || Screen == EBBPhoneScreen::Playing || Screen == EBBPhoneScreen::Confirm || Screen == EBBPhoneScreen::Done;
	LockPanel->SetVisibility(bLock ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	ChatPanel->SetVisibility(bChat ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	const bool bPlay = Screen == EBBPhoneScreen::Playing;
	WaveRow->SetVisibility(ESlateVisibility::HitTestInvisible);
	ConfirmButton->SetVisibility(Screen == EBBPhoneScreen::Confirm || Screen == EBBPhoneScreen::Done ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	AttachTitle->SetText(FText::FromString(bPlay ? TEXT("첨부 음성  /  재생 중") : TEXT("LAST_ENCORE.wav")));
	const bool bPlayed = Screen == EBBPhoneScreen::Confirm || Screen == EBBPhoneScreen::Done;
	AttachSub->SetText(FText::FromString(bPlay ? TEXT("LAST_ENCORE.wav  ·  미완성 공연 음원") : (bPlayed ? TEXT("미완성 공연 음원  ·  재생 끝") : TEXT("미완성 공연 음원  ·  0:07"))));
	PlayGlyph->SetText(FText::FromString(bPlay ? TEXT("II") : TEXT("▶")));
}

void UBBPhoneScreenWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (!Root)
	{
		return;
	}
	Clock += InDeltaTime;
	ScreenTime += InDeltaTime;

	// wake-up / fade
	float Wake = Screen == EBBPhoneScreen::Off ? 0.f : Ease(ScreenTime / 0.35f);
	if (Screen != EBBPhoneScreen::Off && Screen != EBBPhoneScreen::Notify)
	{
		Wake = 1.f;
	}
	float Dim = 1.f - Wake * Brightness;
	if (Screen == EBBPhoneScreen::Done)
	{
		Dim = FMath::Max(Dim, Ease((ScreenTime - 0.25f) / 0.6f));
	}
	Dimmer->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, FMath::Clamp(Dim, 0.f, 1.f)));

	// notification card slides in
	if (Screen == EBBPhoneScreen::Notify && NotifyCard)
	{
		const float A = Ease((ScreenTime - 0.15f) / 0.45f);
		NotifyCard->SetRenderTranslation(FVector2D(0.f, (1.f - A) * -60.f));
		NotifyCard->SetRenderOpacity(A);
	}
	// chat opens: bubble rises in
	if (Screen == EBBPhoneScreen::Message && Bubble)
	{
		const float A = Ease((ScreenTime - 0.1f) / 0.5f);
		const float B = Ease((ScreenTime - 0.45f) / 0.5f);
		Bubble->SetRenderTranslation(FVector2D(0.f, (1.f - A) * 40.f));
		Bubble->SetRenderOpacity(A);
		AttachCard->SetRenderTranslation(FVector2D(0.f, (1.f - B) * 40.f));
		AttachCard->SetRenderOpacity(B);
	}
	else if (Bubble)
	{
		Bubble->SetRenderTranslation(FVector2D::ZeroVector);
		Bubble->SetRenderOpacity(1.f);
		AttachCard->SetRenderOpacity(1.f);
	}

	// attachment card: lights up when tapped / playing. The damaged end of the file is only heard, not shown.
	const float Tap = FMath::Clamp(1.f - (Clock - TapTime) / 0.5f, 0.f, 1.f);
	const bool bPlay = Screen == EBBPhoneScreen::Playing;
	const bool bPlayed = Screen == EBBPhoneScreen::Confirm || Screen == EBBPhoneScreen::Done;
	const float Shown = bPlay ? Progress : (bPlayed ? 1.f : 0.f);
	{
		const FLinearColor Fill = FMath::Lerp(FLinearColor(0.06f, 0.08f, 0.13f, 1.f), FLinearColor(0.10f, 0.20f, 0.30f, 1.f), FMath::Max(Tap, bPlay ? 0.6f : 0.f));
		const FLinearColor Edge = FLinearColor(PCyan.R, PCyan.G, PCyan.B, 0.35f + 0.6f * FMath::Max(Tap, bPlay ? 0.5f : 0.f));
		AttachCard->SetBrush(Rounded(Fill, Edge, 24.f, 2.f));
		PlayDisc->SetBrush(Rounded(PCyan, FLinearColor(1.f, 1.f, 1.f, 0.2f + 0.8f * Tap), 35.f, 3.f * Tap));
		AttachCard->SetRenderTransformPivot(FVector2D(0.5f, 0.5f));
		AttachCard->SetRenderScale(FVector2D(1.f - 0.03f * Tap));
	}
	// waveform: still when not playing, moving while playing, played part in cyan
	for (int32 i = 0; i < WaveBars.Num(); ++i)
	{
		const float X = i / float(NumBars - 1);
		const float Shape = 0.35f + 0.65f * FMath::Abs(FMath::Sin(X * 9.1f + 0.7f) * FMath::Cos(X * 3.3f));
		float Hgt = 10.f + 46.f * Shape;
		if (bPlay)
		{
			const float Live = 0.55f + 0.45f * FMath::Sin(Clock * 9.f + i * 1.7f) * FMath::Sin(Clock * 3.1f + i * 0.6f);
			Hgt = 8.f + 58.f * Shape * Live;
		}
		WaveBars[i]->SetHeightOverride(Hgt);
		WaveFills[i]->SetBrushColor((bPlay || bPlayed) && X <= Shown ? PCyan : FLinearColor(0.55f, 0.62f, 0.75f, 0.55f));
	}
	ProgressFill->SetWidthOverride((W - 68.f - 48.f) * Shown);
	{
		const int32 Sec = FMath::Min(7, FMath::FloorToInt(Shown * 7.2f));
		TimeText->SetText(FText::FromString(FString::Printf(TEXT("0:%02d / 0:07"), Sec)));
	}

	// confirm button: gentle pulse while waiting, solid when pressed
	if (ConfirmButton && ConfirmButton->GetVisibility() != ESlateVisibility::Collapsed)
	{
		const float Pressed = FMath::Clamp((Clock - PressTime) / 0.12f, 0.f, 1.f) * (PressTime > 0.f ? 1.f : 0.f);
		const float Pulse = 0.5f + 0.5f * FMath::Sin(Clock * 3.2f);
		const float In = Ease(ScreenTime / 0.4f);
		ConfirmButton->SetBrush(Rounded(FMath::Lerp(FLinearColor(0.05f, 0.14f, 0.22f, 0.9f), PCyan, Pressed),
			FLinearColor(PCyan.R, PCyan.G, PCyan.B, 0.45f + 0.55f * (Pressed > 0.f ? 1.f : Pulse)), 48.f, 3.f));
		ConfirmLabel->SetColorAndOpacity(FSlateColor(FMath::Lerp(PWhite, FLinearColor(0.02f, 0.04f, 0.08f, 1.f), Pressed)));
		if (ConfirmKey)
		{
			ConfirmKey->SetBrush(Rounded(FMath::Lerp(FLinearColor(0.92f, 0.96f, 1.f, 1.f), FLinearColor(0.02f, 0.04f, 0.08f, 0.25f), Pressed), FLinearColor(1.f, 1.f, 1.f, 0.6f), 8.f, 1.f));
		}
		ConfirmButton->SetRenderOpacity(Screen == EBBPhoneScreen::Done ? 1.f : In);
		ConfirmButton->SetRenderTranslation(FVector2D(0.f, (1.f - In) * 30.f));
	}
}
