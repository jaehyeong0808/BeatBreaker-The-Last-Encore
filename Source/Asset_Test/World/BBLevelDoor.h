#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InputCoreTypes.h"
#include "BBLevelDoor.generated.h"

class UBoxComponent;
class USceneComponent;
class UTextRenderComponent;
class USoundBase;

/**
 * Trigger that moves the player to another level.
 * With bRequireInteract the player must press InteractKey inside the trigger; otherwise entering is enough.
 * The screen fades to black before the level changes.
 */
UCLASS()
class ASSET_TEST_API ABBLevelDoor : public AActor
{
	GENERATED_BODY()

public:
	ABBLevelDoor();

	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(EditAnywhere, Category = "Level Door")
	TSoftObjectPtr<UWorld> TargetLevel;

	UPROPERTY(EditAnywhere, Category = "Level Door")
	bool bRequireInteract = true;

	UPROPERTY(EditAnywhere, Category = "Level Door")
	FKey InteractKey = EKeys::F;

	UPROPERTY(EditAnywhere, Category = "Level Door")
	float FadeTime = 1.0f;

	UPROPERTY(EditAnywhere, Category = "Level Door")
	FText PromptText = FText::FromString(TEXT("F"));

	UPROPERTY(EditAnywhere, Category = "Level Door")
	FVector TriggerExtent = FVector(180.f, 260.f, 150.f);

	/** Where the prompt text floats, relative to the actor. */
	UPROPERTY(EditAnywhere, Category = "Level Door")
	FVector PromptOffset = FVector(-80.f, 0.f, 230.f);

	UPROPERTY(EditAnywhere, Category = "Level Door")
	TObjectPtr<USoundBase> UseSound;

	/** Text next to the F key cap on the story HUD while the player is in range (empty = old floating "F" text). */
	UPROPERTY(EditAnywhere, Category = "Level Door")
	FString HUDPrompt = TEXT("공연장 안으로 들어가기");

	/**
	 * Entering (BeatBreaker_흐름.txt 3: "리온이 문을 밀고 들어간다. 문이 화면을 가리는 순간 내부로 연결한다"), 2026-12-04:
	 *  1. Leon walks to a point ApproachDistance in front of the door (DoorMesh bounds) and turns to face it,
	 *  2. plays PushAnim; at PushContact the door swings on its hinge (bounds edge, SwingAngle, away from Leon),
	 *  3. Leon walks through the opening while the camera pushes in, the screen goes black and the level changes.
	 * Without DoorMesh the old "walk forward and fade" is used.
	 */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	TObjectPtr<AActor> DoorMesh;

	/** Unused since the swing (kept for old maps). */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float PushDistance = 45.f;

	/** Old enter: seconds of walking before the fade. New enter: seconds of walking through after the door opens. */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float PushTime = 0.75f;

	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float ApproachDistance = 95.f;

	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	TObjectPtr<class UAnimationAsset> PushAnim;

	/** Seconds into PushAnim where the hands meet the door. */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float PushContact = 0.33f;

	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float SwingAngle = 80.f;

	/** Which bounds edge is the hinge: +1 / -1 along the door's width. */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float HingeSide = 1.f;

	/**
	 * Second leaf of a double door (2026-12-05). Each leaf opens toward its outer edge (away from the other leaf):
	 * it swings on that edge, or with bSlide it slides that way along the wall.
	 */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	TObjectPtr<AActor> DoorMesh2;

	/** Sliding (barn) door on a rail: the leaves slide apart along the wall instead of swinging. */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	bool bSlide = false;

	/** How far each leaf slides (world units). */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float SlideDistance = 145.f;

	/** Seconds the leaves take to open after the push. */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float OpenTime = 0.6f;

	/** Camera boom length at the end of the push-in (over the shoulder). */
	UPROPERTY(EditAnywhere, Category = "Level Door|Enter")
	float PushArmLength = 140.f;

	UFUNCTION(BlueprintCallable, Category = "Level Door")
	void StartTransition();

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, Category = "Level Door")
	TObjectPtr<USceneComponent> Root;

	UPROPERTY(VisibleAnywhere, Category = "Level Door")
	TObjectPtr<UBoxComponent> Trigger;

	UPROPERTY(VisibleAnywhere, Category = "Level Door")
	TObjectPtr<UTextRenderComponent> Prompt;

	UFUNCTION()
	void OnTriggerBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnTriggerEnd(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex);

private:
	void FinishTransition();
	void OnInteractPressed();
	void BeginFade();
	void SetHUDPrompt(const FString& Text) const;
	APlayerController* GetLocalPlayerController() const;

	void TickEnter(float DeltaSeconds, APlayerController* PC);
	void SwingDoor(float A);

	float EnterTime = 0.f;
	float StartArmLength = 0.f;
	FVector DoorStart = FVector::ZeroVector;
	FRotator DoorStartRot = FRotator::ZeroRotator;
	FVector EnterDir = FVector::ForwardVector;
	FVector DoorCenter = FVector::ZeroVector;
	FVector DoorWidthAxis = FVector::RightVector;
	FVector HingePoint = FVector::ZeroVector;
	FVector ApproachPoint = FVector::ZeroVector;
	float SwingSign = 1.f;

	struct FDoorLeaf
	{
		TWeakObjectPtr<AActor> Actor;
		FVector Start = FVector::ZeroVector;
		FQuat StartRot = FQuat::Identity;
		FVector Hinge = FVector::ZeroVector;
		FVector OutDir = FVector::ZeroVector;   // along the wall, away from the other leaf
		float SwingSign = 1.f;
	};
	TArray<FDoorLeaf> Leaves;

	int32 EnterPhase = 0;          // 0 approach, 1 push, 2 walk through
	float PhaseTime = 0.f;
	bool bDoorSwing = false;
	bool bFading = false;
	bool bSoundPlayed = false;
	FTimerHandle FadeTimer;

	bool bPlayerInside = false;
	bool bTransitioning = false;
	bool bKeyWasDown = false;
	bool bInputBound = false;
	FTimerHandle TransitionTimer;
};
