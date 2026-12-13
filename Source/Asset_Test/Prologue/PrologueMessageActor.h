// [AI: Claude, ChatGPT] 시작 - 프롤로그 메시지 액터 코드 초안 생성 후 팀원이 수정
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PrologueMessageActor.generated.h"
class UPrologueMessageWidget;
UCLASS()
class ASSET_TEST_API APrologueMessageActor : public AActor
{
 GENERATED_BODY()
public:
 APrologueMessageActor();
 UPROPERTY(BlueprintReadOnly) UPrologueMessageWidget* MessageWidget;
protected:
 virtual void BeginPlay() override;
};
// [AI] 끝
