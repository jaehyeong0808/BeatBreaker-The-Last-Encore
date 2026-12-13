// [외부: https://www.unrealengine.com (Unreal Engine 5.7 Third Person 템플릿, Epic Games, Unreal Engine EULA)] 시작 - 프로젝트 생성 시 포함된 템플릿 코드, 수정 없이 사용
// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "PlatformingGameMode.generated.h"

/**
 *  Simple GameMode for a third person platforming game
 */
UCLASS()
class APlatformingGameMode : public AGameModeBase
{
	GENERATED_BODY()
	
public:

	/** Constructor */
	APlatformingGameMode();
};
// [외부] 끝
