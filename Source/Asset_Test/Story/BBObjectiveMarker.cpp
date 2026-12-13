// [AI: Claude, ChatGPT] 시작 - 목표 위치 표시 액터 코드 초안 생성 후 팀원이 수정
#include "Story/BBObjectiveMarker.h"

#include "Story/BBStorySubsystem.h"

ABBObjectiveMarker::ABBObjectiveMarker()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	SetHidden(true);
}

bool ABBObjectiveMarker::IsActive(const UBBStorySubsystem* Story) const
{
	if (!Story)
	{
		return false;
	}
	if (!ShowFlag.IsNone() && !Story->HasFlag(ShowFlag))
	{
		return false;
	}
	if (!HideFlag.IsNone() && Story->HasFlag(HideFlag))
	{
		return false;
	}
	return true;
}

FVector ABBObjectiveMarker::GetMarkerLocation() const
{
	if (FollowActor)
	{
		return FollowActor->GetActorLocation() + FVector(0.f, 0.f, FollowZOffset);
	}
	return GetActorLocation();
}
// [AI] 끝
