// [AI: Claude, ChatGPT] 시작 - 에디터용 보조 함수(골반 높이 보정 등) 코드 초안 생성 후 팀원이 수정
#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "BBEditorFunctions.generated.h"

class USkeleton;

/** Small helpers for the Python setup scripts (things Python cannot reach directly). */
UCLASS()
class ASSET_TEST_API UBBEditorFunctions : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Bone translation retargeting for a skeleton shared by several meshes (Leon / Kane / Eve):
	 * every bone takes its length from the mesh being animated ("Skeleton"), the hips scale with it
	 * ("AnimationScaled"), the root keeps the animation's translation. Without this, Kane and Eve get
	 * Leon's arm lengths from the animation and their sleeves / hands deform.
	 * Returns the number of bones changed.
	 */
	UFUNCTION(BlueprintCallable, Category = "BB|Editor")
	static int32 UseMeshProportions(USkeleton* Skeleton, FName RootBone, FName HipsBone);
};
// [AI] 끝
