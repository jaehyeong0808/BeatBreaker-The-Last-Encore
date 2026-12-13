// [AI: Claude, ChatGPT] 시작 - 장면 연출 보조 액터 코드 초안 생성 후 팀원이 수정
// BeatBreaker story: runs when a level starts (initial objective, opening lines, flags).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Story/BBStoryTypes.h"
#include "BBSceneDirector.generated.h"

UCLASS()
class ASSET_TEST_API ABBSceneDirector : public AActor
{
	GENERATED_BODY()

public:
	ABBSceneDirector();

	/** Clear every flag first (use on the first gameplay level of a new game). */
	UPROPERTY(EditAnywhere, Category = "Story")
	bool bResetStory = false;

	/** Skip everything below if this flag is already set (e.g. returning to a level). */
	UPROPERTY(EditAnywhere, Category = "Story")
	FName SkipIfFlag;

	UPROPERTY(EditAnywhere, Category = "Story")
	float StartDelay = 0.6f;

	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FName> StartFlags;

	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FBBLine> StartLines;

	UPROPERTY(EditAnywhere, Category = "Story")
	bool bLockPlayer = false;

	/** Objective after the opening lines (or right away when there are none). */
	UPROPERTY(EditAnywhere, Category = "Story")
	FString StartObjective;

	/** Wait until this flag is set before running (e.g. the title screen and phone message finish first). */
	UPROPERTY(EditAnywhere, Category = "Story")
	FName WaitForFlag;

	/** Entering through a door: start black and fade in over this many seconds (0 = no fade). */
	UPROPERTY(EditAnywhere, Category = "Entry")
	float FadeInTime = 0.f;

	/** Entering through a door: the player walks forward on their own for this many seconds (0 = none). */
	UPROPERTY(EditAnywhere, Category = "Entry")
	float AutoWalkTime = 0.f;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	void Run();
	void TryRun();
	FTimerHandle StartTimer;
	float WalkLeft = 0.f;
	bool bRan = false;
};
// [AI] 끝
