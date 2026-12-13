// [AI: Claude, ChatGPT] 시작 - 컷씬 큐 애니메이션 재생용 AnimInstance 코드 초안 생성 후 팀원이 수정
// Cutscene anim player with cross-fades (2026-12-12 v2, user feedback: flashback / live link / kneel motions "cut").
// Story cues used USkeletalMeshComponent::PlayAnimation (single-node mode), which switches poses instantly. This native
// anim instance plays one sequence at a time like single-node mode, but blends from the previous pose over a short time
// (the previous sequence keeps playing during the blend). No anim blueprint asset is needed.
#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "BBCueAnimInstance.generated.h"

class UAnimSequenceBase;
class UAnimationAsset;
class USkeletalMeshComponent;

struct FBBCueAnimLayer
{
	UAnimSequenceBase* Anim = nullptr;
	float Time = 0.f;
	float Rate = 1.f;
	bool bLoop = false;
	bool bPlaying = true;

	void Advance(float Dt);
};

struct FBBCueAnimProxy : public FAnimInstanceProxy
{
	FBBCueAnimProxy() {}
	FBBCueAnimProxy(UAnimInstance* InAnimInstance) : FAnimInstanceProxy(InAnimInstance) {}

	FBBCueAnimLayer Cur;
	FBBCueAnimLayer Prev;
	float BlendTime = 0.f;
	float BlendAge = 0.f;

	virtual void Update(float DeltaSeconds) override;
	virtual bool Evaluate(FPoseContext& Output) override;
};

UCLASS(Transient, NotBlueprintable)
class ASSET_TEST_API UBBCueAnimInstance : public UAnimInstance
{
	GENERATED_BODY()

public:
	/** Default cross-fade between cue anims. */
	static constexpr float DefaultBlend = 0.3f;

	/** Plays Anim on Mesh with a cross-fade (switches Mesh to this instance if needed). Non-sequence assets fall back to PlayAnimation. */
	static void Play(USkeletalMeshComponent* Mesh, UAnimationAsset* Anim, bool bLoop, float Rate = 1.f, float StartPos = 0.f, float BlendTime = DefaultBlend);
	/** Freezes the current anim at Pos (cue "hold"). */
	static void Hold(USkeletalMeshComponent* Mesh, float Pos);

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;

private:
	void PlayInternal(UAnimSequenceBase* Anim, bool bLoop, float Rate, float StartPos, float BlendTime);
	void SeedFrom(UAnimSequenceBase* Anim, float Time, bool bLoop, bool bPlaying);

	// Keeps the sequences the proxy points to alive.
	UPROPERTY(Transient)
	TObjectPtr<UAnimSequenceBase> CurAnim;
	UPROPERTY(Transient)
	TObjectPtr<UAnimSequenceBase> PrevAnim;
};
// [AI] 끝
