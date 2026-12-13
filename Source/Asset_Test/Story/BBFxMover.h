// [AI: Claude, ChatGPT] 시작 - 사고 회상 연출용 이동·효과 액터 코드 초안 생성 후 팀원이 수정
// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBFxMover.generated.h"

class USoundBase;
class UInstancedStaticMeshComponent;
class ULightComponent;
class USceneComponent;
class UMaterialInterface;

UENUM(BlueprintType)
enum class EBBFxEase : uint8
{
	Linear,
	In,       // speeds up (falling)
	Out,      // slows down
	InOut,
	Bounce    // falls in, then a small bounce on arrival
};

/** One pose of an ABBFxMover (relative to where the actor stands in the level), reached at Time. */
USTRUCT(BlueprintType)
struct FBBFxKey
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float Time = 0.f;

	/** Offset in the actor's own space (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	FVector Offset = FVector::ZeroVector;

	/** Rotation added in the actor's own space (the actor's origin is the pivot - a hinge, a foot of a tower). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	FRotator Rotation = FRotator::ZeroRotator;

	/** How the move from the previous key into this one goes. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	EBBFxEase Ease = EBBFxEase::InOut;

	/** Played at the actor when this key is reached (impact, snap). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	TObjectPtr<USoundBase> Sound;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float SoundVolume = 1.f;

	/** Camera shake on arrival (0 = none, 1 = strong). Shakes the camera that is being looked through. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float Shake = 0.f;

	/** Burst of sparks on arrival (count; at SparkOffset). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	int32 Sparks = 0;
};

/**
 * Story effect for cutscenes (2026-12-12, the accident flashback: falling truss and lights, spinning warning lights,
 * sparks, a shaking camera, the restored clip cutting out). Starts from the beginning every time it is shown (a line's
 * cue Show), stops and goes back to its place when hidden. Actors attached to it move with it and are shown / hidden
 * with it; their lights flicker with it.
 */
UCLASS()
class ASSET_TEST_API ABBFxMover : public AActor
{
	GENERATED_BODY()

public:
	ABBFxMover();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	TArray<FBBFxKey> Keys;

	/** Repeat the keys (last key time = length). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	bool bLoopKeys = false;

	/** Degrees per second, added on top of the keys (a rotating warning light). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	FRotator SpinRate = FRotator::ZeroRotator;

	/** Restless shaking on top of the keys (a sagging truss): cm and degrees, per second. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float WobbleCm = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float WobbleDeg = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float WobbleHz = 3.f;

	/** Lights of this actor and the attached ones flicker (0 = off). FlickerMin = darkest (0..1). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float FlickerHz = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float FlickerMin = 0.15f;

	/** Where the sparks come out (actor space). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	FVector SparkOffset = FVector::ZeroVector;

	/** Sparks keep dripping while shown (per second, 0 = only the key bursts). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float SparkDrip = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	TObjectPtr<UMaterialInterface> SparkMaterial;

	/** Played when shown (a creak, an alarm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	TObjectPtr<USoundBase> StartSound;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float StartSoundVolume = 1.f;

	/** The picture breaks up and cuts to black at this time after being shown (-1 = never): the restored clip ends. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	float ScreenCutTime = -1.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fx")
	TObjectPtr<USoundBase> ScreenCutSound;

	/** Tests: freeze at this time (seconds after being shown); < 0 runs normally again. */
	UFUNCTION(BlueprintCallable, Category = "Fx")
	void PreviewAt(float Time);

private:
	void SetShownState(bool bShown);
	void Evaluate(float T, float Dt);
	void FireKeys(float From, float To);
	void SpawnSparks(int32 Count, float Speed);
	void TickSparks(float Dt);
	void TickShake(float Dt);
	void CollectLights();
	static float EaseValue(EBBFxEase E, float A);

	UPROPERTY(VisibleAnywhere, Category = "Fx")
	TObjectPtr<USceneComponent> Root;

	UPROPERTY(Transient)
	TObjectPtr<UInstancedStaticMeshComponent> SparkMesh;

	FTransform BaseTransform;
	bool bWasShown = false;
	float Clock = 0.f;
	float Frozen = -1.f;
	float DripCarry = 0.f;
	bool bCutDone = false;

	struct FSpark { FVector P; FVector V; float Age; float Life; };
	TArray<FSpark> SparksLive;

	struct FLightBase { TWeakObjectPtr<ULightComponent> Light; float Intensity; };
	TArray<FLightBase> Lights;

	// camera shake: jitter of the viewed camera component, restored exactly afterwards
	TWeakObjectPtr<USceneComponent> ShakeComp;
	FTransform ShakeCompRel;
	float ShakeTime = -1.f;
	float ShakeScale = 0.f;
};
// [AI] 끝
