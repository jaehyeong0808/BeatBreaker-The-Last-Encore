// BeatBreaker story: plays lines / sets flags / changes the objective when the player walks in.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Story/BBStoryTypes.h"
#include "BBStoryTrigger.generated.h"

class UBoxComponent;

UCLASS()
class ASSET_TEST_API ABBStoryTrigger : public AActor
{
	GENERATED_BODY()

public:
	ABBStoryTrigger();
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(EditAnywhere, Category = "Story")
	FVector TriggerExtent = FVector(200.f, 200.f, 150.f);

	/** Fires only when all of these flags are set. */
	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FName> RequiredFlags;

	/** Does nothing once any of these flags is set. */
	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FName> SkipIfFlags;

	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FBBLine> Lines;

	UPROPERTY(EditAnywhere, Category = "Story")
	bool bLockPlayer = false;

	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FName> FlagsToSet;

	UPROPERTY(EditAnywhere, Category = "Story")
	FString Objective;

	UPROPERTY(EditAnywhere, Category = "Story")
	bool bOnce = true;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, Category = "Story")
	TObjectPtr<UBoxComponent> Trigger;

	UFUNCTION()
	void OnTriggerBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

private:
	void TryFire();
	void OnStoryFlagChanged(FName Flag);

	bool bFired = false;
	bool bPlayerInside = false;
};
