// [AI: Claude, ChatGPT] 시작 - 컷씬 큐 애니메이션 재생용 AnimInstance 코드 초안 생성 후 팀원이 수정
#include "Story/BBCueAnimInstance.h"

#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSequenceBase.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/AnimationPoseData.h"
#include "AnimationRuntime.h"
#include "Components/SkeletalMeshComponent.h"

void FBBCueAnimLayer::Advance(float Dt)
{
	if (!Anim || !bPlaying)
	{
		return;
	}
	const float Len = FMath::Max(Anim->GetPlayLength(), 0.001f);
	Time += Dt * Rate;
	if (bLoop)
	{
		Time = FMath::Fmod(Time, Len);
		if (Time < 0.f)
		{
			Time += Len;
		}
	}
	else if (Time >= Len)
	{
		Time = Len;
		bPlaying = false;
	}
	else if (Time < 0.f)
	{
		Time = 0.f;
	}
}

void FBBCueAnimProxy::Update(float DeltaSeconds)
{
	Cur.Advance(DeltaSeconds);
	if (Prev.Anim)
	{
		Prev.Advance(DeltaSeconds);
		BlendAge += DeltaSeconds;
		if (BlendAge >= BlendTime)
		{
			Prev.Anim = nullptr;
		}
	}
}

namespace
{
	void EvalLayer(const FBBCueAnimLayer& L, FPoseContext& Pose)
	{
		FAnimationPoseData Data(Pose);
		const UAnimSequence* Seq = Cast<UAnimSequence>(L.Anim);
		FAnimExtractContext Ctx(static_cast<double>(L.Time), Seq ? Seq->bEnableRootMotion : false, FDeltaTimeRecord(), L.bLoop);
		L.Anim->GetAnimationPose(Data, Ctx);
	}
}

bool FBBCueAnimProxy::Evaluate(FPoseContext& Output)
{
	if (!Cur.Anim)
	{
		Output.ResetToRefPose();
		return true;
	}
	const float A = BlendTime > 0.f ? FMath::Clamp(BlendAge / BlendTime, 0.f, 1.f) : 1.f;
	if (!Prev.Anim || A >= 1.f)
	{
		EvalLayer(Cur, Output);
		return true;
	}
	FPoseContext From(Output);
	FPoseContext To(Output);
	EvalLayer(Prev, From);
	EvalLayer(Cur, To);
	const float W = A * A * (3.f - 2.f * A);
	FAnimationPoseData Out(Output);
	FAnimationRuntime::BlendTwoPosesTogether(FAnimationPoseData(From), FAnimationPoseData(To), 1.f - W, Out);
	return true;
}

FAnimInstanceProxy* UBBCueAnimInstance::CreateAnimInstanceProxy()
{
	return new FBBCueAnimProxy(this);
}

void UBBCueAnimInstance::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete static_cast<FBBCueAnimProxy*>(InProxy);
}

void UBBCueAnimInstance::SeedFrom(UAnimSequenceBase* Anim, float Time, bool bLoop, bool bPlaying)
{
	FBBCueAnimProxy& P = GetProxyOnGameThread<FBBCueAnimProxy>();
	P.Cur.Anim = Anim;
	P.Cur.Time = Time;
	P.Cur.Rate = 1.f;
	P.Cur.bLoop = bLoop;
	P.Cur.bPlaying = bPlaying;
	P.Prev.Anim = nullptr;
	CurAnim = Anim;
	PrevAnim = nullptr;
}

void UBBCueAnimInstance::PlayInternal(UAnimSequenceBase* Anim, bool bLoop, float Rate, float StartPos, float BlendTime)
{
	FBBCueAnimProxy& P = GetProxyOnGameThread<FBBCueAnimProxy>();
	// The same loop asked again (an idle cue after an idle cue): keep it running, no restart.
	if (P.Cur.Anim == Anim && bLoop && P.Cur.bLoop && P.Cur.bPlaying && StartPos <= 0.f)
	{
		P.Cur.Rate = Rate;
		return;
	}
	if (P.Cur.Anim && BlendTime > 0.f)
	{
		P.Prev = P.Cur;
		PrevAnim = P.Cur.Anim;
		P.BlendTime = BlendTime;
		P.BlendAge = 0.f;
	}
	else
	{
		P.Prev.Anim = nullptr;
		PrevAnim = nullptr;
	}
	P.Cur.Anim = Anim;
	P.Cur.Time = FMath::Clamp(StartPos, 0.f, Anim->GetPlayLength());
	P.Cur.Rate = Rate;
	P.Cur.bLoop = bLoop;
	P.Cur.bPlaying = true;
	CurAnim = Anim;
}

void UBBCueAnimInstance::Play(USkeletalMeshComponent* Mesh, UAnimationAsset* Anim, bool bLoop, float Rate, float StartPos, float BlendTime)
{
	if (!Mesh || !Anim)
	{
		return;
	}
	UAnimSequenceBase* Seq = Cast<UAnimSequenceBase>(Anim);
	// Meshes with their own anim blueprint (the player character) keep the old single-node behaviour.
	const UClass* OwnClass = Mesh->GetAnimClass();
	const bool bForeignBP = OwnClass && !OwnClass->IsChildOf(UBBCueAnimInstance::StaticClass());
	if (!Seq || Cast<UAnimMontage>(Anim) || bForeignBP)
	{
		Mesh->PlayAnimation(Anim, bLoop);
		Mesh->SetPlayRate(Rate);
		if (StartPos > 0.f)
		{
			Mesh->SetPosition(StartPos, false);
		}
		return;
	}
	UBBCueAnimInstance* Inst = Cast<UBBCueAnimInstance>(Mesh->GetAnimInstance());
	if (!Inst)
	{
		// Coming from single-node mode (fight, flag actions): blend from what it was showing.
		UAnimSequenceBase* WasAnim = nullptr;
		float WasTime = 0.f;
		bool bWasLoop = false;
		bool bWasPlaying = false;
		if (UAnimSingleNodeInstance* Single = Mesh->GetSingleNodeInstance())
		{
			WasAnim = Cast<UAnimSequenceBase>(Single->GetAnimationAsset());
			WasTime = Single->GetCurrentTime();
			bWasLoop = Single->IsLooping();
			bWasPlaying = Single->IsPlaying();
		}
		Mesh->SetAnimInstanceClass(UBBCueAnimInstance::StaticClass());
		Inst = Cast<UBBCueAnimInstance>(Mesh->GetAnimInstance());
		if (!Inst)
		{
			Mesh->PlayAnimation(Anim, bLoop);
			return;
		}
		if (WasAnim && WasAnim->GetSkeleton() == Seq->GetSkeleton())
		{
			Inst->SeedFrom(WasAnim, WasTime, bWasLoop, bWasPlaying);
		}
	}
	Inst->PlayInternal(Seq, bLoop, FMath::Max(Rate, 0.01f), StartPos, BlendTime);
}

void UBBCueAnimInstance::Hold(USkeletalMeshComponent* Mesh, float Pos)
{
	if (!Mesh)
	{
		return;
	}
	if (UBBCueAnimInstance* Inst = Cast<UBBCueAnimInstance>(Mesh->GetAnimInstance()))
	{
		FBBCueAnimProxy& P = Inst->GetProxyOnGameThread<FBBCueAnimProxy>();
		if (P.Cur.Anim)
		{
			P.Cur.Time = FMath::Clamp(Pos, 0.f, P.Cur.Anim->GetPlayLength());
		}
		P.Cur.bPlaying = false;
		return;
	}
	Mesh->SetPosition(Pos, false);
	Mesh->Stop();
}
// [AI] 끝
