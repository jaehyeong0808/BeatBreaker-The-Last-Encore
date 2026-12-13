// [AI: Claude, ChatGPT] 시작 - 에디터용 보조 함수(골반 높이 보정 등) 코드 초안 생성 후 팀원이 수정
#include "World/BBEditorFunctions.h"

#include "Animation/Skeleton.h"

int32 UBBEditorFunctions::UseMeshProportions(USkeleton* Skeleton, FName RootBone, FName HipsBone)
{
	if (!Skeleton)
	{
		return 0;
	}
	const FReferenceSkeleton& Ref = Skeleton->GetReferenceSkeleton();
	int32 Changed = 0;
	for (int32 i = 0; i < Ref.GetNum(); ++i)
	{
		const FName Bone = Ref.GetBoneName(i);
		EBoneTranslationRetargetingMode::Type Mode = EBoneTranslationRetargetingMode::Skeleton;
		if (Bone == HipsBone)
		{
			// Hips height scales with the mesh (Mixamo: the hips are also the root bone).
			Mode = EBoneTranslationRetargetingMode::AnimationScaled;
		}
		else if (Bone == RootBone || i == 0)
		{
			Mode = EBoneTranslationRetargetingMode::Animation;
		}
		if (Skeleton->GetBoneTranslationRetargetingMode(i) != Mode)
		{
			Skeleton->SetBoneTranslationRetargetingMode(i, Mode, false);
			++Changed;
		}
	}
	if (Changed > 0)
	{
		Skeleton->MarkPackageDirty();
	}
	return Changed;
}
// [AI] 끝
