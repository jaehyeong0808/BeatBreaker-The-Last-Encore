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
