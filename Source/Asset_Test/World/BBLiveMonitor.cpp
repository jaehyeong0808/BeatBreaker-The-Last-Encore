// [AI: Claude, ChatGPT] 시작 - 실시간 모니터 화면 액터 코드 초안 생성 후 팀원이 수정
#include "World/BBLiveMonitor.h"

#include "Story/BBStorySubsystem.h"
#include "Components/AudioComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"

ABBLiveMonitor::ABBLiveMonitor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = true;

	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetRootComponent(Root);

	Screen = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Screen"));
	Screen->SetupAttachment(Root);
	Screen->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Screen->SetCastShadow(false);

	Capture = CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("Capture"));
	Capture->SetupAttachment(Root);
	Capture->bCaptureEveryFrame = false;
	Capture->bCaptureOnMovement = false;
}

UBBStorySubsystem* ABBLiveMonitor::GetStory() const
{
	return GetGameInstance() ? GetGameInstance()->GetSubsystem<UBBStorySubsystem>() : nullptr;
}

void ABBLiveMonitor::BeginPlay()
{
	Super::BeginPlay();

	Target = UKismetRenderingLibrary::CreateRenderTarget2D(this, FMath::Max(Resolution.X, 64), FMath::Max(Resolution.Y, 64), RTF_RGBA8);
	if (CameraSpot)
	{
		Capture->SetWorldLocationAndRotation(CameraSpot->GetActorLocation(), CameraSpot->GetActorRotation());
	}
	Capture->TextureTarget = Target;
	Capture->FOVAngle = CaptureFOV;
	Capture->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR;
	Capture->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
	Capture->ShowOnlyActors.Reset();
	for (AActor* A : ShowOnly)
	{
		if (A)
		{
			Capture->ShowOnlyActors.Add(A);
		}
	}
	Capture->PostProcessSettings.bOverride_AutoExposureMethod = true;
	Capture->PostProcessSettings.AutoExposureMethod = EAutoExposureMethod::AEM_Manual;
	Capture->PostProcessSettings.bOverride_AutoExposureBias = true;
	Capture->PostProcessSettings.AutoExposureBias = CaptureExposure;
	Capture->PostProcessSettings.bOverride_BloomIntensity = true;
	Capture->PostProcessSettings.BloomIntensity = 0.3f;
	Capture->ShowFlags.SetAtmosphere(false);
	Capture->ShowFlags.SetFog(false);
	Capture->ShowFlags.SetVolumetricFog(false);
	Capture->ShowFlags.SetMotionBlur(false);

	if (ScreenMaterial)
	{
		Mid = UMaterialInstanceDynamic::Create(ScreenMaterial, this);
		Mid->SetTextureParameterValue(TEXT("Feed"), Target);
		Screen->SetMaterial(0, Mid);
	}
	Apply(0.f, StandbyBrightness, 0.f);

	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->OnFlagChanged.AddUObject(this, &ABBLiveMonitor::OnStoryFlagChanged);
		// Loaded after the link already ended / while it runs.
		if (!OffFlag.IsNone() && Story->HasFlag(OffFlag))
		{
			LinkState = 4;
			SwitchOff();
		}
		else if (!OnFlag.IsNone() && Story->HasFlag(OnFlag))
		{
			LinkState = 2;
			StateTime = 10.f;
			Capture->bCaptureEveryFrame = true;
		}
	}
}

void ABBLiveMonitor::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UBBStorySubsystem* Story = GetStory())
	{
		Story->OnFlagChanged.RemoveAll(this);
	}
	if (StaticComp)
	{
		StaticComp->Stop();
	}
	Super::EndPlay(EndPlayReason);
}

void ABBLiveMonitor::OnStoryFlagChanged(FName Flag)
{
	UBBStorySubsystem* Story = GetStory();
	if (!Story || !Story->HasFlag(Flag))
	{
		return;
	}
	if (Flag == OnFlag && LinkState == 0)
	{
		StartLink();
	}
	else if (Flag == OffFlag && (LinkState == 1 || LinkState == 2))
	{
		EndLink();
	}
}

void ABBLiveMonitor::StartLink()
{
	LinkState = 1;
	StateTime = 0.f;
	Capture->bCaptureEveryFrame = true;
	if (StaticSound)
	{
		StaticComp = UGameplayStatics::SpawnSoundAttached(StaticSound, Screen, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, true, 0.55f);
	}
}

void ABBLiveMonitor::EndLink()
{
	LinkState = 3;
	StateTime = 0.f;
	if (StaticSound)
	{
		if (StaticComp)
		{
			StaticComp->Stop();
		}
		StaticComp = UGameplayStatics::SpawnSoundAttached(StaticSound, Screen, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, true, 0.5f);
	}
}

void ABBLiveMonitor::SwitchOff()
{
	// The feed texture kept Eve's last frame, which showed through the standby glow. Blank it and put the cover back.
	Capture->bCaptureEveryFrame = false;
	if (Target)
	{
		UKismetRenderingLibrary::ClearRenderTarget2D(this, Target, FLinearColor::Black);
	}
	Apply(0.f, StandbyBrightness, 0.f);
	for (AActor* A : ShowWhenEnded)
	{
		if (A)
		{
			A->SetActorHiddenInGame(false);
		}
	}
}

void ABBLiveMonitor::Apply(float Static, float Brightness, float Glitch)
{
	if (Mid)
	{
		Mid->SetScalarParameterValue(TEXT("Static"), Static);
		Mid->SetScalarParameterValue(TEXT("Brightness"), Brightness);
		Mid->SetScalarParameterValue(TEXT("Glitch"), Glitch);
		Mid->SetScalarParameterValue(TEXT("Time"), Clock);
	}
}

void ABBLiveMonitor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;
	StateTime += DeltaSeconds;
	switch (LinkState)
	{
	case 1:
	{
		// Static, getting brighter; the picture starts to show through near the end.
		const float A = FMath::Clamp(StateTime / FMath::Max(StaticTime, 0.1f), 0.f, 1.f);
		const float Flicker = FMath::FRand() < 0.18f ? 0.4f : 1.f;
		Apply(1.f - 0.35f * A * A, (0.25f + 0.75f * A) * Flicker, 0.35f + 0.4f * A);
		if (StateTime >= StaticTime)
		{
			LinkState = 2;
			StateTime = 0.f;
			if (StaticComp)
			{
				StaticComp->FadeOut(0.5f, 0.f);
			}
			if (ConnectSound)
			{
				UGameplayStatics::PlaySoundAtLocation(this, ConnectSound, Screen->GetComponentLocation(), 1.f);
			}
		}
		break;
	}
	case 2:
	{
		// Live: static clears, small random glitches.
		const float Clear = FMath::Clamp(StateTime / 0.6f, 0.f, 1.f);
		const float Spike = FMath::FRand() < 0.012f ? FMath::FRandRange(0.3f, 0.8f) : 0.f;
		Apply(FMath::Lerp(0.65f, 0.04f, Clear), 1.f, FMath::Max(Spike, (1.f - Clear) * 0.6f));
		// The link drops on the line that says so (e.g. "(연결이 끊긴다)"), not only when the scene ends.
		if (!EndOnLine.IsEmpty() && StateTime > 0.5f)
		{
			if (UBBStorySubsystem* Story = GetStory())
			{
				if (Story->GetCurrentLineText().Contains(EndOnLine))
				{
					EndLink();
				}
			}
		}
		break;
	}
	case 3:
	{
		// Signal lost: glitch, then the picture collapses.
		const float A = FMath::Clamp(StateTime / 0.9f, 0.f, 1.f);
		Apply(0.3f + 0.7f * A, 1.f - A * A, 1.f - 0.5f * A);
		if (StateTime >= 0.9f)
		{
			LinkState = 4;
			if (StaticComp)
			{
				StaticComp->FadeOut(0.25f, 0.f);
			}
			SwitchOff();
		}
		break;
	}
	default:
		Apply(0.f, StandbyBrightness, 0.f);
		break;
	}
}
// [AI] 끝
