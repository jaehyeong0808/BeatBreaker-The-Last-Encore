#include "Story/BBStoryGate.h"

#include "Story/BBStorySubsystem.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

ABBStoryGate::ABBStoryGate()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Blocker = CreateDefaultSubobject<UBoxComponent>(TEXT("Blocker"));
	Blocker->SetupAttachment(Root);
	Blocker->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Blocker->ShapeColor = FColor(255, 60, 60);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> ShapeMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	Panel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Panel"));
	Panel->SetupAttachment(Root);
	Panel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	StatusLight = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("StatusLight"));
	StatusLight->SetupAttachment(Panel);
	StatusLight->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	StatusLight->SetCastShadow(false);
	Panel2 = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Panel2"));
	Panel2->SetupAttachment(Root);
	Panel2->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Panel2->SetVisibility(false);
	if (CubeMesh.Succeeded())
	{
		Panel->SetStaticMesh(CubeMesh.Object);
		Panel2->SetStaticMesh(CubeMesh.Object);
		StatusLight->SetStaticMesh(CubeMesh.Object);
	}
	if (ShapeMaterial.Succeeded())
	{
		Panel->SetMaterial(0, ShapeMaterial.Object);
		Panel2->SetMaterial(0, ShapeMaterial.Object);
		StatusLight->SetMaterial(0, ShapeMaterial.Object);
	}
}

void ABBStoryGate::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Blocker->SetBoxExtent(Extent);
	Blocker->SetRelativeLocation(FVector(0.f, 0.f, Extent.Z));
	const bool bPair = bSlide && bSlidePair;
	// A sliding pair: each leaf is half the opening wide, with a 1 cm seam in the middle.
	const FVector LeafScale = bPair ? FVector(Extent.X * 2.f, Extent.Y - 0.5f, Extent.Z * 2.f) / 100.f : Extent * 2.f / 100.f;
	Panel->SetRelativeScale3D(LeafScale);
	Panel2->SetRelativeScale3D(LeafScale);
	Panel->SetVisibility(bShowPanel);
	// The status strip sits just in front of the panel at eye height. Location is in the unscaled cube space (cube = 100 units).
	StatusLight->SetRelativeLocation(FVector(-52.f, 0.f, 5.f)); // on the -X face: the side the player approaches from
	StatusLight->SetRelativeScale3D(FVector(0.02f, 0.75f, 0.045f));
	StatusLight->SetVisibility(bShowPanel && bShowStatusLight);
	ApplyAlpha();
}

void ABBStoryGate::BeginPlay()
{
	Super::BeginPlay();

	PanelMID = Panel->CreateDynamicMaterialInstance(0);
	if (PanelMID)
	{
		PanelMID->SetVectorParameterValue(TEXT("Color"), PanelColor);
	}
	Panel2MID = Panel2->CreateDynamicMaterialInstance(0);
	if (Panel2MID)
	{
		Panel2MID->SetVectorParameterValue(TEXT("Color"), PanelColor);
	}
	LightMID = StatusLight->CreateDynamicMaterialInstance(0);
	if (!UnlockSound)
	{
		UnlockSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_DoorUnlock.SW_BB_DoorUnlock"));
	}
	if (!MoveSound)
	{
		MoveSound = LoadObject<USoundBase>(nullptr, TEXT("/Game/BeatBreaker/Audio/Sfx/SW_BB_ShutterMove.SW_BB_ShutterMove"));
	}

	if (UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr)
	{
		Story->OnFlagChanged.AddUObject(this, &ABBStoryGate::OnStoryFlagChanged);
	}
	bTargetOpen = ComputeOpen();
	Alpha = bTargetOpen ? 1.f : 0.f;
	ApplyAlpha();
	UpdateStatusColor();
}

void ABBStoryGate::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr)
	{
		Story->OnFlagChanged.RemoveAll(this);
	}
	Super::EndPlay(EndPlayReason);
}

bool ABBStoryGate::ComputeOpen() const
{
	const UBBStorySubsystem* Story = GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
	if (!Story)
	{
		return bStartsOpen;
	}
	if (!OpenFlag.IsNone() && Story->HasFlag(OpenFlag))
	{
		return true;
	}
	if (!CloseFlag.IsNone() && Story->HasFlag(CloseFlag))
	{
		return false;
	}
	return bStartsOpen;
}

void ABBStoryGate::OnStoryFlagChanged(FName)
{
	const bool bNewOpen = ComputeOpen();
	if (bNewOpen == bTargetOpen)
	{
		return;
	}
	bTargetOpen = bNewOpen;
	if (!bTargetOpen)
	{
		// Closing: block right away.
		Blocker->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	}
	UpdateStatusColor();
	SetActorTickEnabled(true);
	// (2026-12-11) The unlock was silent: a lock clunk the player hears wherever they are, and the panel moving.
	if (bTargetOpen && UnlockSound)
	{
		UGameplayStatics::PlaySound2D(this, UnlockSound, SoundVolume);
	}
	if (MoveSound && bShowPanel)
	{
		UGameplayStatics::PlaySoundAtLocation(this, MoveSound, GetActorLocation() + FVector(0.f, 0.f, Extent.Z), SoundVolume * 0.8f, FMath::Clamp(1.2f / FMath::Max(MoveTime, 0.2f), 0.7f, 1.4f));
	}
}

void ABBStoryGate::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Step = DeltaSeconds / FMath::Max(MoveTime, 0.01f);
	Alpha = bTargetOpen ? FMath::Min(1.f, Alpha + Step) : FMath::Max(0.f, Alpha - Step);
	ApplyAlpha();
	if (Alpha <= 0.f || Alpha >= 1.f)
	{
		SetActorTickEnabled(false);
	}
}

void ABBStoryGate::ApplyAlpha()
{
	// The panel sinks into the floor when opening (or, as a rolling shutter, goes up into the lintel and comes down to close).
	const float Eased = FMath::InterpEaseInOut(0.f, 1.f, Alpha, 2.f);
	if (bSlide)
	{
		// Sliding door: the leaves move sideways into the wall beside the opening.
		if (bSlidePair)
		{
			const float Travel = Eased * (Extent.Y + 4.f);
			const float Half = Extent.Y * 0.5f + 0.25f;
			Panel->SetRelativeLocation(FVector(0.f, -Half - Travel, Extent.Z));
			Panel2->SetRelativeLocation(FVector(0.f, Half + Travel, Extent.Z));
		}
		else
		{
			const float Travel = Eased * (Extent.Y * 2.f + 4.f);
			Panel->SetRelativeLocation(FVector(0.f, (SlideSign >= 0.f ? 1.f : -1.f) * Travel, Extent.Z));
		}
	}
	else
	{
		const float Travel = Eased * (Extent.Z * 2.f + 4.f);
		Panel->SetRelativeLocation(FVector(0.f, 0.f, Extent.Z + (bRollUp ? Travel : -Travel)));
	}
	Panel->SetVisibility(bShowPanel && Alpha < 1.f, true);
	Panel2->SetVisibility(bShowPanel && bSlide && bSlidePair && Alpha < 1.f, true);
	Blocker->SetCollisionEnabled(Alpha >= 1.f ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
}

void ABBStoryGate::UpdateStatusColor()
{
	if (LightMID)
	{
		LightMID->SetVectorParameterValue(TEXT("Color"), bTargetOpen ? FLinearColor(0.1f, 3.f, 0.4f) : FLinearColor(4.f, 0.08f, 0.05f));
	}
}
