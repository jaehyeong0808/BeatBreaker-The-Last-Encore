#include "World/BBAutoDoor.h"

#include "Animation/AnimationAsset.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

ABBAutoDoor::ABBAutoDoor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	LeftHinge = CreateDefaultSubobject<USceneComponent>(TEXT("LeftHinge"));
	LeftHinge->SetupAttachment(Root);
	RightHinge = CreateDefaultSubobject<USceneComponent>(TEXT("RightHinge"));
	RightHinge->SetupAttachment(Root);

	LeftLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeftLeaf"));
	LeftLeaf->SetupAttachment(LeftHinge);
	LeftLeaf->SetMobility(EComponentMobility::Movable);
	RightLeaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RightLeaf"));
	RightLeaf->SetupAttachment(RightHinge);
	RightLeaf->SetMobility(EComponentMobility::Movable);

	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	Trigger->SetupAttachment(Root);
	Trigger->SetCollisionProfileName(TEXT("Trigger"));
	Trigger->SetGenerateOverlapEvents(true);
}

void ABBAutoDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	const float Half = OpeningWidth * 0.5f;
	LeftHinge->SetRelativeLocation(FVector(0.f, -Half, 0.f));
	RightHinge->SetRelativeLocation(FVector(0.f, Half, 0.f));

	const float Scale = LeafMeshWidth > KINDA_SMALL_NUMBER ? Half / LeafMeshWidth : 1.f;
	LeftLeaf->SetStaticMesh(LeafMesh);
	RightLeaf->SetStaticMesh(LeafMesh);
	LeftLeaf->SetRelativeRotation(FRotator(0.f, 90.f, 0.f));
	RightLeaf->SetRelativeRotation(FRotator(0.f, -90.f, 0.f));
	LeftLeaf->SetRelativeScale3D(FVector(Scale, 1.f, 1.f));
	RightLeaf->SetRelativeScale3D(FVector(Scale, 1.f, 1.f));

	Trigger->SetBoxExtent(TriggerExtent);
	Trigger->SetRelativeLocation(FVector(0.f, 0.f, TriggerExtent.Z));

	ApplyAlpha();
}

void ABBAutoDoor::BeginPlay()
{
	Super::BeginPlay();
	Trigger->OnComponentBeginOverlap.AddDynamic(this, &ABBAutoDoor::OnTriggerBegin);
	Trigger->OnComponentEndOverlap.AddDynamic(this, &ABBAutoDoor::OnTriggerEnd);
}

bool ABBAutoDoor::IsPlayerPawn(const AActor* Actor) const
{
	const APawn* Pawn = Cast<APawn>(Actor);
	return Pawn && Pawn->IsPlayerControlled();
}

void ABBAutoDoor::OnTriggerBegin(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (!IsPlayerPawn(OtherActor) || TargetAlpha >= 1.f || PushClock >= 0.f)
	{
		return;
	}
	// Leaves swing away from the player (the side the player is on decides the direction).
	const float Side = FVector::DotProduct(OtherActor->GetActorLocation() - GetActorLocation(), GetActorForwardVector());
	SwingSign = Side <= 0.f ? 1.f : -1.f;

	ACharacter* Character = Cast<ACharacter>(OtherActor);
	if (bPushOpen && PushAnim && Character && Character->GetMesh())
	{
		PushClock = 0.f;
		bPushOpened = false;
		if (APlayerController* PC = Cast<APlayerController>(Character->GetController()))
		{
			Character->DisableInput(PC);
		}
		Character->GetMesh()->PlayAnimation(PushAnim, false);
		SetActorTickEnabled(true);
		return;
	}
	OpenDoor();
}

void ABBAutoDoor::OnTriggerEnd(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32)
{
	if (!bStayOpen && IsPlayerPawn(OtherActor) && PushClock < 0.f)
	{
		CloseDoor();
	}
}

void ABBAutoDoor::OpenDoor()
{
	if (TargetAlpha < 1.f && OpenSound)
	{
		UGameplayStatics::PlaySoundAtLocation(this, OpenSound, GetActorLocation());
	}
	TargetAlpha = 1.f;
	SetActorTickEnabled(true);
}

void ABBAutoDoor::CloseDoor()
{
	TargetAlpha = 0.f;
	SetActorTickEnabled(true);
}

void ABBAutoDoor::TickPush(float DeltaSeconds)
{
	PushClock += DeltaSeconds;
	ACharacter* Character = Cast<ACharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Character)
	{
		EndPush();
		return;
	}
	// Face the door (along the swing direction) and keep a slow step forward so the push reads as walking through.
	const FVector Through = GetActorForwardVector() * SwingSign;
	const FRotator Face(0.f, Through.Rotation().Yaw, 0.f);
	Character->SetActorRotation(FMath::RInterpTo(Character->GetActorRotation(), Face, DeltaSeconds, 12.f));
	if (PushClock > PushContact * 0.6f)
	{
		Character->AddMovementInput(Through, 0.25f, true);
	}
	if (!bPushOpened && PushClock >= PushContact)
	{
		bPushOpened = true;
		OpenSpeed = FMath::Max(OpenSpeed, 1.6f);   // the push throws the leaves open
		OpenDoor();
	}
	if (PushClock >= PushContact + 0.4f)
	{
		EndPush();
	}
}

void ABBAutoDoor::EndPush()
{
	PushClock = -1.f;
	ACharacter* Character = Cast<ACharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Character)
	{
		return;
	}
	if (Character->GetMesh())
	{
		Character->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	}
	if (APlayerController* PC = Cast<APlayerController>(Character->GetController()))
	{
		Character->EnableInput(PC);
	}
	if (!bPushOpened)
	{
		bPushOpened = true;
		OpenDoor();
	}
}

void ABBAutoDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (PushClock >= 0.f)
	{
		TickPush(DeltaSeconds);
	}
	Alpha = FMath::FInterpConstantTo(Alpha, TargetAlpha, DeltaSeconds, OpenSpeed);
	ApplyAlpha();
	if (FMath::IsNearlyEqual(Alpha, TargetAlpha) && PushClock < 0.f)
	{
		SetActorTickEnabled(false);
	}
}

void ABBAutoDoor::ApplyAlpha()
{
	const float Eased = FMath::InterpEaseInOut(0.f, 1.f, Alpha, 2.f);
	LeftHinge->SetRelativeRotation(FRotator(0.f, -OpenAngle * Eased * SwingSign, 0.f));
	RightHinge->SetRelativeRotation(FRotator(0.f, OpenAngle * Eased * SwingSign, 0.f));
}
