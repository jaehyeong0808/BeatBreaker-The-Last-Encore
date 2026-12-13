// [AI: Claude, ChatGPT] 시작 - 사고 회상 연출용 이동·효과 액터 코드 초안 생성 후 팀원이 수정
// Copyright Epic Games, Inc. All Rights Reserved.

#include "Story/BBFxMover.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// One camera shake at a time for all movers (two falling pieces landing together must not fight over the camera).
	TWeakObjectPtr<ABBFxMover> GShakeOwner;

	float Hash01(float X)
	{
		return FMath::Frac(FMath::Sin(X * 12.9898f + 78.233f) * 43758.5453f);
	}
}

ABBFxMover::ABBFxMover()
{
	PrimaryActorTick.bCanEverTick = true;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Root->SetMobility(EComponentMobility::Movable);
	RootComponent = Root;

	SparkMesh = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Sparks"));
	SparkMesh->SetupAttachment(Root);
	SparkMesh->SetMobility(EComponentMobility::Movable);
	SparkMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SparkMesh->SetCastShadow(false);
	SparkMesh->SetUsingAbsoluteLocation(true);
	SparkMesh->SetUsingAbsoluteRotation(true);
	SparkMesh->SetUsingAbsoluteScale(true);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded())
	{
		SparkMesh->SetStaticMesh(Cube.Object);
	}
}

void ABBFxMover::BeginPlay()
{
	Super::BeginPlay();
	BaseTransform = GetActorTransform();
	SparkMesh->SetWorldTransform(FTransform::Identity);
	if (SparkMaterial)
	{
		SparkMesh->SetMaterial(0, SparkMaterial);
	}
	CollectLights();
	bWasShown = !IsHidden();
	SetShownState(bWasShown);
	if (bWasShown)
	{
		Clock = 0.f;
	}
}

void ABBFxMover::CollectLights()
{
	Lights.Reset();
	TArray<AActor*> All;
	GetAttachedActors(All, true, true);
	All.Add(this);
	for (AActor* A : All)
	{
		TArray<ULightComponent*> Comps;
		A->GetComponents<ULightComponent>(Comps);
		for (ULightComponent* L : Comps)
		{
			Lights.Add({ L, L->Intensity });
		}
	}
}

void ABBFxMover::SetShownState(bool bShown)
{
	TArray<AActor*> Attached;
	GetAttachedActors(Attached, true, true);
	for (AActor* A : Attached)
	{
		A->SetActorHiddenInGame(!bShown);
	}
	if (bShown)
	{
		Clock = 0.f;
		bCutDone = false;
		DripCarry = 0.f;
		if (StartSound)
		{
			UGameplayStatics::PlaySoundAtLocation(this, StartSound, GetActorLocation(), StartSoundVolume);
		}
	}
	else
	{
		SetActorTransform(BaseTransform, false, nullptr, ETeleportType::TeleportPhysics);
		SparksLive.Reset();
		SparkMesh->ClearInstances();
		for (const FLightBase& L : Lights)
		{
			if (L.Light.IsValid())
			{
				L.Light->SetIntensity(L.Intensity);
			}
		}
		if (GShakeOwner.Get() == this)
		{
			if (ShakeComp.IsValid())
			{
				ShakeComp->SetRelativeTransform(ShakeCompRel);
			}
			GShakeOwner = nullptr;
			ShakeTime = -1.f;
		}
		if (bCutDone)
		{
			if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0); PC && PC->PlayerCameraManager)
			{
				PC->PlayerCameraManager->StopCameraFade();
			}
			bCutDone = false;
		}
	}
}

void ABBFxMover::PreviewAt(float Time)
{
	Frozen = Time;
	if (Time >= 0.f)
	{
		Evaluate(Time, 0.f);
	}
}

float ABBFxMover::EaseValue(EBBFxEase E, float A)
{
	A = FMath::Clamp(A, 0.f, 1.f);
	switch (E)
	{
	case EBBFxEase::Linear: return A;
	case EBBFxEase::In: return A * A;
	case EBBFxEase::Out: return 1.f - (1.f - A) * (1.f - A);
	case EBBFxEase::Bounce:
	{
		// falls in (A^2) to 1 at 80 %, overshoots back up a little and settles
		if (A < 0.8f)
		{
			const float U = A / 0.8f;
			return U * U;
		}
		const float U = (A - 0.8f) / 0.2f;
		return 1.f - 0.06f * FMath::Sin(U * PI);
	}
	default: return A * A * (3.f - 2.f * A);
	}
}

void ABBFxMover::Evaluate(float T, float Dt)
{
	FVector Off = FVector::ZeroVector;
	FQuat Rot = FQuat::Identity;
	if (Keys.Num() > 0)
	{
		float Tk = T;
		const float Len = Keys.Last().Time;
		if (bLoopKeys && Len > 0.f)
		{
			Tk = FMath::Fmod(T, Len);
		}
		if (Tk <= Keys[0].Time)
		{
			Off = Keys[0].Offset;
			Rot = Keys[0].Rotation.Quaternion();
		}
		else if (Tk >= Keys.Last().Time)
		{
			Off = Keys.Last().Offset;
			Rot = Keys.Last().Rotation.Quaternion();
		}
		else
		{
			for (int32 i = 1; i < Keys.Num(); ++i)
			{
				if (Tk <= Keys[i].Time)
				{
					const FBBFxKey& A = Keys[i - 1];
					const FBBFxKey& B = Keys[i];
					const float S = EaseValue(B.Ease, (Tk - A.Time) / FMath::Max(B.Time - A.Time, 0.001f));
					Off = FMath::Lerp(A.Offset, B.Offset, S);
					Rot = FQuat::Slerp(A.Rotation.Quaternion(), B.Rotation.Quaternion(), S);
					break;
				}
			}
		}
	}
	if (!SpinRate.IsNearlyZero())
	{
		Rot = Rot * FRotator(SpinRate.Pitch * T, SpinRate.Yaw * T, SpinRate.Roll * T).Quaternion();
	}
	if (WobbleCm > 0.f || WobbleDeg > 0.f)
	{
		const float W = T * WobbleHz;
		Off += FVector(FMath::PerlinNoise1D(W + 3.1f), FMath::PerlinNoise1D(W + 17.7f), FMath::PerlinNoise1D(W + 41.3f)) * WobbleCm;
		Rot = Rot * FRotator(FMath::PerlinNoise1D(W + 7.9f) * WobbleDeg, FMath::PerlinNoise1D(W + 23.4f) * WobbleDeg,
			FMath::PerlinNoise1D(W + 55.2f) * WobbleDeg).Quaternion();
	}
	const FTransform Local(Rot, Off);
	SetActorTransform(Local * BaseTransform, false, nullptr, ETeleportType::TeleportPhysics);

	if (FlickerHz > 0.f)
	{
		const float Step = FMath::FloorToFloat(T * FlickerHz);
		const float F = Hash01(Step + GetUniqueID() * 0.37f) < 0.4f ? FlickerMin : 1.f;
		for (const FLightBase& L : Lights)
		{
			if (L.Light.IsValid())
			{
				L.Light->SetIntensity(L.Intensity * F);
			}
		}
	}
}

void ABBFxMover::FireKeys(float From, float To)
{
	for (const FBBFxKey& K : Keys)
	{
		if (K.Time > From && K.Time <= To)
		{
			if (K.Sound)
			{
				UGameplayStatics::PlaySoundAtLocation(this, K.Sound, GetActorTransform().TransformPosition(SparkOffset), K.SoundVolume);
			}
			if (K.Sparks > 0)
			{
				SpawnSparks(K.Sparks, 1.f);
			}
			if (K.Shake > 0.f)
			{
				APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
				AActor* View = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetViewTarget() : nullptr;
				UCameraComponent* Cam = View ? View->FindComponentByClass<UCameraComponent>() : nullptr;
				if (Cam)
				{
					ABBFxMover* Prev = GShakeOwner.Get();
					if (Prev && Prev != this && Prev->ShakeComp.Get() == Cam)
					{
						// take over the running shake: keep the camera's real resting place
						ShakeCompRel = Prev->ShakeCompRel;
						ShakeScale = FMath::Max(Prev->ShakeScale * 0.5f, K.Shake);
						Prev->ShakeTime = -1.f;
					}
					else
					{
						if (Prev && Prev->ShakeComp.IsValid())
						{
							Prev->ShakeComp->SetRelativeTransform(Prev->ShakeCompRel);
							Prev->ShakeTime = -1.f;
						}
						if (!(ShakeTime >= 0.f && ShakeComp.Get() == Cam))
						{
							ShakeCompRel = Cam->GetRelativeTransform();
						}
						ShakeScale = K.Shake;
					}
					ShakeComp = Cam;
					ShakeTime = 0.f;
					GShakeOwner = this;
				}
			}
		}
	}
}

void ABBFxMover::SpawnSparks(int32 Count, float Speed)
{
	const FVector At = GetActorTransform().TransformPosition(SparkOffset);
	for (int32 i = 0; i < Count; ++i)
	{
		FSpark S;
		S.P = At + FMath::VRand() * 4.f;
		const FVector Dir = FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-0.3f, 1.2f)).GetSafeNormal();
		S.V = Dir * FMath::FRandRange(180.f, 520.f) * Speed;
		S.Age = 0.f;
		S.Life = FMath::FRandRange(0.45f, 1.15f);
		SparksLive.Add(S);
	}
}

void ABBFxMover::TickSparks(float Dt)
{
	if (SparkDrip > 0.f && !IsHidden())
	{
		DripCarry += Dt * SparkDrip;
		const int32 N = FMath::FloorToInt(DripCarry);
		if (N > 0)
		{
			DripCarry -= N;
			SpawnSparks(N, 0.45f);
		}
	}
	if (SparksLive.Num() == 0 && SparkMesh->GetInstanceCount() == 0)
	{
		return;
	}
	TArray<FTransform> Out;
	Out.Reserve(SparksLive.Num());
	for (int32 i = SparksLive.Num() - 1; i >= 0; --i)
	{
		FSpark& S = SparksLive[i];
		S.Age += Dt;
		if (S.Age >= S.Life)
		{
			SparksLive.RemoveAtSwap(i);
			continue;
		}
		S.V.Z -= 980.f * Dt;
		S.V *= FMath::Max(0.f, 1.f - 0.6f * Dt);
		S.P += S.V * Dt;
		const float Fade = 1.f - S.Age / S.Life;
		const float Len = 0.03f + FMath::Min(S.V.Size(), 900.f) * 0.00007f;
		Out.Add(FTransform(FRotationMatrix::MakeFromZ(S.V.GetSafeNormal()).ToQuat(), S.P, FVector(0.012f * Fade + 0.004f, 0.012f * Fade + 0.004f, Len)));
	}
	SparkMesh->ClearInstances();
	if (Out.Num() > 0)
	{
		SparkMesh->AddInstances(Out, false, true);
	}
}

void ABBFxMover::TickShake(float Dt)
{
	if (GShakeOwner.Get() != this || ShakeTime < 0.f)
	{
		return;
	}
	USceneComponent* C = ShakeComp.Get();
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	AActor* View = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetViewTarget() : nullptr;
	const float Len = 0.55f + 0.35f * ShakeScale;
	ShakeTime += Dt;
	if (!C || !View || C->GetOwner() != View || ShakeTime >= Len)
	{
		if (C)
		{
			C->SetRelativeTransform(ShakeCompRel);
		}
		ShakeTime = -1.f;
		GShakeOwner = nullptr;
		return;
	}
	const float Decay = FMath::Square(1.f - ShakeTime / Len);
	const float W = ShakeTime * 22.f;
	const FVector Off = FVector(FMath::PerlinNoise1D(W + 1.3f), FMath::PerlinNoise1D(W + 9.1f), FMath::PerlinNoise1D(W + 27.5f)) * (7.f * ShakeScale * Decay);
	const FRotator R(FMath::PerlinNoise1D(W + 4.4f) * 1.4f * ShakeScale * Decay, FMath::PerlinNoise1D(W + 13.8f) * 1.0f * ShakeScale * Decay,
		FMath::PerlinNoise1D(W + 31.2f) * 1.6f * ShakeScale * Decay);
	C->SetRelativeTransform(FTransform(R.Quaternion(), Off) * ShakeCompRel);
}

void ABBFxMover::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const bool bShown = !IsHidden();
	if (bShown != bWasShown)
	{
		bWasShown = bShown;
		SetShownState(bShown);
	}
	TickShake(DeltaSeconds);
	if (!bShown)
	{
		return;
	}
	if (Frozen >= 0.f)
	{
		Evaluate(Frozen, 0.f);
		TickSparks(DeltaSeconds);
		return;
	}
	const float Prev = Clock;
	Clock += DeltaSeconds;
	Evaluate(Clock, DeltaSeconds);
	FireKeys(Prev, Clock);
	TickSparks(DeltaSeconds);

	if (ScreenCutTime >= 0.f && Clock >= ScreenCutTime)
	{
		APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
		if (PC && PC->PlayerCameraManager)
		{
			if (!bCutDone && ScreenCutSound)
			{
				UGameplayStatics::PlaySound2D(this, ScreenCutSound, 0.8f);
			}
			bCutDone = true;
			// the picture tears for half a second (black frames in between), then stays black
			const float U = Clock - ScreenCutTime;
			const float Amount = U < 0.55f ? (Hash01(FMath::FloorToFloat(U * 24.f)) < 0.5f ? 0.95f : 0.15f) : 1.f;
			PC->PlayerCameraManager->SetManualCameraFade(Amount, FLinearColor::Black, false);
		}
	}
}
// [AI] 끝
