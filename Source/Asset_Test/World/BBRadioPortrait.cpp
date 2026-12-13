// [AI: Claude, ChatGPT] 시작 - 무전 초상 화면 코드 초안 생성 후 팀원이 수정
#include "World/BBRadioPortrait.h"

#include "Animation/AnimationAsset.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/KismetRenderingLibrary.h"

ABBRadioPortrait::ABBRadioPortrait()
{
	PrimaryActorTick.bCanEverTick = false;
	Capture = CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("Capture"));
	SetRootComponent(Capture);
	Capture->bCaptureEveryFrame = false;
	Capture->bCaptureOnMovement = false;
}

void ABBRadioPortrait::BeginPlay()
{
	Super::BeginPlay();
	Target = UKismetRenderingLibrary::CreateRenderTarget2D(this, FMath::Max(Resolution.X, 64), FMath::Max(Resolution.Y, 64), RTF_RGBA8);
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
	Capture->PostProcessSettings.BloomIntensity = 0.25f;
	Capture->PostProcessSettings.bOverride_VignetteIntensity = true;
	Capture->PostProcessSettings.VignetteIntensity = 0.6f;
	Capture->ShowFlags.SetAtmosphere(false);
	Capture->ShowFlags.SetFog(false);
	Capture->ShowFlags.SetVolumetricFog(false);
	Capture->ShowFlags.SetMotionBlur(false);
	UKismetRenderingLibrary::ClearRenderTarget2D(this, Target, FLinearColor::Black);
}

void ABBRadioPortrait::SetCallState(bool bInActive, bool bTalking)
{
	bActive = bInActive;
	Capture->bCaptureEveryFrame = bActive;
	if (!bActive)
	{
		return;
	}
	const int32 Want = bTalking ? 1 : 0;
	if (Want == AnimState)
	{
		return;
	}
	AnimState = Want;
	UAnimationAsset* Anim = bTalking ? TalkAnim.Get() : ListenAnim.Get();
	USkeletalMeshComponent* Mesh = Figure ? Figure->FindComponentByClass<USkeletalMeshComponent>() : nullptr;
	if (Mesh && Anim)
	{
		Mesh->PlayAnimation(Anim, true);
		// start the loop at a random point so repeated calls do not look identical
		Mesh->SetPosition(FMath::FRandRange(0.f, Anim->GetPlayLength()), false);
	}
}
// [AI] 끝
