#include "World/BBLevelDoor.h"

#include "Story/BBStorySubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "Animation/AnimationAsset.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

ABBLevelDoor::ABBLevelDoor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	Trigger->SetupAttachment(Root);
	Trigger->SetCollisionProfileName(TEXT("Trigger"));
	Trigger->SetGenerateOverlapEvents(true);

	Prompt = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Prompt"));
	Prompt->SetupAttachment(Root);
	Prompt->SetHorizontalAlignment(EHTA_Center);
	Prompt->SetVerticalAlignment(EVRTA_TextCenter);
	Prompt->SetWorldSize(40.f);
	Prompt->SetTextRenderColor(FColor(235, 235, 235));
	Prompt->SetHiddenInGame(true);
	Prompt->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ABBLevelDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Trigger->SetBoxExtent(TriggerExtent);
	Trigger->SetRelativeLocation(FVector(0.f, 0.f, TriggerExtent.Z));
	Prompt->SetText(PromptText);
	Prompt->SetRelativeLocation(PromptOffset);
	Prompt->SetRelativeRotation(FRotator(0.f, 180.f, 0.f));
}

void ABBLevelDoor::BeginPlay()
{
	Super::BeginPlay();
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ABBLevelDoor::OnTriggerBegin);
	Trigger->OnComponentEndOverlap.AddDynamic(this, &ABBLevelDoor::OnTriggerEnd);
}

void ABBLevelDoor::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	SetHUDPrompt(FString());
	Super::EndPlay(EndPlayReason);
}

void ABBLevelDoor::SetHUDPrompt(const FString& Text) const
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UBBStorySubsystem* Story = GI->GetSubsystem<UBBStorySubsystem>())
		{
			Story->SetExternalPrompt(Text);
		}
	}
}

APlayerController* ABBLevelDoor::GetLocalPlayerController() const
{
	return UGameplayStatics::GetPlayerController(this, 0);
}

void ABBLevelDoor::OnTriggerBegin(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	const APawn* Pawn = Cast<APawn>(OtherActor);
	if (!Pawn || !Pawn->IsPlayerControlled() || bTransitioning)
	{
		return;
	}
	bPlayerInside = true;
	if (!bRequireInteract)
	{
		StartTransition();
		return;
	}
	if (HUDPrompt.IsEmpty())
	{
		Prompt->SetHiddenInGame(false);
	}
	else
	{
		SetHUDPrompt(HUDPrompt);
	}
	if (APlayerController* PC = GetLocalPlayerController())
	{
		bKeyWasDown = PC->IsInputKeyDown(InteractKey);
		if (!bInputBound)
		{
			EnableInput(PC);
			if (InputComponent)
			{
				InputComponent->BindKey(InteractKey, IE_Pressed, this, &ABBLevelDoor::OnInteractPressed);
				bInputBound = true;
			}
		}
	}
	SetActorTickEnabled(true);
}

void ABBLevelDoor::OnInteractPressed()
{
	if (bPlayerInside && !bTransitioning)
	{
		StartTransition();
	}
}

void ABBLevelDoor::OnTriggerEnd(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32)
{
	const APawn* Pawn = Cast<APawn>(OtherActor);
	if (!Pawn || !Pawn->IsPlayerControlled())
	{
		return;
	}
	bPlayerInside = false;
	Prompt->SetHiddenInGame(true);
	if (!bTransitioning)
	{
		SetHUDPrompt(FString());
		SetActorTickEnabled(false);
	}
}

void ABBLevelDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	APlayerController* PC = GetLocalPlayerController();
	if (!PC)
	{
		return;
	}
	if (bTransitioning && bDoorSwing)
	{
		TickEnter(DeltaSeconds, PC);
		return;
	}
	if (bTransitioning)
	{
		// Old enter (no door mesh): turn to the door, walk into it, camera over the shoulder.
		EnterTime += DeltaSeconds;
		const float A = FMath::Clamp(EnterTime / FMath::Max(PushTime, 0.05f), 0.f, 1.f);
		const float Ease = 1.f - FMath::Square(1.f - A);
		if (APawn* Pawn = PC->GetPawn())
		{
			const FRotator Want = EnterDir.Rotation();
			Pawn->SetActorRotation(FMath::RInterpTo(Pawn->GetActorRotation(), FRotator(0.f, Want.Yaw, 0.f), DeltaSeconds, 10.f));
			PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(), FRotator(-6.f, Want.Yaw, 0.f), DeltaSeconds, 6.f));
			Pawn->AddMovementInput(EnterDir, 0.45f, true);
			if (USpringArmComponent* Arm = Pawn->FindComponentByClass<USpringArmComponent>())
			{
				Arm->TargetArmLength = FMath::Lerp(StartArmLength, FMath::Min(StartArmLength, PushArmLength), Ease);
			}
		}
		const float PushA = FMath::Clamp((EnterTime - PushTime * 0.4f) / FMath::Max(PushTime * 0.8f, 0.05f), 0.f, 1.f);
		if (PushA > 0.f && !bSoundPlayed)
		{
			bSoundPlayed = true;
			if (UseSound)
			{
				UGameplayStatics::PlaySound2D(this, UseSound, 0.9f);
			}
		}
		if (DoorMesh)
		{
			DoorMesh->SetActorLocation(DoorStart + EnterDir * PushDistance * (1.f - FMath::Square(1.f - PushA)));
		}
		if (!bFading && EnterTime >= PushTime)
		{
			BeginFade();
		}
		return;
	}
	if (PC->PlayerCameraManager && HUDPrompt.IsEmpty())
	{
		const FVector ToCamera = PC->PlayerCameraManager->GetCameraLocation() - Prompt->GetComponentLocation();
		Prompt->SetWorldRotation(FRotator(0.f, ToCamera.Rotation().Yaw, 0.f));
	}
	const bool bKeyDown = PC->IsInputKeyDown(InteractKey);
	const bool bPressedNow = (bKeyDown && !bKeyWasDown) || PC->WasInputKeyJustPressed(InteractKey);
	bKeyWasDown = bKeyDown;
	if (bPlayerInside && !bTransitioning && bPressedNow)
	{
		StartTransition();
	}
}

void ABBLevelDoor::StartTransition()
{
	if (bTransitioning || TargetLevel.IsNull())
	{
		return;
	}
	bTransitioning = true;
	EnterTime = 0.f;
	Prompt->SetHiddenInGame(true);
	SetHUDPrompt(FString());
	if (DoorMesh)
	{
		DoorStart = DoorMesh->GetActorLocation();
		DoorStartRot = DoorMesh->GetActorRotation();
	}
	bDoorSwing = false;
	EnterPhase = 0;
	PhaseTime = 0.f;
	if (APlayerController* PC = GetLocalPlayerController())
	{
		if (APawn* Pawn = PC->GetPawn())
		{
			Pawn->DisableInput(PC);
			const FVector Target = DoorMesh ? DoorMesh->GetActorLocation() : GetActorLocation();
			FVector Dir = Target - Pawn->GetActorLocation();
			Dir.Z = 0.f;
			EnterDir = Dir.IsNearlyZero() ? GetActorForwardVector() : Dir.GetSafeNormal();
			if (USpringArmComponent* Arm = Pawn->FindComponentByClass<USpringArmComponent>())
			{
				StartArmLength = Arm->TargetArmLength;
			}

			// Door geometry from the mesh bounds: thin horizontal axis = door normal, the other = width.
			// One leaf (DoorMesh) or two (DoorMesh + DoorMesh2); each leaf opens toward its outer edge.
			struct FLeafGeo { AActor* A; FVector Center; FVector Width; FVector Normal; float HalfW; };
			TArray<FLeafGeo> Geo;
			for (AActor* LeafActor : { DoorMesh.Get(), DoorMesh2.Get() })
			{
				UStaticMeshComponent* SM = LeafActor ? LeafActor->FindComponentByClass<UStaticMeshComponent>() : nullptr;
				if (!SM || !SM->GetStaticMesh())
				{
					continue;
				}
				const FBox LB = SM->GetStaticMesh()->GetBoundingBox();
				const FTransform T = SM->GetComponentTransform();
				const FVector Ext = LB.GetExtent() * T.GetScale3D().GetAbs();
				const FVector AxX = T.GetUnitAxis(EAxis::X).GetSafeNormal2D();
				const FVector AxY = T.GetUnitAxis(EAxis::Y).GetSafeNormal2D();
				const bool bThinX = Ext.X < Ext.Y;
				Geo.Add({ LeafActor, T.TransformPosition(LB.GetCenter()), bThinX ? AxY : AxX, bThinX ? AxX : AxY, static_cast<float>(bThinX ? Ext.Y : Ext.X) });
			}
			Leaves.Reset();
			if (Geo.Num() > 0)
			{
				DoorCenter = FVector::ZeroVector;
				for (const FLeafGeo& G : Geo)
				{
					DoorCenter += G.Center / Geo.Num();
				}
				FVector Normal = Geo[0].Normal;
				DoorWidthAxis = Geo[0].Width;
				FVector ToDoor = DoorCenter - Pawn->GetActorLocation();
				ToDoor.Z = 0.f;
				if (FVector::DotProduct(Normal, ToDoor) < 0.f)
				{
					Normal = -Normal;
				}
				EnterDir = Normal;
				ApproachPoint = DoorCenter - Normal * ApproachDistance;
				ApproachPoint.Z = Pawn->GetActorLocation().Z;
				for (const FLeafGeo& G : Geo)
				{
					// Outer side: away from the pair centre; a single leaf uses HingeSide.
					float Side = HingeSide >= 0.f ? 1.f : -1.f;
					if (Geo.Num() > 1)
					{
						Side = FVector::DotProduct(G.Center - DoorCenter, G.Width) >= 0.f ? 1.f : -1.f;
					}
					FDoorLeaf L;
					L.Actor = G.A;
					L.Start = G.A->GetActorLocation();
					L.StartRot = G.A->GetActorQuat();
					L.Hinge = G.Center + G.Width * G.HalfW * Side;
					L.OutDir = G.Width * Side;
					// Swing so the free edge moves away from Leon (along the normal).
					const FVector Free = (G.Center - G.Width * G.HalfW * Side) - L.Hinge;
					const FVector Turned = FRotator(0.f, 10.f, 0.f).RotateVector(Free);
					L.SwingSign = FVector::DotProduct(Turned - Free, Normal) > 0.f ? 1.f : -1.f;
					Leaves.Add(L);
					if (USceneComponent* LeafRoot = G.A->GetRootComponent())
					{
						LeafRoot->SetMobility(EComponentMobility::Movable);
					}
				}
				HingePoint = Leaves[0].Hinge;
				SwingSign = Leaves[0].SwingSign;
				bDoorSwing = true;
			}
		}
	}
	SetActorTickEnabled(true);
	if (PushTime <= 0.f)
	{
		BeginFade();
	}
}

void ABBLevelDoor::SwingDoor(float A)
{
	for (const FDoorLeaf& L : Leaves)
	{
		AActor* LeafActor = L.Actor.Get();
		if (!LeafActor)
		{
			continue;
		}
		if (bSlide)
		{
			LeafActor->SetActorLocation(L.Start + L.OutDir * SlideDistance * A);
			continue;
		}
		const FQuat R = FRotator(0.f, L.SwingSign * SwingAngle * A, 0.f).Quaternion();
		const FVector Rel = L.Start - L.Hinge;
		FVector NewLoc = L.Hinge + R.RotateVector(FVector(Rel.X, Rel.Y, 0.f));
		NewLoc.Z = L.Start.Z;
		LeafActor->SetActorLocationAndRotation(NewLoc, R * L.StartRot);
	}
}

static float BBDoorEase(float A, bool bSlide)
{
	A = FMath::Clamp(A, 0.f, 1.f);
	if (!bSlide)
	{
		// Swinging leaves (2026-12-05): a shove gives them speed at once, they slow down as they open,
		// swing a hair past the end and settle back - like a heavy hinged door pushed open.
		const float Out = 1.f - FMath::Pow(1.f - A, 2.4f);
		const float Settle = A > 0.75f ? FMath::Sin((A - 0.75f) / 0.25f * PI) * 0.035f : 0.f;
		return Out + Settle;
	}
	// Sliding leaves: shoved, roll fast, slow down on the rail and bump softly against the end stop.
	const float Out = 1.f - FMath::Pow(1.f - A, 3.f);
	const float Bump = A > 0.82f ? FMath::Sin((A - 0.82f) / 0.18f * PI) * 0.025f : 0.f;
	return Out + Bump;
}

void ABBLevelDoor::TickEnter(float DeltaSeconds, APlayerController* PC)
{
	EnterTime += DeltaSeconds;
	PhaseTime += DeltaSeconds;
	APawn* Pawn = PC->GetPawn();
	ACharacter* Character = Cast<ACharacter>(Pawn);
	if (!Pawn)
	{
		return;
	}
	const FRotator Face(0.f, EnterDir.Rotation().Yaw, 0.f);
	PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(), FRotator(-6.f, Face.Yaw, 0.f), DeltaSeconds, 4.f));
	USpringArmComponent* Arm = Pawn->FindComponentByClass<USpringArmComponent>();

	if (EnterPhase == 0)
	{
		// 1. Walk up to the door.
		FVector ToPoint = ApproachPoint - Pawn->GetActorLocation();
		ToPoint.Z = 0.f;
		const float Dist = ToPoint.Size();
		if (Dist > 10.f && PhaseTime < 3.f)
		{
			Pawn->AddMovementInput(ToPoint / Dist, Dist > 70.f ? 0.5f : 0.3f, true);
			if (Dist < 70.f)
			{
				Pawn->SetActorRotation(FMath::RInterpTo(Pawn->GetActorRotation(), Face, DeltaSeconds, 8.f));
			}
			return;
		}
		if (Character && Character->GetCharacterMovement())
		{
			Character->GetCharacterMovement()->StopMovementImmediately();
		}
		EnterPhase = 1;
		PhaseTime = 0.f;
		if (Character && Character->GetMesh() && PushAnim)
		{
			Character->GetMesh()->PlayAnimation(PushAnim, false);
		}
		return;
	}

	if (EnterPhase == 1)
	{
		// 2. Face the door and push it.
		Pawn->SetActorRotation(FMath::RInterpTo(Pawn->GetActorRotation(), Face, DeltaSeconds, 12.f));
		if (Arm)
		{
			Arm->TargetArmLength = FMath::FInterpTo(Arm->TargetArmLength, FMath::Min(StartArmLength, PushArmLength + 80.f), DeltaSeconds, 3.f);
		}
		if (PhaseTime >= PushContact)
		{
			if (!bSoundPlayed)
			{
				bSoundPlayed = true;
				if (UseSound)
				{
					UGameplayStatics::PlaySoundAtLocation(this, UseSound, DoorCenter, 1.f);
				}
				for (const FDoorLeaf& L : Leaves)
				{
					if (AActor* LeafActor = L.Actor.Get())
					{
						LeafActor->SetActorEnableCollision(false);
					}
				}
			}
			SwingDoor(BBDoorEase((PhaseTime - PushContact) / FMath::Max(OpenTime, 0.05f), bSlide));
		}
		if (PhaseTime >= PushContact + 0.38f)
		{
			if (Character && Character->GetMesh() && PushAnim)
			{
				Character->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
			}
			EnterPhase = 2;
			PhaseTime = 0.f;
		}
		return;
	}

	// 3. Walk through; the door finishes its swing; fade.
	SwingDoor(BBDoorEase((PhaseTime + 0.38f) / FMath::Max(OpenTime, 0.05f), bSlide));
	Pawn->SetActorRotation(FMath::RInterpTo(Pawn->GetActorRotation(), Face, DeltaSeconds, 12.f));
	Pawn->AddMovementInput(EnterDir, 0.45f, true);
	if (Arm)
	{
		Arm->TargetArmLength = FMath::FInterpTo(Arm->TargetArmLength, FMath::Min(StartArmLength, PushArmLength), DeltaSeconds, 3.f);
	}
	if (!bFading && PhaseTime >= FMath::Max(PushTime * 0.5f, 0.2f))
	{
		BeginFade();
	}
}

void ABBLevelDoor::BeginFade()
{
	bFading = true;
	if (APlayerController* PC = GetLocalPlayerController())
	{
		if (PC->PlayerCameraManager)
		{
			PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeTime, FLinearColor::Black, false, true);
		}
	}
	GetWorldTimerManager().SetTimer(TransitionTimer, this, &ABBLevelDoor::FinishTransition, FMath::Max(FadeTime, 0.01f) + 0.05f, false);
}

void ABBLevelDoor::FinishTransition()
{
	UGameplayStatics::OpenLevelBySoftObjectPtr(this, TargetLevel);
}
