// [AI: Claude, ChatGPT] 시작 - 목표 위치 표시 액터 코드 초안 생성 후 팀원이 수정
// BeatBreaker objective marker (2026-12-05): "where do I go?" — a small diamond + label + distance drawn by the
// story HUD over this spot (or over FollowActor, e.g. Eve) while ShowFlag is set and HideFlag is not.
// Off screen it sticks to the screen edge and points the way. Hidden during lines, fights and cut-scene shots.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBObjectiveMarker.generated.h"

class UBBStorySubsystem;

UCLASS()
class ASSET_TEST_API ABBObjectiveMarker : public AActor
{
	GENERATED_BODY()

public:
	ABBObjectiveMarker();

	/** Shown once this flag is set (None = from the start). */
	UPROPERTY(EditAnywhere, Category = "Marker")
	FName ShowFlag;

	/** Gone for good once this flag is set. */
	UPROPERTY(EditAnywhere, Category = "Marker")
	FName HideFlag;

	/** Text next to the diamond, e.g. "이브". */
	UPROPERTY(EditAnywhere, Category = "Marker")
	FString Label;

	/** Marker follows this actor (its location + FollowZOffset) instead of staying at this actor. */
	UPROPERTY(EditAnywhere, Category = "Marker")
	TObjectPtr<AActor> FollowActor;

	UPROPERTY(EditAnywhere, Category = "Marker")
	float FollowZOffset = 210.f;

	/** Closer than this (cm) the marker fades out: the player is there. */
	UPROPERTY(EditAnywhere, Category = "Marker")
	float HideWithin = 350.f;

	bool IsActive(const UBBStorySubsystem* Story) const;
	FVector GetMarkerLocation() const;
};
// [AI] 끝
