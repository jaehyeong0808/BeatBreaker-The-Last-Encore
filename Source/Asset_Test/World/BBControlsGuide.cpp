#include "World/BBControlsGuide.h"

#include "Story/BBStorySubsystem.h"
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
#include "Engine/GameInstance.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FLinearColor GWhite(0.92f, 0.94f, 0.98f, 1.f);
	const FLinearColor GMuted(0.55f, 0.6f, 0.7f, 1.f);
	const FLinearColor GCyan(0.25f, 0.78f, 1.f, 1.f);
	const FLinearColor GGreen(0.4f, 1.f, 0.55f, 1.f);
	constexpr float BarW = 150.f;

	UTextBlock* GText(UWidgetTree* Tree, int32 Size, const FLinearColor& Color, const TCHAR* Face = TEXT("Bold"))
	{
		UTextBlock* T = Tree->ConstructWidget<UTextBlock>();
		T->SetFont(FCoreStyle::GetDefaultFontStyle(Face, Size));
		T->SetColorAndOpacity(FSlateColor(Color));
		T->SetShadowOffset(FVector2D(1.5f, 2.f));
		T->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.9f));
		return T;
	}

	FSlateBrush CapBrush(const FLinearColor& Fill, const FLinearColor& Outline, float Width)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(5.f, 5.f, 5.f, 5.f), FSlateColor(Outline), Width);
		return B;
	}

	UBorder* GBox(UWidgetTree* Tree, const FLinearColor& Color)
	{
		UBorder* B = Tree->ConstructWidget<UBorder>();
		B->SetBrushColor(Color);
		B->SetPadding(FMargin(0.f));
		return B;
	}

	USizeBox* GSized(UWidgetTree* Tree, UWidget* Child, float W, float H)
	{
		USizeBox* S = Tree->ConstructWidget<USizeBox>();
		if (W > 0.f) { S->SetWidthOverride(W); }
		if (H > 0.f) { S->SetHeightOverride(H); }
		if (Child) { S->AddChild(Child); }
		return S;
	}

	float Smooth(float X)
	{
		X = FMath::Clamp(X, 0.f, 1.f);
		return X * X * (3.f - 2.f * X);
	}
}

// ---------------------------------------------------------------- widget

TSharedRef<SWidget> UBBControlsGuideWidget::RebuildWidget()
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

UBorder* UBBControlsGuideWidget::MakeCap(UPanelWidget* Parent, const FString& Label, float W)
{
	UBorder* Cap = WidgetTree->ConstructWidget<UBorder>();
	Cap->SetBrush(CapBrush(FLinearColor(0.03f, 0.06f, 0.1f, 0.9f), FLinearColor(GCyan.R, GCyan.G, GCyan.B, 0.6f), 1.5f));
	Cap->SetHorizontalAlignment(HAlign_Center);
	Cap->SetVerticalAlignment(VAlign_Center);
	UTextBlock* T = GText(WidgetTree, 15, GWhite);
	T->SetText(FText::FromString(Label));
	Cap->AddChild(T);
	USizeBox* S = GSized(WidgetTree, Cap, W, 34.f);
	if (UHorizontalBox* H = Cast<UHorizontalBox>(Parent))
	{
		H->AddChildToHorizontalBox(S)->SetPadding(FMargin(2.f));
	}
	else if (UVerticalBox* V = Cast<UVerticalBox>(Parent))
	{
		V->AddChildToVerticalBox(S)->SetHorizontalAlignment(HAlign_Center);
	}
	return Cap;
}

void UBBControlsGuideWidget::Build()
{
	RootCanvas = WidgetTree->ConstructWidget<UCanvasPanel>();
	WidgetTree->RootWidget = RootCanvas;
	Panel = GBox(WidgetTree, FLinearColor(0.f, 0.f, 0.f, 0.f));
	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>();
	Panel->AddChild(Row);

	auto MakeCard = [this, Row](const TCHAR* Action, TObjectPtr<USizeBox>& OutFill, TObjectPtr<UTextBlock>& OutState) -> UVerticalBox*
	{
		UBorder* Card = WidgetTree->ConstructWidget<UBorder>();
		Card->SetBrush(CapBrush(FLinearColor(0.01f, 0.03f, 0.06f, 0.62f), FLinearColor(1.f, 1.f, 1.f, 0.12f), 1.f));
		Card->SetPadding(FMargin(14.f, 10.f, 14.f, 12.f));
		Row->AddChildToHorizontalBox(Card)->SetPadding(FMargin(0.f, 0.f, 14.f, 0.f));
		UVerticalBox* Box = WidgetTree->ConstructWidget<UVerticalBox>();
		Card->AddChild(Box);
		UVerticalBox* Keys = WidgetTree->ConstructWidget<UVerticalBox>();
		USizeBox* KeysHolder = GSized(WidgetTree, Keys, BarW, 80.f);
		Box->AddChildToVerticalBox(KeysHolder);
		UHorizontalBox* Label = WidgetTree->ConstructWidget<UHorizontalBox>();
		Box->AddChildToVerticalBox(Label)->SetPadding(FMargin(0.f, 6.f, 0.f, 4.f));
		UTextBlock* A = GText(WidgetTree, 17, GWhite);
		A->SetText(FText::FromString(Action));
		Label->AddChildToHorizontalBox(A)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
		OutState = GText(WidgetTree, 12, GMuted, TEXT("Regular"));
		Label->AddChildToHorizontalBox(OutState)->SetVerticalAlignment(VAlign_Bottom);
		// Progress line: fills only by doing it.
		UOverlay* Bar = WidgetTree->ConstructWidget<UOverlay>();
		Bar->AddChildToOverlay(GSized(WidgetTree, GBox(WidgetTree, FLinearColor(1.f, 1.f, 1.f, 0.12f)), BarW, 4.f));
		OutFill = GSized(WidgetTree, GBox(WidgetTree, GCyan), 0.f, 4.f);
		Bar->AddChildToOverlay(OutFill)->SetHorizontalAlignment(HAlign_Left);
		Box->AddChildToVerticalBox(Bar);
		return Keys;
	};

	UVerticalBox* MoveKeys = MakeCard(TEXT("이동"), MoveFill, MoveState);
	UHorizontalBox* Top = WidgetTree->ConstructWidget<UHorizontalBox>();
	MoveKeys->AddChildToVerticalBox(Top)->SetHorizontalAlignment(HAlign_Center);
	UHorizontalBox* Bottom = WidgetTree->ConstructWidget<UHorizontalBox>();
	MoveKeys->AddChildToVerticalBox(Bottom)->SetHorizontalAlignment(HAlign_Center);
	MoveCaps.Add(MakeCap(Top, TEXT("W"), 38.f));
	MoveCaps.Add(MakeCap(Bottom, TEXT("A"), 38.f));
	MoveCaps.Add(MakeCap(Bottom, TEXT("S"), 38.f));
	MoveCaps.Add(MakeCap(Bottom, TEXT("D"), 38.f));
	for (UBorder* C : MoveCaps)
	{
		MoveCapTexts.Add(Cast<UTextBlock>(C->GetContent()));
	}

	UVerticalBox* LookKeys = MakeCard(TEXT("카메라"), LookFill, LookState);
	UBorder* Mouse = WidgetTree->ConstructWidget<UBorder>();
	Mouse->SetHorizontalAlignment(HAlign_Center);
	Mouse->SetVerticalAlignment(VAlign_Center);
	MouseCapText = GText(WidgetTree, 13, GWhite);
	MouseCapText->SetText(FText::FromString(TEXT("마우스")));
	Mouse->AddChild(MouseCapText);
	MouseCap = Mouse;
	LookKeys->AddChildToVerticalBox(GSized(WidgetTree, Mouse, 62.f, 76.f))->SetHorizontalAlignment(HAlign_Center);

	UCanvasPanelSlot* S = RootCanvas->AddChildToCanvas(Panel);
	S->SetAnchors(FAnchors(0.f, 1.f));
	S->SetAlignment(FVector2D(0.f, 1.f));
	S->SetPosition(FVector2D(36.f, -40.f));
	S->SetAutoSize(true);
	SetVisibility(ESlateVisibility::HitTestInvisible);
	SetRenderOpacity(0.f);
}

void UBBControlsGuideWidget::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	if (!Panel)
	{
		return;
	}
	SetRenderOpacity(Smooth(Show));
	Panel->SetRenderTranslation(FVector2D(-80.f * (1.f - Smooth(Show)), 0.f));
	const APlayerController* PC = GetOwningPlayer();
	static const FKey Keys[4] = { EKeys::W, EKeys::A, EKeys::S, EKeys::D };
	const float Pulse = BeatPulse;
	auto Paint = [Pulse](UBorder* Cap, UTextBlock* Txt, bool bHeld, bool bDone, float Radius)
	{
		const FLinearColor Edge = bDone ? GGreen : GCyan;
		Cap->SetBrush(CapBrush(bHeld ? FLinearColor(Edge.R, Edge.G, Edge.B, 0.85f) : FLinearColor(0.03f, 0.06f, 0.1f, 0.9f),
			FLinearColor(Edge.R, Edge.G, Edge.B, 0.5f + 0.5f * Pulse), bHeld ? 2.5f : 1.5f));
		Cap->SetRenderScale(FVector2D(bHeld ? 0.93f : 1.f + 0.05f * Pulse));
		if (Txt)
		{
			Txt->SetColorAndOpacity(FSlateColor(bHeld ? FLinearColor(0.02f, 0.05f, 0.1f, 1.f) : GWhite));
		}
		(void)Radius;
	};
	const bool bMoveDone = MoveProgress >= 1.f;
	const bool bLookDone = LookProgress >= 1.f;
	for (int32 i = 0; i < MoveCaps.Num(); ++i)
	{
		Paint(MoveCaps[i], MoveCapTexts.IsValidIndex(i) ? MoveCapTexts[i].Get() : nullptr, PC && PC->IsInputKeyDown(Keys[i]), bMoveDone, 5.f);
	}
	Paint(MouseCap, MouseCapText, bLooking, bLookDone, 18.f);
	MoveFill->SetWidthOverride(BarW * FMath::Clamp(MoveProgress, 0.f, 1.f));
	LookFill->SetWidthOverride(BarW * FMath::Clamp(LookProgress, 0.f, 1.f));
	Cast<UBorder>(MoveFill->GetContent())->SetBrushColor(bMoveDone ? GGreen : GCyan);
	Cast<UBorder>(LookFill->GetContent())->SetBrushColor(bLookDone ? GGreen : GCyan);
	MoveState->SetText(FText::FromString(bMoveDone ? TEXT("완료") : TEXT("걸어 보기")));
	MoveState->SetColorAndOpacity(FSlateColor(bMoveDone ? GGreen : GMuted));
	LookState->SetText(FText::FromString(bLookDone ? TEXT("완료") : TEXT("둘러보기")));
	LookState->SetColorAndOpacity(FSlateColor(bLookDone ? GGreen : GMuted));
}

// ---------------------------------------------------------------- actor

ABBControlsGuide::ABBControlsGuide()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

void ABBControlsGuide::BeginPlay()
{
	Super::BeginPlay();
}

void ABBControlsGuide::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Widget)
	{
		Widget->RemoveFromParent();
		Widget = nullptr;
	}
	Super::EndPlay(EndPlayReason);
}

void ABBControlsGuide::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	UGameInstance* GI = GetGameInstance();
	UBBStorySubsystem* Story = GI ? GI->GetSubsystem<UBBStorySubsystem>() : nullptr;
	if (!PC || !Story)
	{
		return;
	}
	if (!bFinished && !DoneFlag.IsNone() && Story->HasFlag(DoneFlag))
	{
		bFinished = true;   // learned in an earlier visit
		DoneTime = 99.f;
	}
	APawn* Pawn = PC->GetPawn();
	const bool bControl = Pawn && PC->GetViewTarget() == Pawn && !PC->IsMoveInputIgnored() && !Story->IsHUDHidden()
		&& !Story->IsShotActive() && !Story->IsInFlashback() && (RequiredFlag.IsNone() || Story->HasFlag(RequiredFlag));
	ControlTime = bControl ? ControlTime + DeltaSeconds : 0.f;

	if (!Widget && !bFinished && ControlTime > StartDelay)
	{
		Widget = CreateWidget<UBBControlsGuideWidget>(PC, UBBControlsGuideWidget::StaticClass());
		if (Widget)
		{
			Widget->AddToViewport(4);
		}
	}
	if (!Widget)
	{
		return;
	}

	// Progress only from the player's own input.
	bool bLooking = false;
	if (Pawn)
	{
		const FVector Pos = Pawn->GetActorLocation();
		const FRotator Rot = PC->GetControlRotation();
		if (bHaveLast && bControl)
		{
			const bool bMoveKeys = PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::D);
			if (bMoveKeys)
			{
				Moved += FVector::Dist2D(Pos, LastPos);
			}
			float MX = 0.f, MY = 0.f;
			PC->GetInputMouseDelta(MX, MY);
			const float Turn = FMath::Abs(FMath::FindDeltaAngleDegrees(LastRot.Yaw, Rot.Yaw)) + FMath::Abs(FMath::FindDeltaAngleDegrees(LastRot.Pitch, Rot.Pitch));
			bLooking = (FMath::Abs(MX) + FMath::Abs(MY)) > 0.01f && Turn > 0.01f;
			if (bLooking)
			{
				Looked += Turn;
			}
		}
		LastPos = Pos;
		LastRot = Rot;
		bHaveLast = true;
	}
	Widget->MoveProgress = Moved / FMath::Max(MoveGoal, 1.f);
	Widget->LookProgress = Looked / FMath::Max(LookGoal, 1.f);
	Widget->bLooking = bLooking;
	if (Story->IsBeatClockRunning())
	{
		const double B = Story->GetBeatPosition();
		Widget->BeatPulse = FMath::Exp(-static_cast<float>(B - FMath::FloorToDouble(B)) * 5.f);
	}
	else
	{
		Widget->BeatPulse = 0.f;
	}

	if (!bFinished && Widget->MoveProgress >= 1.f && Widget->LookProgress >= 1.f)
	{
		bFinished = true;
		DoneTime = 0.f;
		if (!DoneFlag.IsNone())
		{
			Story->SetFlag(DoneFlag);
		}
	}
	if (DoneTime >= 0.f)
	{
		DoneTime += DeltaSeconds;
	}
	// Shows while the player has control; slides out 1.4 s after both cards are done.
	const bool bWant = bControl && (DoneTime < 0.f || DoneTime < 1.4f);
	Widget->Show = FMath::FInterpTo(Widget->Show, bWant ? 1.f : 0.f, DeltaSeconds, 6.f);
	if (bFinished && DoneTime > 2.5f && Widget->Show < 0.02f)
	{
		Widget->RemoveFromParent();
		Widget = nullptr;
		SetActorTickEnabled(false);
	}
}
