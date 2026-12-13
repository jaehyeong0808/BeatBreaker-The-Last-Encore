// [AI: Claude, ChatGPT] 시작 - 무대 동기화 스크린(기록 복원 진행 표시) 코드 초안 생성 후 팀원이 수정
#include "Story/BBSyncScreen.h"

#include "Story/BBStorySubsystem.h"
#include "Components/RectLightComponent.h"
#include "Components/WidgetComponent.h"
#include "Engine/GameInstance.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Kismet/GameplayStatics.h"
#include "Rendering/DrawElements.h"
#include "Sound/SoundBase.h"
#include "Styling/CoreStyle.h"

namespace
{
	constexpr float W = 1600.f;
	constexpr float H = 900.f;
	constexpr int32 LiveSamples = 220;

	const FLinearColor Cyan(0.30f, 0.85f, 1.f, 1.f);
	const FLinearColor Amber(1.f, 0.62f, 0.18f, 1.f);
	const FLinearColor Violet(0.72f, 0.55f, 1.f, 1.f);
	const FLinearColor Green(0.45f, 1.f, 0.6f, 1.f);
	const FLinearColor Red(1.f, 0.25f, 0.22f, 1.f);
	const FLinearColor Dim(0.55f, 0.65f, 0.78f, 1.f);

	struct FPaintCtx
	{
		const FGeometry& G;
		FSlateWindowElementList& L;
		int32 Layer;
		float Power;
	};

	const FSlateBrush* WhiteBrush()
	{
		return FCoreStyle::Get().GetBrush("GenericWhiteBox");
	}

	FLinearColor P(const FPaintCtx& C, FLinearColor Col, float A = 1.f)
	{
		Col.A *= A * C.Power;
		return Col;
	}

	void Box(const FPaintCtx& C, float X, float Y, float Wd, float Ht, const FLinearColor& Col)
	{
		FSlateDrawElement::MakeBox(C.L, C.Layer, C.G.ToPaintGeometry(FVector2f(Wd, Ht), FSlateLayoutTransform(FVector2f(X, Y))),
			WhiteBrush(), ESlateDrawEffect::None, Col);
	}

	FVector2D Measure(const FString& T, const FSlateFontInfo& F)
	{
		if (FSlateApplication::IsInitialized())
		{
			return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F);
		}
		return FVector2D(T.Len() * F.Size * 0.6f, F.Size * 1.3f);
	}

	/** Align 0 = left, 0.5 = centre, 1 = right of X. */
	void Txt(const FPaintCtx& C, float X, float Y, const FString& T, int32 Size, const FLinearColor& Col, bool bBold = false, float Align = 0.f)
	{
		if (T.IsEmpty())
		{
			return;
		}
		const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size);
		if (Align > 0.f)
		{
			X -= static_cast<float>(Measure(T, F).X) * Align;
		}
		FSlateDrawElement::MakeText(C.L, C.Layer + 1, C.G.ToPaintGeometry(FVector2f(W, Size * 2.f), FSlateLayoutTransform(FVector2f(X, Y))),
			T, F, ESlateDrawEffect::None, Col);
	}

	void Poly(const FPaintCtx& C, const TArray<FVector2f>& Pts, const FLinearColor& Col, float Thick)
	{
		if (Pts.Num() > 1)
		{
			FSlateDrawElement::MakeLines(C.L, C.Layer, C.G.ToPaintGeometry(), Pts, ESlateDrawEffect::None, Col, true, Thick);
		}
	}

	/** The accident-day motion signal: beats with a recorded shape, three damaged stretches. X 0..1 -> -1..1. */
	float PastSignal(float X)
	{
		const float Beat = X * 14.f;
		const float Frac = Beat - FMath::FloorToFloat(Beat);
		const int32 Idx = FMath::FloorToInt(Beat);
		const float Amp = 0.45f + 0.5f * FMath::Abs(FMath::Sin(Idx * 2.17f + 0.4f));
		const float Pulse = FMath::Exp(-Frac * 9.f) * FMath::Sin(Frac * 38.f) * Amp;
		return Pulse + 0.06f * FMath::Sin(X * 230.f);
	}

	bool Damaged(float X)
	{
		return (X > 0.27f && X < 0.35f) || (X > 0.61f && X < 0.69f) || (X > 0.86f && X < 0.9f);
	}

	float VoiceEnvelope(float X, float Seed)
	{
		const float Words = FMath::Abs(FMath::Sin(X * 9.f + Seed)) * FMath::Abs(FMath::Sin(X * 23.f + Seed * 1.7f));
		const float Edge = FMath::Clamp(X * 12.f, 0.f, 1.f) * FMath::Clamp((1.f - X) * 10.f, 0.f, 1.f);
		return (0.15f + 0.85f * Words) * Edge;
	}

	FString Clock2(float Sec)
	{
		const int32 S = FMath::Max(0, FMath::FloorToInt(Sec));
		return FString::Printf(TEXT("%d:%02d"), S / 60, S % 60);
	}
}

// ---------------------------------------------------------------- widget

int32 UBBSyncScreenWidget::NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry, const FSlateRect& MyCullingRect,
	FSlateWindowElementList& OutDrawElements, int32 LayerId, const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const
{
	const int32 Base = Super::NativePaint(Args, AllottedGeometry, MyCullingRect, OutDrawElements, LayerId, InWidgetStyle, bParentEnabled);
	if (!State)
	{
		return Base;
	}
	const FBBSyncScreenState& S = *State;
	FPaintCtx C{ AllottedGeometry, OutDrawElements, Base + 1, FMath::Clamp(S.Power, 0.f, 1.f) };

	// Screen body: near black, faint scanlines, frame.
	Box(C, 0, 0, W, H, FLinearColor(0.004f, 0.008f, 0.02f, 1.f));
	if (C.Power <= 0.01f)
	{
		return C.Layer + 2;
	}
	for (float Y = 0.f; Y < H; Y += 6.f)
	{
		Box(C, 0, Y, W, 1.f, P(C, FLinearColor(0.3f, 0.6f, 1.f, 0.025f)));
	}
	const FLinearColor Frame = S.Mode == EBBSyncMode::Playback ? S.Accent : (S.Mode == EBBSyncMode::Restored ? Green : Cyan);
	Box(C, 0, 0, W, 4, P(C, Frame, 0.8f));
	Box(C, 0, H - 4, W, 4, P(C, Frame, 0.8f));
	Box(C, 0, 0, 4, H, P(C, Frame, 0.8f));
	Box(C, W - 4, 0, 4, H, P(C, Frame, 0.8f));

	// Header bar.
	Box(C, 4, 4, W - 8, 70, P(C, FLinearColor(0.05f, 0.12f, 0.2f, 0.9f)));
	Txt(C, 36, 14, TEXT("ECHO  MOTION SYNC"), 30, P(C, Cyan), true);
	FString ModeLabel;
	FLinearColor ModeCol = Cyan;
	switch (S.Mode)
	{
	case EBBSyncMode::Standby: ModeLabel = TEXT("대기 중"); ModeCol = Dim; break;
	case EBBSyncMode::Sync:
	case EBBSyncMode::Matched: ModeLabel = TEXT("사고 기록 대조 중"); break;
	case EBBSyncMode::Restored: ModeLabel = TEXT("부분 복원 완료"); ModeCol = Green; break;
	case EBBSyncMode::Playback: ModeLabel = TEXT("음성 기록 재생"); ModeCol = S.Accent; break;
	case EBBSyncMode::Transfer: ModeLabel = TEXT("파일 전송"); ModeCol = Cyan; break;
	default: break;
	}
	const bool bBlink = FMath::Fmod(S.Clock, 1.f) < 0.6f;
	Box(C, W - 60, 30, 16, 16, P(C, ModeCol, bBlink ? 1.f : 0.25f));
	Txt(C, W - 76, 16, ModeLabel, 28, P(C, ModeCol), true, 1.f);

	const float CapTop = 668.f;

	if (S.Mode == EBBSyncMode::Standby)
	{
		Txt(C, W * 0.5f, 250, TEXT("ECHO 리허설 시스템"), 64, P(C, FLinearColor(0.85f, 0.93f, 1.f, 1.f)), true, 0.5f);
		Txt(C, W * 0.5f, 360, TEXT("보조 전원 연결됨  ·  동작 기록 장치 대기"), 36, P(C, Cyan), false, 0.5f);
		Txt(C, W * 0.5f, 470, TEXT("연습 로봇을 기동하면 지금의 동작을 사고 당일 기록과 대조합니다"), 30, P(C, Dim, 0.6f + 0.4f * (bBlink ? 1.f : 0.f)), false, 0.5f);
		// idle trace
		TArray<FVector2f> Pts;
		for (int32 i = 0; i <= 160; ++i)
		{
			const float X = 200.f + i * 7.5f;
			Pts.Add(FVector2f(X, 600.f + 6.f * FMath::Sin(i * 0.35f + S.Clock * 3.f)));
		}
		Poly(C, Pts, P(C, Cyan, 0.5f), 2.f);
		return C.Layer + 3;
	}

	if (S.Mode == EBBSyncMode::Sync || S.Mode == EBBSyncMode::Matched || S.Mode == EBBSyncMode::Restored)
	{
		const float L0 = 60.f, R0 = 1140.f;
		const float Span = R0 - L0;
		// Row 1: Rion now.
		Txt(C, L0, 96, TEXT("현재 동작  —  리온"), 30, P(C, Cyan), true);
		Box(C, L0, 140, Span, 180, P(C, FLinearColor(0.02f, 0.06f, 0.1f, 0.9f)));
		{
			TArray<FVector2f> Pts;
			const int32 N = S.Live.Num();
			for (int32 i = 0; i < N; ++i)
			{
				Pts.Add(FVector2f(L0 + Span * i / FMath::Max(N - 1, 1), 230.f - 80.f * S.Live[i]));
			}
			Poly(C, Pts, P(C, Cyan), 3.f);
		}
		// Row 2: the accident day (damaged).
		Txt(C, L0, 346, TEXT("사고 당일 동작 신호  —  손상됨"), 30, P(C, Amber), true);
		Box(C, L0, 390, Span, 180, P(C, FLinearColor(0.1f, 0.05f, 0.01f, 0.9f)));
		{
			const int32 N = 260;
			TArray<FVector2f> Seg;
			bool bSegDamaged = false;
			for (int32 i = 0; i <= N; ++i)
			{
				const float X = static_cast<float>(i) / N;
				const bool bD = Damaged(X);
				const int32 GlowIdx = FMath::Clamp(FMath::FloorToInt(X * (S.HitGlow.Num() - 1)), 0, FMath::Max(S.HitGlow.Num() - 1, 0));
				const float Lit = S.HitGlow.Num() > 0 ? S.HitGlow[GlowIdx] : 0.f;
				const float Y = bD ? 480.f + 10.f * FMath::Sin(X * 900.f + S.Clock * 20.f) : 480.f - 75.f * PastSignal(X);
				if (i > 0 && bD != bSegDamaged)
				{
					Poly(C, Seg, bSegDamaged ? P(C, Red, 0.55f) : P(C, Amber, 0.85f), 3.f);
					Seg.Reset();
				}
				bSegDamaged = bD;
				Seg.Add(FVector2f(L0 + Span * X, Y));
				if (Lit > 0.05f && !bD)
				{
					// overlap with Rion's beat-matched moves: the old signal lights up there
					Box(C, L0 + Span * X - 2.f, 392.f, 5.f, 176.f, P(C, Cyan, 0.18f * Lit));
				}
			}
			Poly(C, Seg, bSegDamaged ? P(C, Red, 0.55f) : P(C, Amber, 0.85f), 3.f);
			Txt(C, L0 + Span * 0.31f, 536, TEXT("손상"), 22, P(C, Red, 0.8f), true, 0.5f);
			Txt(C, L0 + Span * 0.65f, 536, TEXT("손상"), 22, P(C, Red, 0.8f), true, 0.5f);
		}
		// Right column: match + fragments.
		const float RX = 1190.f;
		Txt(C, RX, 96, TEXT("일치율"), 30, P(C, Dim), true);
		const FLinearColor MCol = S.Mode == EBBSyncMode::Restored ? Green : FMath::Lerp(Amber, Cyan, FMath::Clamp(S.Match * 1.4f, 0.f, 1.f));
		Txt(C, RX, 140, FString::Printf(TEXT("%d%%"), FMath::RoundToInt(S.Match * 100.f)), 110, P(C, MCol), true);
		Box(C, RX, 300, 350, 18, P(C, FLinearColor(0.1f, 0.15f, 0.2f, 1.f)));
		Box(C, RX, 300, 350 * FMath::Clamp(S.Match, 0.f, 1.f), 18, P(C, MCol));
		Txt(C, RX, 346, TEXT("기록 조각"), 30, P(C, Dim), true);
		for (int32 i = 0; i < S.FragmentCount; ++i)
		{
			const bool bOn = i < S.Fragments;
			const float Off = bOn ? 0.f : 14.f * FMath::Sin(S.Clock * 2.f + i * 1.9f);   // loose fragments drift out of line
			Box(C, RX + i * 50.f, 400.f + Off, 40.f, 90.f, P(C, bOn ? MCol : Amber, bOn ? 0.9f : 0.3f));
		}
		Txt(C, RX, 506, FString::Printf(TEXT("%d / %d 정렬"), S.Fragments, S.FragmentCount), 28, P(C, Dim));

		if (S.Mode == EBBSyncMode::Restored && S.CaptionAge < 0.f)
		{
			Box(C, 4, CapTop, W - 8, H - CapTop - 4, P(C, FLinearColor(0.02f, 0.1f, 0.05f, 0.9f)));
			Txt(C, W * 0.5f, CapTop + 28, TEXT("음성 기록 일부 복원 완료"), 56, P(C, Green), true, 0.5f);
			Txt(C, W * 0.5f, CapTop + 118, TEXT("제어 장치에서 복원된 기록을 확인하세요"), 32, P(C, FLinearColor::White, bBlink ? 1.f : 0.45f), false, 0.5f);
		}
	}

	if (S.Mode == EBBSyncMode::Playback)
	{
		Txt(C, 60, 100, S.PlayTitle, 56, P(C, S.Accent), true);
		Txt(C, 60, 180, S.PlayMeta, 28, P(C, Dim));
		const float T = FMath::Clamp(S.ModeTime / FMath::Max(S.PlayLength, 0.5f), 0.f, 1.f);
		const float L0 = 60.f, Span = W - 120.f, Mid = 400.f;
		const float Seed = S.PlayTitle.Len() * 0.7f;
		for (int32 i = 0; i < 120; ++i)
		{
			const float X = (i + 0.5f) / 120.f;
			const float Env = VoiceEnvelope(X, Seed);
			const bool bPlayed = X <= T;
			const float Wob = bPlayed && FMath::Abs(X - T) < 0.03f ? 1.f + 0.4f * FMath::Sin(S.Clock * 40.f + i) : 1.f;
			const float Hh = 8.f + 150.f * Env * Wob;
			Box(C, L0 + Span * X - 4.f, Mid - Hh * 0.5f, 8.f, Hh, P(C, bPlayed ? S.Accent : Dim, bPlayed ? 0.95f : 0.25f));
		}
		Box(C, L0, 520, Span, 8, P(C, FLinearColor(0.12f, 0.12f, 0.16f, 1.f)));
		Box(C, L0, 520, Span * T, 8, P(C, S.Accent));
		Txt(C, L0, 540, Clock2(S.ModeTime), 26, P(C, Dim));
		Txt(C, L0 + Span, 540, Clock2(S.PlayLength), 26, P(C, Dim), false, 1.f);
	}

	if (S.Mode == EBBSyncMode::Transfer)
	{
		const float T = FMath::Clamp(S.ModeTime / FMath::Max(S.TransferLength, 0.5f), 0.f, 1.f);
		Txt(C, W * 0.5f, 110, S.TransferTitle, 44, P(C, FLinearColor::White), true, 0.5f);
		// device -> phone
		Box(C, 200, 230, 300, 230, P(C, FLinearColor(0.05f, 0.12f, 0.2f, 1.f)));
		Txt(C, 350, 320, TEXT("제어 장치"), 34, P(C, Cyan), true, 0.5f);
		Box(C, 1150, 200, 170, 300, P(C, FLinearColor(0.05f, 0.12f, 0.2f, 1.f)));
		Box(C, 1162, 214, 146, 250, P(C, T >= 1.f ? Green : Cyan, 0.25f + 0.2f * T));
		Txt(C, 1235, 515, TEXT("리온의 휴대폰"), 30, P(C, Cyan), true, 0.5f);
		for (int32 i = 0; i < 9; ++i)
		{
			const float Ph = FMath::Fmod(S.Clock * 1.4f + i / 9.f, 1.f);
			if (T < 1.f)
			{
				Box(C, 520 + 610 * Ph, 335, 22, 22, P(C, Cyan, 0.9f * (1.f - FMath::Abs(Ph - 0.5f) * 1.6f)));
			}
		}
		Box(C, 200, 590, 1120, 16, P(C, FLinearColor(0.1f, 0.15f, 0.2f, 1.f)));
		Box(C, 200, 590, 1120 * T, 16, P(C, T >= 1.f ? Green : Cyan));
		Txt(C, W * 0.5f, 622, T >= 1.f ? S.TransferDone : FString::Printf(TEXT("전송 중  %d%%"), FMath::RoundToInt(T * 100.f)), 36,
			P(C, T >= 1.f ? Green : Dim), T >= 1.f, 0.5f);
		return C.Layer + 3;
	}

	// Caption: the recovered voice as text (no voice acting yet).
	if (S.CaptionAge >= 0.f && (S.Mode != EBBSyncMode::Transfer))
	{
		C.Layer = Base + 10;   // above the graphs
		const float A = FMath::Clamp(S.CaptionAge / 0.25f, 0.f, 1.f);
		Box(C, 4, CapTop, W - 8, H - CapTop - 4, P(C, FLinearColor(0.f, 0.f, 0.f, 0.75f), A));
		Box(C, 4, CapTop, 10, H - CapTop - 4, P(C, S.Accent, A));
		Txt(C, 48, CapTop + 18, S.Header, 28, P(C, S.Accent, A), true);
		const FString Line = S.Speaker.IsEmpty() ? S.Text : FString::Printf(TEXT("%s   %s"), *S.Speaker, *S.Text);
		Txt(C, 48, CapTop + 74, Line, 60, P(C, FLinearColor::White, A), true);
	}

	// "동작 신호 일치" banner across the screen.
	if (S.BannerAge >= 0.f && S.BannerAge < 4.5f)
	{
		C.Layer = Base + 20;   // above everything
		const float In = FMath::Clamp(S.BannerAge / 0.15f, 0.f, 1.f);
		const float Out = FMath::Clamp((4.5f - S.BannerAge) / 0.5f, 0.f, 1.f);
		const float Flick = S.BannerAge < 0.4f ? (FMath::Fmod(S.BannerAge * 25.f, 1.f) < 0.5f ? 1.f : 0.3f) : 1.f;
		const float A = In * Out * Flick;
		Box(C, 0, 190, W, 330, P(C, FLinearColor(0.f, 0.04f, 0.08f, 0.97f), A));
		Box(C, 0, 190, W, 6, P(C, Cyan, A));
		Box(C, 0, 514, W, 6, P(C, Cyan, A));
		Txt(C, W * 0.5f, 230, TEXT("동작 신호 일치"), 120, P(C, FLinearColor(0.75f, 0.97f, 1.f, 1.f), A), true, 0.5f);
		Txt(C, W * 0.5f, 410, TEXT("음성 기록 일부 복원"), 56, P(C, Cyan, A), true, 0.5f);
	}
	return Base + 23;
}

// ---------------------------------------------------------------- actor

ABBSyncScreen::ABBSyncScreen()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Screen = CreateDefaultSubobject<UWidgetComponent>(TEXT("Screen"));
	Screen->SetupAttachment(Root);
	Screen->SetWidgetSpace(EWidgetSpace::World);
	Screen->SetWidgetClass(UBBSyncScreenWidget::StaticClass());
	Screen->SetDrawSize(FVector2D(W, H));
	Screen->SetPivot(FVector2D(0.5f, 0.5f));
	Screen->SetBlendMode(EWidgetBlendMode::Opaque);
	Screen->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Screen->SetCastShadow(false);
	Screen->SetTwoSided(false);

	Glow = CreateDefaultSubobject<URectLightComponent>(TEXT("Glow"));
	Glow->SetupAttachment(Root);
	Glow->SetRelativeLocation(FVector(15.f, 0.f, 0.f));
	Glow->SetIntensityUnits(ELightUnits::Candelas);
	Glow->SetIntensity(0.f);
	Glow->SetCastShadows(false);
	Glow->SetAttenuationRadius(900.f);
	Glow->SetBarnDoorAngle(60.f);

	S.Live.Init(0.f, LiveSamples);
	S.HitGlow.Init(0.f, 120);
}

void ABBSyncScreen::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	const float Scale = SizeCm.X / W;
	Screen->SetRelativeScale3D(FVector(1.f, Scale, Scale));
	Glow->SetSourceWidth(SizeCm.X);
	Glow->SetSourceHeight(SizeCm.Y);
}

void ABBSyncScreen::BeginPlay()
{
	Super::BeginPlay();
	if (!MatchSound)
	{
		MatchSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_SyncMatch.SW_BB_SyncMatch"));
	}
	if (!TransferSound)
	{
		TransferSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_DataTransfer.SW_BB_DataTransfer"));
	}
	if (UBBSyncScreenWidget* UI = Cast<UBBSyncScreenWidget>(Screen->GetUserWidgetObject()))
	{
		UI->State = &S;
	}
	Bind();
}

void ABBSyncScreen::Bind()
{
	UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
	if (!Story || bBound)
	{
		return;
	}
	bBound = true;
	Story->OnFlagChanged.AddUObject(this, &ABBSyncScreen::OnFlagChanged);
	Story->OnLineShown.AddUObject(this, &ABBSyncScreen::OnLine);
	if (!RestoredFlag.IsNone() && Story->HasFlag(RestoredFlag))
	{
		SetMode(EBBSyncMode::Restored);
		S.Match = S.MatchTarget = 1.f;
		S.Fragments = S.FragmentCount;
	}
	else if (PowerFlag.IsNone() || Story->HasFlag(PowerFlag))
	{
		SetMode(EBBSyncMode::Standby);
	}
}

void ABBSyncScreen::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr)
	{
		Story->OnFlagChanged.RemoveAll(this);
		Story->OnLineShown.RemoveAll(this);
	}
	Super::EndPlay(EndPlayReason);
}

void ABBSyncScreen::OnFlagChanged(FName Flag)
{
	if (S.Mode == EBBSyncMode::Off && (PowerFlag.IsNone() || Flag == PowerFlag))
	{
		SetMode(EBBSyncMode::Standby);
	}
}

void ABBSyncScreen::OnLine(const FBBLine& Line)
{
	if (Line.ScreenCue.IsNone())
	{
		return;
	}
	const FString Cue = Line.ScreenCue.ToString().ToLower();
	const float Len = Line.Duration > 0.f ? Line.Duration : FMath::Clamp(1.4f + Line.Text.Len() * 0.085f, 2.2f, 7.5f);
	if (Cue == TEXT("echo"))
	{
		if (S.Mode == EBBSyncMode::Off || S.Mode == EBBSyncMode::Standby)
		{
			SetMode(EBBSyncMode::Sync);
		}
		ShowMatchBanner();
		ShowCaption(Line.Tag.IsEmpty() ? TEXT("복원된 음성  ·  사고 당일 기록") : Line.Tag, Line.Speaker, Line.Text, Amber);
	}
	else if (Cue == TEXT("record") || Cue == TEXT("memo"))
	{
		const bool bMemo = Cue == TEXT("memo");
		SetMode(EBBSyncMode::Playback);
		S.Accent = bMemo ? Violet : Amber;
		S.PlayTitle = !Line.Tag.IsEmpty() ? Line.Tag : (bMemo ? TEXT("최근 음성 메모  —  이브") : TEXT("사고 당일 음성 기록"));
		S.PlayMeta = bMemo ? TEXT("제어 장치  ·  최근 저장된 파일  ·  보낸 사람: 이브")
			: TEXT("공연 시스템 기록  ·  사고 당일 21:47  ·  동작 대조로 일부 복원");
		S.PlayLength = Len;
		if (Line.Speaker.IsEmpty())
		{
			ClearCaption();   // a system line ("재생") is already the subtitle; the screen keeps to the record
		}
		else
		{
			ShowCaption(S.PlayTitle, Line.Speaker, Line.Text, S.Accent);
		}
	}
	else if (Cue == TEXT("transfer"))
	{
		SetMode(EBBSyncMode::Transfer);
		S.TransferTitle = TEXT("복원된 음성 파일 2개  →  리온의 휴대폰");
		S.TransferDone = TEXT("저장 완료  ·  음성 파일 2개");
		S.TransferLength = FMath::Min(1.6f, Len * 0.6f);
		if (TransferSound)
		{
			UGameplayStatics::PlaySoundAtLocation(this, TransferSound, GetActorLocation(), 0.9f);
		}
	}
	else if (Cue == TEXT("restored"))
	{
		SetMode(EBBSyncMode::Restored);
		S.MatchTarget = 1.f;
		S.Fragments = S.FragmentCount;
		ClearCaption();
	}
	else if (Cue == TEXT("standby"))
	{
		SetMode(EBBSyncMode::Standby);
	}
	else if (Cue == TEXT("sync"))
	{
		SetMode(EBBSyncMode::Sync);
	}
	else if (Cue == TEXT("caption"))
	{
		const FLinearColor A = Line.Style == EBBLineStyle::PastRecord ? Amber : Line.Style == EBBLineStyle::RecentMemo ? Violet : Cyan;
		ShowCaption(Line.Tag, Line.Speaker, Line.Text, A);
	}
	else if (Cue == TEXT("clear"))
	{
		ClearCaption();
	}
}

void ABBSyncScreen::SetMode(EBBSyncMode NewMode)
{
	if (S.Mode != NewMode)
	{
		S.Mode = NewMode;
		S.ModeTime = 0.f;
	}
}

void ABBSyncScreen::PulseLive(float Strength, bool bGood)
{
	S.PendingPulse = FMath::Max(S.PendingPulse, Strength);
	S.bPulseGood = S.bPulseGood || bGood;
}

void ABBSyncScreen::SetMatch(float InMatch, int32 InFragments)
{
	S.MatchTarget = FMath::Clamp(InMatch, 0.f, 1.f);
	S.Fragments = FMath::Clamp(InFragments, 0, S.FragmentCount);
}

void ABBSyncScreen::ShowMatchBanner()
{
	S.BannerAge = 0.f;
	if (MatchSound)
	{
		UGameplayStatics::PlaySound2D(this, MatchSound, 0.8f);
	}
}

void ABBSyncScreen::ShowCaption(const FString& Header, const FString& Speaker, const FString& Text, const FLinearColor& Accent)
{
	S.Header = Header;
	S.Speaker = Speaker;
	S.Text = Text;
	if (S.Mode != EBBSyncMode::Playback)
	{
		S.Accent = Accent;
	}
	S.CaptionAge = 0.f;
}

void ABBSyncScreen::ClearCaption()
{
	S.CaptionAge = -1.f;
}

void ABBSyncScreen::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Bind();
	S.Clock += DeltaSeconds;
	S.ModeTime += DeltaSeconds;
	S.Power = FMath::FInterpTo(S.Power, S.Mode == EBBSyncMode::Off ? 0.f : 1.f, DeltaSeconds, 3.f);
	S.Match = FMath::FInterpTo(S.Match, S.MatchTarget, DeltaSeconds, 2.5f);
	if (S.BannerAge >= 0.f)
	{
		S.BannerAge += DeltaSeconds;
		if (S.BannerAge > 5.f)
		{
			S.BannerAge = -1.f;
		}
	}
	if (S.CaptionAge >= 0.f)
	{
		S.CaptionAge += DeltaSeconds;
		// A caption over the sync view goes after a while; record playback keeps it until the next line / the end.
		if ((S.Mode == EBBSyncMode::Sync || S.Mode == EBBSyncMode::Matched) && S.CaptionAge > 7.f)
		{
			S.CaptionAge = -1.f;
		}
	}

	// Live signal: scrolls left; a hit is a sharp burst, otherwise a quiet idle trace.
	if (S.PendingPulse > 0.f)
	{
		S.PulseEnv = FMath::Max(S.PulseEnv, S.PendingPulse);
		if (S.bPulseGood)
		{
			// light the old signal where the scan line is: Rion's move overlaps the recorded one there
			const float Scan = FMath::Fmod(S.Clock / 6.f, 1.f);
			const int32 N = S.HitGlow.Num();
			const int32 C0 = FMath::FloorToInt(Scan * N);
			for (int32 k = -4; k <= 4; ++k)
			{
				const int32 I = (C0 + k + N) % N;
				S.HitGlow[I] = FMath::Max(S.HitGlow[I], 1.f - FMath::Abs(k) * 0.15f);
			}
		}
		S.PendingPulse = 0.f;
		S.bPulseGood = false;
	}
	const int32 Steps = FMath::Max(1, FMath::RoundToInt(DeltaSeconds * 70.f));
	for (int32 k = 0; k < Steps; ++k)
	{
		S.Phase += 0.9f;
		S.PulseEnv *= 0.9f;
		const float V = S.PulseEnv * FMath::Sin(S.Phase) + 0.05f * FMath::Sin(S.Clock * 7.f + k) + FMath::FRandRange(-0.03f, 0.03f);
		S.Live.RemoveAt(0, EAllowShrinking::No);
		S.Live.Add(FMath::Clamp(V, -1.f, 1.f));
	}
	for (float& G : S.HitGlow)
	{
		G = FMath::Max(S.Match > 0.95f ? 0.6f : 0.f, G - DeltaSeconds * 0.08f);
	}

	// Back to the restored view once a playback / transfer is over and no line is running.
	if (S.Mode == EBBSyncMode::Playback || S.Mode == EBBSyncMode::Transfer)
	{
		const UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
		if (Story && !Story->IsPlayingLines() && S.ModeTime > 1.f)
		{
			SetMode(EBBSyncMode::Restored);
			ClearCaption();
		}
	}

	FLinearColor GlowCol = S.Mode == EBBSyncMode::Playback ? S.Accent : S.Mode == EBBSyncMode::Restored ? Green : Cyan;
	Glow->SetLightColor(GlowCol);
	Glow->SetIntensity(GlowIntensity * S.Power * (S.BannerAge >= 0.f && S.BannerAge < 1.f ? 2.f : 1.f));
}
// [AI] 끝
