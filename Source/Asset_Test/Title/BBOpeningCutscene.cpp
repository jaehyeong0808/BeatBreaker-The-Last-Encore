#include "Title/BBOpeningCutscene.h"

#include "Title/BBPhoneScreenWidget.h"
#include "Animation/AnimSequence.h"
#include "Blueprint/WidgetTree.h"
#include "CineCameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/WidgetComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Styling/CoreStyle.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	float EaseInOut(float X)
	{
		X = FMath::Clamp(X, 0.f, 1.f);
		return 0.5f - 0.5f * FMath::Cos(X * PI);
	}

	float Smooth(float X)
	{
		X = FMath::Clamp(X, 0.f, 1.f);
		return X * X * (3.f - 2.f * X);
	}

	FSlateBrush RoundedBrush(const FLinearColor& Fill, const FLinearColor& Outline, float Radius, float Width)
	{
		FSlateBrush B;
		B.DrawAs = ESlateBrushDrawType::RoundedBox;
		B.TintColor = FSlateColor(Fill);
		B.OutlineSettings = FSlateBrushOutlineSettings(FVector4(Radius, Radius, Radius, Radius), FSlateColor(Outline), Width);
		return B;
	}

	const FLinearColor OCyan(0.25f, 0.75f, 1.f, 1.f);
	const FLinearColor OWhite(0.92f, 0.94f, 0.98f, 1.f);
}

// ------------------------------------------------------------------ overlay

TSharedRef<SWidget> UBBCutsceneOverlay::RebuildWidget()
{
	if (!WidgetTree)
	{
		WidgetTree = NewObject<UWidgetTree>(this, TEXT("WidgetTree"));
	}
	if (!WidgetTree->RootWidget)
	{
		UWidgetTree* Tr = WidgetTree;
		UCanvasPanel* Root = Tr->ConstructWidget<UCanvasPanel>();
		Tr->RootWidget = Root;
		auto MakeBar = [&](bool bTop) -> UBorder*
		{
			UBorder* B = Tr->ConstructWidget<UBorder>();
			B->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 1.f));
			UCanvasPanelSlot* S = Root->AddChildToCanvas(B);
			S->SetAnchors(bTop ? FAnchors(0.f, 0.f, 1.f, 0.f) : FAnchors(0.f, 1.f, 1.f, 1.f));
			S->SetOffsets(FMargin(0.f));
			return B;
		};
		BarTop = MakeBar(true);
		BarBottom = MakeBar(false);

		// subtitle (same look as the story HUD: dark panel, cyan accent, speaker above the line)
		LinePanel = Tr->ConstructWidget<UBorder>();
		LinePanel->SetBrushColor(FLinearColor(0.f, 0.f, 0.02f, 0.6f));
		LinePanel->SetPadding(FMargin(0.f));
		UHorizontalBox* Row = Tr->ConstructWidget<UHorizontalBox>();
		LinePanel->AddChild(Row);
		UBorder* Accent = Tr->ConstructWidget<UBorder>();
		Accent->SetBrushColor(OCyan);
		UHorizontalBoxSlot* AS = Row->AddChildToHorizontalBox(Accent);
		AS->SetVerticalAlignment(VAlign_Fill);
		UVerticalBox* Col = Tr->ConstructWidget<UVerticalBox>();
		UHorizontalBoxSlot* CS = Row->AddChildToHorizontalBox(Col);
		CS->SetPadding(FMargin(26.f, 14.f, 34.f, 16.f));
		SpeakerText = Tr->ConstructWidget<UTextBlock>();
		SpeakerText->SetFont(FCoreStyle::GetDefaultFontStyle("Bold", 20));
		SpeakerText->SetColorAndOpacity(FSlateColor(OCyan));
		SpeakerText->SetShadowOffset(FVector2D(1.f, 1.5f));
		SpeakerText->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.85f));
		Col->AddChildToVerticalBox(SpeakerText)->SetPadding(FMargin(0.f, 0.f, 0.f, 4.f));
		LineText = Tr->ConstructWidget<UTextBlock>();
		LineText->SetFont(FCoreStyle::GetDefaultFontStyle("Regular", 28));
		LineText->SetColorAndOpacity(FSlateColor(OWhite));
		LineText->SetShadowOffset(FVector2D(1.f, 1.5f));
		LineText->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.85f));
		Col->AddChildToVerticalBox(LineText);
		UCanvasPanelSlot* LS = Root->AddChildToCanvas(LinePanel);
		LS->SetAnchors(FAnchors(0.5f, 1.f));
		LS->SetAlignment(FVector2D(0.5f, 1.f));
		LS->SetPosition(FVector2D(0.f, -150.f));
		LS->SetAutoSize(true);
		if (UBorder* Pad = Cast<UBorder>(Accent))
		{
			Pad->SetPadding(FMargin(2.f, 0.f));
		}

		LinePanel->SetRenderOpacity(0.f);
	}
	return Super::RebuildWidget();
}

void UBBCutsceneOverlay::SetBars(float Alpha)
{
	const float H = 0.11f * Smooth(Alpha);
	if (BarTop)
	{
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(BarTop->Slot)) { S->SetAnchors(FAnchors(0.f, 0.f, 1.f, H)); S->SetOffsets(FMargin(0.f)); }
	}
	if (BarBottom)
	{
		if (UCanvasPanelSlot* S = Cast<UCanvasPanelSlot>(BarBottom->Slot)) { S->SetAnchors(FAnchors(0.f, 1.f - H, 1.f, 1.f)); S->SetOffsets(FMargin(0.f)); }
	}
}

void UBBCutsceneOverlay::ShowLine(const FString& Speaker, const FString& Text)
{
	if (SpeakerText) { SpeakerText->SetText(FText::FromString(Speaker)); }
	if (LineText) { LineText->SetText(FText::FromString(Text)); }
	LineTarget = 1.f;
}

void UBBCutsceneOverlay::HideLine()
{
	LineTarget = 0.f;
}

void UBBCutsceneOverlay::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);
	Time += InDeltaTime;
	LineAlpha = FMath::FInterpConstantTo(LineAlpha, LineTarget, InDeltaTime, 5.f);
	if (LinePanel)
	{
		LinePanel->SetRenderOpacity(Smooth(LineAlpha));
		LinePanel->SetRenderTranslation(FVector2D(0.f, (1.f - Smooth(LineAlpha)) * 10.f));
	}
}

// ------------------------------------------------------------------ cutscene

ABBOpeningCutscene::ABBOpeningCutscene()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;   // after the character's bones moved: the camera follows the phone without lag

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Camera = CreateDefaultSubobject<UCineCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Root);

	Phone = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Phone"));
	Phone->SetupAttachment(Root);
	Phone->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Phone->SetGenerateOverlapEvents(false);
	Phone->SetHiddenInGame(true);
	Phone->SetMobility(EComponentMobility::Movable);

	Screen = CreateDefaultSubobject<UWidgetComponent>(TEXT("Screen"));
	Screen->SetupAttachment(Phone);
	Screen->SetWidgetSpace(EWidgetSpace::World);
	Screen->SetDrawSize(FVector2D(640.f, 1110.f));
	Screen->SetPivot(FVector2D(0.5f, 0.5f));
	Screen->SetWidgetClass(UBBPhoneScreenWidget::StaticClass());
	Screen->SetBlendMode(EWidgetBlendMode::Opaque);
	Screen->SetTwoSided(false);
	Screen->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Screen->SetGenerateOverlapEvents(false);
	Screen->SetHiddenInGame(true);
	Screen->SetDrawAtDesiredSize(false);
	Screen->SetTickWhenOffscreen(true);

	ScreenGlow = CreateDefaultSubobject<UPointLightComponent>(TEXT("ScreenGlow"));
	ScreenGlow->SetupAttachment(Phone);
	ScreenGlow->SetIntensityUnits(ELightUnits::Candelas);
	ScreenGlow->SetIntensity(0.f);
	ScreenGlow->SetAttenuationRadius(110.f);
	ScreenGlow->SetSourceRadius(3.f);
	ScreenGlow->SetLightColor(FLinearColor(0.70f, 0.74f, 1.f));
	ScreenGlow->SetCastShadows(false);
	ScreenGlow->SetVisibility(false);

	static ConstructorHelpers::FObjectFinder<UAnimSequence> AnimF(TEXT("/Game/BeatBreaker/Cutscene/Opening/A_Rion_Opening.A_Rion_Opening"));
	if (AnimF.Succeeded()) { RionAnim = AnimF.Object; }
	static ConstructorHelpers::FObjectFinder<UStaticMesh> PhoneF(TEXT("/Game/BeatBreaker/Cutscene/Opening/SM_BB_Phone.SM_BB_Phone"));
	if (PhoneF.Succeeded()) { PhoneMesh = PhoneF.Object; Phone->SetStaticMesh(PhoneMesh); }
	static ConstructorHelpers::FObjectFinder<USoundBase> AttF(TEXT("/Game/BeatBreaker/Prologue/Audio/S_LastEncore_Test.S_LastEncore_Test"));
	if (AttF.Succeeded()) { AttachmentSound = AttF.Object; }
	static ConstructorHelpers::FObjectFinder<USoundBase> TapF(TEXT("/Game/BeatBreaker/Prologue/Audio/S_FileClick.S_FileClick"));
	if (TapF.Succeeded()) { TapSound = TapF.Object; }
	static ConstructorHelpers::FObjectFinder<USkeletalMesh> FaceF(TEXT("/Game/BeatBreaker/Cutscene/Opening/Face/leon_face.leon_face"));
	if (FaceF.Succeeded()) { FaceMesh = FaceF.Object; }
	static ConstructorHelpers::FObjectFinder<USoundBase> ConF(TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_UIConfirm.SW_BB_UIConfirm"));
	if (ConF.Succeeded()) { ConfirmSound = ConF.Object; }

	PhoneOffset = FTransform(FRotator(0.f, -111.161f, 180.f), FVector(1.6034f, -9.5543f, -2.8135f));
	// phone in the designed grip (Tools/ZoneA/opening_grip: back on the fingers, thumb along the left edge) - matches A_Rion_Opening

	// shots (player frame: x forward to the venue, y right, z up from the capsule centre)
	{
		FBBCutShot S1;   // 01 알림과 리온: three-quarter front, slow push in
		S1.From = FVector(230.f, 140.f, 36.f); S1.To = FVector(178.f, 106.f, 45.f);
		S1.LookBone = TEXT("Head"); S1.LookOffset = FVector(0.f, 0.f, -17.f);
		S1.FOVFrom = 40.f; S1.FOVTo = 37.f; S1.Aperture = 2.2f; S1.MoveTime = 4.6f;
		FBBCutShot S2;   // 02 이브의 메시지: over the phone
		S2.bPhone = true; S2.PhoneDistanceFrom = 33.f; S2.PhoneDistanceTo = 27.f;
		S2.FOVFrom = 44.f; S2.FOVTo = 42.f; S2.Aperture = 2.8f; S2.MoveTime = 6.4f;
		FBBCutShot S3;   // 03 잡음과 리온의 반응: close-up, front right
		S3.From = FVector(108.f, 50.f, 50.f); S3.To = FVector(92.f, 44.f, 53.f);   // below eye level: his face stays readable when he looks down at the phone
		S3.LookBone = TEXT("Head"); S3.LookOffset = FVector(4.f, 0.f, 2.f);
		S3.FOVFrom = 30.f; S3.FOVTo = 27.f; S3.Aperture = 1.8f; S3.MoveTime = 4.2f;
		FBBCutShot S4;   // 04 메시지 확인: over the phone again (waits here)
		S4.bPhone = true; S4.PhoneDistanceFrom = 38.f; S4.PhoneDistanceTo = 36.f;   // far enough to show the [F 확인] button
		S4.FOVFrom = 42.f; S4.FOVTo = 42.f; S4.Aperture = 2.8f; S4.MoveTime = 6.f;
		FBBCutShot S5;   // 05-07 휴대폰을 내림 · 리온의 시점: behind the right shoulder, toward the venue
		S5.From = FVector(-95.f, 52.f, 70.f); S5.To = FVector(-185.f, 38.f, 60.f);
		S5.LookAt = FVector(1600.f, -60.f, 120.f);
		S5.FOVFrom = 50.f; S5.FOVTo = 64.f; S5.Aperture = 8.f; S5.MoveTime = 3.2f;
		Shots = { S1, S2, S3, S4, S5 };
		ShotStarts = { 0.f, 4.2f, 11.0f, 14.3f };   // shot 3 cuts to his face as the file breaks into noise (attachment 5.0 s = 11.0)
	}
}

FTransform ABBOpeningCutscene::PlayerFrame() const
{
	if (!Rion)
	{
		return GetActorTransform();
	}
	return FTransform(FRotator(0.f, Rion->GetActorRotation().Yaw, 0.f), Rion->GetActorLocation());
}

FString ABBOpeningCutscene::GetStateName() const
{
	if (bFinished) { return TEXT("Finished"); }
	if (!bRunning) { return TEXT("Idle"); }
	if (Shot5At >= 0.f) { return bBlending ? TEXT("BlendToPlay") : TEXT("Lower"); }
	if (ConfirmAt >= 0.f) { return TEXT("Confirmed"); }
	if (T >= ShotStarts.Last() + 0.5f) { return TEXT("WaitConfirm"); }
	return FString::Printf(TEXT("Shot%d"), ShotIndex + 1);
}

void ABBOpeningCutscene::Play()
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	Rion = PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr;
	if (!PC || !Rion || !RionAnim || Shots.Num() < 5)
	{
		bFinished = true;
		if (OnFinished) { OnFinished(); }
		return;
	}
	USkeletalMeshComponent* Mesh = Rion->GetMesh();
	if (FaceMesh && Mesh->GetSkeletalMeshAsset() != FaceMesh)
	{
		GameMesh = Mesh->GetSkeletalMeshAsset();
		// the pawn overrides its material (MI_Leon); the face copy needs its own (sharper eyes, inside of the mouth)
		GameMaterials = Mesh->OverrideMaterials;
		Mesh->EmptyOverrideMaterials();
		Mesh->SetSkeletalMeshAsset(FaceMesh);
		// focus point: between the eyes, in the head bone's frame (ref pose)
		const FReferenceSkeleton& RS = FaceMesh->GetRefSkeleton();
		const int32 HeadIdx = RS.FindBoneIndex(TEXT("Head"));
		if (HeadIdx != INDEX_NONE)
		{
			FTransform HeadRef = FTransform::Identity;
			for (int32 B = HeadIdx; B != INDEX_NONE; B = RS.GetParentIndex(B))
			{
				HeadRef = HeadRef * RS.GetRefBonePose()[B];
			}
			EyesInHead = HeadRef.InverseTransformPosition(EyesInMesh);
		}
	}
	Mesh->PlayAnimation(RionAnim, false);
	Mesh->SetPosition(0.f, false);
	AnimT = 0.f;

	Phone->AttachToComponent(Mesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, PhoneSocket);
	Phone->SetRelativeTransform(PhoneOffset);
	Phone->SetHiddenInGame(false);
	// widget plane faces +X with +Z up: +X = screen normal (phone +Z), +Z = top of the phone
	const FVector Top = bScreenTopIsMinusY ? FVector(0.f, -1.f, 0.f) : FVector(0.f, 1.f, 0.f);
	Screen->SetRelativeLocationAndRotation(ScreenCenter + FVector(0.f, 0.f, 0.04f), FRotationMatrix::MakeFromXZ(FVector(0.f, 0.f, 1.f), Top).Rotator());
	Screen->SetRelativeScale3D(FVector(0.01f));
	Screen->SetHiddenInGame(false);
	Screen->InitWidget();
	if (UBBPhoneScreenWidget* UI = Cast<UBBPhoneScreenWidget>(Screen->GetUserWidgetObject()))
	{
		UI->SetScreen(EBBPhoneScreen::Off);
		UI->SetBrightness(ScreenBrightness);
	}
	ScreenGlow->SetRelativeLocation(ScreenCenter + FVector(0.f, 0.f, 24.f));   // out at face distance: closer it burns the fingers white
	ScreenGlow->SetVisibility(true);
	ScreenGlow->SetIntensity(0.f);

	Camera->PostProcessSettings.bOverride_AutoExposureBias = true;
	Camera->PostProcessSettings.AutoExposureBias = ExposureBias;
	Camera->FocusSettings.FocusMethod = ECameraFocusMethod::Manual;

	PC->SetInputMode(FInputModeGameOnly());
	PC->bShowMouseCursor = false;
	Overlay = CreateWidget<UBBCutsceneOverlay>(PC, UBBCutsceneOverlay::StaticClass());
	if (Overlay)
	{
		Overlay->AddToViewport(45);
		Overlay->SetBars(1.f);
	}

	T = 0.f;
	Step = 0;
	ShotIndex = -1;
	ConfirmAt = Shot5At = -1.f;
	bConfirmed = bBlending = bAnimRestored = bFinished = false;
	bLineShown = false;
	bPhoneDown = false;
	bRunning = true;
	SetShot(0);
	PC->SetViewTarget(this);
	if (PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.8f, FLinearColor::Black, false, false);
	}
	SetActorTickEnabled(true);
}

void ABBOpeningCutscene::SetShot(int32 Index)
{
	ShotIndex = FMath::Clamp(Index, 0, Shots.Num() - 1);
	ShotTime = 0.f;
	UpdateCamera(0.f, true);
}

void ABBOpeningCutscene::UpdateCamera(float DeltaSeconds, bool bSnap)
{
	if (!Shots.IsValidIndex(ShotIndex) || !Rion)
	{
		return;
	}
	const FBBCutShot& S = Shots[ShotIndex];
	const float A = EaseInOut(ShotTime / FMath::Max(S.MoveTime, 0.1f));
	const FTransform Frame = PlayerFrame();
	FVector WantLoc;
	FVector WantLook;
	FVector Up = FVector::UpVector;
	if (S.bPhone)
	{
		const FVector P = Screen->GetComponentLocation();
		const FVector N = Screen->GetForwardVector();
		const FVector U = Screen->GetUpVector();
		const float D = FMath::Lerp(S.PhoneDistanceFrom, S.PhoneDistanceTo, A);
		WantLoc = P + N * D + U * (D * 0.10f);
		WantLook = P + U * 0.6f;
		Up = U;
	}
	else
	{
		WantLoc = Frame.TransformPosition(FMath::Lerp(S.From, S.To, A));
		WantLook = S.LookBone != NAME_None
			? Rion->GetMesh()->GetSocketLocation(S.LookBone) + Frame.TransformVector(S.LookOffset)
			: Frame.TransformPosition(S.LookAt);
	}
	// handheld: very small, slow, never mechanical
	const float Hand = S.bPhone ? 0.25f : 0.55f;
	const FVector Sway = Frame.TransformVector(FVector(0.f,
		Hand * (0.7f * FMath::Sin(T * 0.83f + 1.1f) + 0.3f * FMath::Sin(T * 2.1f)),
		Hand * (0.7f * FMath::Sin(T * 1.13f) + 0.3f * FMath::Sin(T * 2.7f + 0.4f))));
	WantLoc += Sway;

	if (bSnap)
	{
		CamLoc = WantLoc;
		FocusPoint = WantLook;
	}
	else
	{
		const float K = S.bPhone ? 7.f : 10.f;
		CamLoc = FMath::Lerp(CamLoc, WantLoc, 1.f - FMath::Exp(-DeltaSeconds * K));
		FocusPoint = FMath::Lerp(FocusPoint, WantLook, 1.f - FMath::Exp(-DeltaSeconds * (S.bPhone ? 9.f : 5.f)));
	}
	const FVector Dir = (FocusPoint - CamLoc).GetSafeNormal();
	const FQuat WantRot = S.bPhone ? FRotationMatrix::MakeFromXZ(Dir, Up).ToQuat() : Dir.Rotation().Quaternion();
	CamRot = bSnap ? WantRot : FQuat::Slerp(CamRot, WantRot, 1.f - FMath::Exp(-DeltaSeconds * 12.f));
	Camera->SetWorldLocationAndRotation(CamLoc, CamRot);

	const float FOV = FMath::Lerp(S.FOVFrom, S.FOVTo, A);
	const float Sensor = Camera->Filmback.SensorWidth;
	Camera->SetCurrentFocalLength((Sensor * 0.5f) / FMath::Tan(FMath::DegreesToRadians(FOV * 0.5f)));
	Camera->CurrentAperture = S.Aperture;
	// focus on the eyes themselves (not the smoothed aim point: at f/1.8 a few cm off and the eyes go soft when the
	// head tilts back or drops to the phone)
	FVector FocusAt = FocusPoint;
	if (!S.bPhone && S.LookBone == TEXT("Head") && GameMesh)
	{
		FocusAt = Rion->GetMesh()->GetSocketTransform(TEXT("Head")).TransformPosition(EyesInHead);
	}
	Camera->FocusSettings.ManualFocusDistance = FMath::Max(10.f, FVector::Dist(CamLoc, FocusAt));
}

void ABBOpeningCutscene::Confirm()
{
	if (!bRunning || ConfirmAt >= 0.f)
	{
		return;
	}
	UBBPhoneScreenWidget* UI = Cast<UBBPhoneScreenWidget>(Screen->GetUserWidgetObject());
	if (!UI || UI->GetScreen() != EBBPhoneScreen::Confirm)
	{
		return;
	}
	ConfirmAt = T;
	bConfirmed = true;
	UI->PressConfirm();
	if (ConfirmSound)
	{
		UGameplayStatics::PlaySound2D(this, ConfirmSound, 0.7f);
	}
}

void ABBOpeningCutscene::StopSounds()
{
	if (Attachment)
	{
		Attachment->Stop();
		Attachment = nullptr;
	}
}

void ABBOpeningCutscene::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!bRunning || !Rion)
	{
		return;
	}
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	T += DeltaSeconds;
	ShotTime += DeltaSeconds;
	UBBPhoneScreenWidget* UI = Cast<UBBPhoneScreenWidget>(Screen->GetUserWidgetObject());
	USkeletalMeshComponent* Mesh = Rion->GetMesh();

	// ---- Rion's body (the hold section loops until 확인)
	if (!bAnimRestored)
	{
		AnimT += DeltaSeconds;
		if (Shot5At < 0.f && AnimT >= LowerStart)
		{
			AnimT -= (LowerStart - HoldStart);
		}
		const float Len = RionAnim->GetPlayLength();
		if (AnimT >= Len - 0.01f)
		{
			// last frame = the idle's first frame: back to the walk / idle anim blueprint without a pop
			bAnimRestored = true;
			RestoreGameMesh();
			Mesh->SetAnimationMode(EAnimationMode::AnimationBlueprint);
		}
		else
		{
			Mesh->SetPosition(AnimT, false);
		}
	}

	UpdateFace(Mesh);

	// ---- timed events
	auto Once = [&](int32 Id, float At) -> bool
	{
		if (Step == Id && T >= At) { ++Step; return true; }
		return false;
	};
	if (Once(0, 0.85f) && UI) { UI->SetScreen(EBBPhoneScreen::Notify); }
	if (Once(1, 3.3f) && UI) { UI->SetScreen(EBBPhoneScreen::Message); }
	if (Once(2, ShotStarts[1])) { SetShot(1); }
	if (Once(3, 5.53f))   // the thumb touches the play button (A_Rion_Opening, opening_anim TAP)
	{
		if (UI) { UI->TapAttachment(); }
		if (TapSound) { UGameplayStatics::PlaySound2D(this, TapSound, 0.6f); }
	}
	if (Once(4, 6.0f))
	{
		if (UI) { UI->SetScreen(EBBPhoneScreen::Playing); }
		if (AttachmentSound) { Attachment = UGameplayStatics::SpawnSound2D(this, AttachmentSound, 0.9f); }
	}
	if (Once(5, ShotStarts[2])) { SetShot(2); }
	if (Once(6, 11.55f) && Overlay) { Overlay->ShowLine(TEXT("리온"), RionLine); }
	if (Once(7, 6.0f + AttachmentLength) && UI) { UI->SetScreen(EBBPhoneScreen::Confirm); }
	if (Once(8, 14.1f) && Overlay) { Overlay->HideLine(); }
	if (Once(9, ShotStarts[3])) { SetShot(3); }

	// attachment playback (its last 2.2 s are noise in the sound file itself; the screen just plays to the end)
	if (UI && UI->GetScreen() == EBBPhoneScreen::Playing)
	{
		UI->SetPlayback((T - 6.0f) / AttachmentLength);
	}

	// screen glow on Rion's face (follows the screen brightness)
	{
		float Glow = 0.f;
		if (UI && UI->GetScreen() != EBBPhoneScreen::Off)
		{
			Glow = Smooth((T - 0.85f) / 0.4f);
			if (UI->GetScreen() == EBBPhoneScreen::Done)
			{
				Glow *= 1.f - Smooth((T - ConfirmAt - 0.5f) / 0.7f);
			}
		}
		ScreenGlow->SetIntensity(ScreenLight * Glow);
	}

	// ---- 확인
	if (PC && ConfirmAt < 0.f)
	{
		if (PC->WasInputKeyJustPressed(EKeys::F) || PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar)
			|| PC->WasInputKeyJustPressed(EKeys::E) || PC->WasInputKeyJustPressed(EKeys::LeftMouseButton) || PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom))
		{
			Confirm();
		}
	}
	if (ConfirmAt >= 0.f && Shot5At < 0.f && T >= ConfirmAt + 0.45f)
	{
		Shot5At = T;
		AnimT = LowerStart;
		SetShot(4);
		if (UI) { UI->SetScreen(EBBPhoneScreen::Done); }
		if (Overlay) { Overlay->HideLine(); }
	}

	// ---- shot 5: phone down, bars away, blend into the play camera
	if (Shot5At >= 0.f)
	{
		const float S = T - Shot5At;
		if (S >= 1.3f && !bPhoneDown)
		{
			bPhoneDown = true;
			Phone->SetHiddenInGame(true, true);
			ScreenGlow->SetVisibility(false);
		}
		if (Overlay)
		{
			Overlay->SetBars(1.f - Smooth((S - BlendToPlayAt + 0.3f) / 1.2f));
		}
		if (!bBlending && S >= BlendToPlayAt && PC)
		{
			bBlending = true;
			PC->SetControlRotation(FRotator(-4.f, Rion->GetActorRotation().Yaw, 0.f));
			PC->SetViewTargetWithBlend(Rion, BlendToPlayTime, EViewTargetBlendFunction::VTBlend_EaseInOut, 2.2f, false);
		}
		if (bBlending && S >= BlendToPlayAt + BlendToPlayTime + 0.05f && bAnimRestored)
		{
			Finish();
			return;
		}
	}
	else if (Overlay)
	{
		Overlay->SetBars(1.f);
	}

	UpdateCamera(DeltaSeconds, false);
}

void ABBOpeningCutscene::Finish()
{
	bRunning = false;
	bFinished = true;
	SetActorTickEnabled(false);
	StopSounds();
	Phone->SetHiddenInGame(true, true);
	ScreenGlow->SetVisibility(false);
	if (Rion && !bAnimRestored)
	{
		bAnimRestored = true;
		RestoreGameMesh();
		Rion->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	}
	RestoreGameMesh();
	if (Overlay)
	{
		Overlay->RemoveFromParent();
		Overlay = nullptr;
	}
	if (OnFinished)
	{
		OnFinished();
	}
}

void ABBOpeningCutscene::Abort()
{
	if (!bRunning)
	{
		return;
	}
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (PC && Rion)
	{
		PC->SetViewTarget(Rion);
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StopCameraFade();
		}
	}
	OnFinished = nullptr;
	Finish();
}

// ---- Rion's face (Tools/Characters/bl_face morph targets). Story beat: Eve - missing since the accident three
// years ago, believed dead - has sent a message and her unfinished song. Shot 1: her name makes his brows rise a
// little (puzzled). Shot 3, as the song breaks into noise: shock - brows and eyes snap open, lips part on a sharp
// breath, frozen; then the line is half-whispered ("이브… 이브가… 살아 있었어?!", lips close on the ㅂ) and the
// brows go highest on "?!". He stays stunned (brows / eyes still up, lips apart) until 확인, then it eases off.
namespace
{
	struct FFaceKey { float T; float V; };
	const FFaceKey BrowKeys[] = { {1.6f, 0.f}, {2.6f, 0.35f}, {4.2f, 0.3f}, {10.9f, 0.12f}, {11.1f, 1.f}, {11.55f, 0.95f},
		{12.3f, 0.8f}, {12.9f, 0.9f}, {13.1f, 1.2f}, {13.8f, 1.1f}, {14.5f, 0.75f} };
	const FFaceKey EyeKeys[] = { {1.6f, 0.f}, {2.6f, 0.2f}, {4.2f, 0.2f}, {10.9f, 0.1f}, {11.1f, 1.f}, {11.6f, 0.95f},
		{12.3f, 0.85f}, {13.05f, 1.f}, {13.15f, 1.2f}, {13.8f, 1.f}, {14.6f, 0.6f} };
	const FFaceKey JawKeys[] = { {10.95f, 0.f}, {11.08f, 0.95f}, {11.5f, 0.8f},           // gasp: jaw drops, held
		{11.62f, 0.5f}, {11.72f, 0.55f}, {11.8f, 0.08f}, {11.95f, 0.45f},                   // 이브…
		{12.3f, 0.4f}, {12.42f, 0.5f}, {12.52f, 0.06f}, {12.66f, 0.9f}, {12.9f, 0.55f},    // 이브가…
		{13.1f, 0.8f}, {13.24f, 0.9f}, {13.38f, 0.4f}, {13.52f, 0.75f}, {13.66f, 1.f},     // 살아 있었어
		{13.95f, 0.85f}, {14.4f, 0.45f} };                                                  // ?! -> stunned, mouth left open
	template <int32 N>
	float EvalFace(const FFaceKey (&K)[N], float X)
	{
		if (X <= K[0].T) { return K[0].V; }
		for (int32 i = 1; i < N; ++i)
		{
			if (X <= K[i].T)
			{
				const float A = (X - K[i - 1].T) / FMath::Max(K[i].T - K[i - 1].T, 1e-3f);
				return FMath::Lerp(K[i - 1].V, K[i].V, A * A * (3.f - 2.f * A));
			}
		}
		return K[N - 1].V;
	}
}

void ABBOpeningCutscene::UpdateFace(USkeletalMeshComponent* Mesh)
{
	if (!GameMesh || !Mesh)
	{
		return;
	}
	float W = FaceStrength;
	if (ConfirmAt >= 0.f)
	{
		W *= 1.f - Smooth((T - ConfirmAt - 0.6f) / 1.0f);
	}
	Mesh->SetMorphTarget(TEXT("BB_BrowsUp"), W * EvalFace(BrowKeys, T));
	Mesh->SetMorphTarget(TEXT("BB_EyesWide"), W * EvalFace(EyeKeys, T));
	const float Jaw = W * EvalFace(JawKeys, T);
	Mesh->SetMorphTarget(TEXT("BB_JawOpen"), Jaw);
	// the face material (MI_LeonFace) darkens the stretched lip strip into the inside of the mouth by this amount
	Mesh->SetCustomPrimitiveDataFloat(0, FMath::Clamp(Jaw * 2.5f, 0.f, 1.f));
}

void ABBOpeningCutscene::RestoreGameMesh()
{
	if (Rion && GameMesh)
	{
		USkeletalMeshComponent* Mesh = Rion->GetMesh();
		Mesh->ClearMorphTargets();
		Mesh->SetCustomPrimitiveDataFloat(0, 0.f);
		Mesh->SetSkeletalMeshAsset(GameMesh);
		for (int32 i = 0; i < GameMaterials.Num(); ++i)
		{
			if (GameMaterials[i]) { Mesh->SetMaterial(i, GameMaterials[i]); }
		}
		GameMaterials.Reset();
	}
	GameMesh = nullptr;
}

void ABBOpeningCutscene::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	StopSounds();
	RestoreGameMesh();
	if (Overlay)
	{
		Overlay->RemoveFromParent();
		Overlay = nullptr;
	}
	Super::EndPlay(EndPlayReason);
}
