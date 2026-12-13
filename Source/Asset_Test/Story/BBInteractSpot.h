// BeatBreaker story: something the player can inspect with F (poster, panel, device, ...).
// The HUD shows "[ F ] PromptText" while the player stands in the trigger box.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Story/BBStoryTypes.h"
#include "BBInteractSpot.generated.h"

class UAnimationAsset;
class UBoxComponent;
class UBBStorySubsystem;

/** Beat performance of a spot (stand-in for the fight system until the real one is in). */
UENUM(BlueprintType)
enum class EBBBeatMode : uint8
{
	None,
	Damage,   // boss health goes down: basic attack 10 / 10 / 15 x (MISS 1.0, GOOD 1.2, PERFECT 1.5)
	Restore   // "기록 복원" progress goes up: MISS +2, GOOD +3, PERFECT +4 (no health: Eve is not an enemy)
};

UCLASS()
class ASSET_TEST_API ABBInteractSpot : public AActor
{
	GENERATED_BODY()

public:
	ABBInteractSpot();
	virtual void OnConstruction(const FTransform& Transform) override;

	UPROPERTY(EditAnywhere, Category = "Story")
	FString PromptText = TEXT("조사하기");

	/** Shown instead of PromptText while RequiredFlags are missing (empty = same as PromptText). */
	UPROPERTY(EditAnywhere, Category = "Story")
	FString LockedPromptText;

	UPROPERTY(EditAnywhere, Category = "Story")
	FVector TriggerExtent = FVector(130.f, 130.f, 120.f);

	/** All of these must be set to use the spot normally. */
	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FName> RequiredFlags;

	/** If true the spot is invisible until RequiredFlags are set. Otherwise LockedLines play. */
	UPROPERTY(EditAnywhere, Category = "Story")
	bool bHideUntilRequired = false;

	UPROPERTY(EditAnywhere, Category = "Story|Locked")
	TArray<FBBLine> LockedLines;

	UPROPERTY(EditAnywhere, Category = "Story|Locked")
	TArray<FName> LockedFlagsToSet;

	UPROPERTY(EditAnywhere, Category = "Story|Locked")
	FString LockedObjective;

	/** The spot disappears once any of these flags is set. */
	UPROPERTY(EditAnywhere, Category = "Story")
	TArray<FName> HideWhenFlags;

	UPROPERTY(EditAnywhere, Category = "Story|Use")
	TArray<FBBLine> Lines;

	UPROPERTY(EditAnywhere, Category = "Story|Use")
	bool bLockPlayer = true;

	UPROPERTY(EditAnywhere, Category = "Story|Use")
	TArray<FName> FlagsToSet;

	/** New objective after the lines (empty = keep the current one). */
	UPROPERTY(EditAnywhere, Category = "Story|Use")
	FString Objective;

	/** If true the spot can be used only once. */
	UPROPERTY(EditAnywhere, Category = "Story|Use")
	bool bOnce = true;

	/** If set, a yes/no choice is shown first. Only "yes" runs the spot; "no" leaves it usable. */
	UPROPERTY(EditAnywhere, Category = "Story|Choice")
	FString ChoiceQuestion;

	UPROPERTY(EditAnywhere, Category = "Story|Choice")
	FString ChoiceYes = TEXT("예");

	UPROPERTY(EditAnywhere, Category = "Story|Choice")
	FString ChoiceNo = TEXT("아니요");

	/** If not None, using the spot starts a beat performance; Lines / FlagsToSet / Objective run when BeatGoal is reached. */
	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	EBBBeatMode BeatMode = EBBBeatMode::None;

	/** Damage: boss health. Restore: points to fill. */
	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	float BeatGoal = 100.f;

	/** Shown at the top centre (e.g. "케인", "기록 복원"). */
	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	FString BeatTitle;

	/** Small text next to the title (e.g. "ECHO 드러머", "1 / 3  ·  파랑"). */
	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	FString BeatSubtitle;

	/** The player turns to face this actor on every attack. */
	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	TObjectPtr<AActor> BeatOpponent;

	/** Player attack animation, started at AttackAnimStart so the strike comes right after the press. */
	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	TObjectPtr<UAnimationAsset> AttackAnim;

	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	float AttackAnimStart = 0.85f;

	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	float AttackAnimRate = 1.5f;

	/** Notice shown once when the progress passes half way (e.g. "동작 신호 일치 — 음성 기록 일부 복원"). */
	UPROPERTY(EditAnywhere, Category = "Story|Beat")
	FString HalfwayToast;

	/** Called by the story system when the beat goal is reached: plays Lines and sets FlagsToSet. */
	void FinishBeat(UBBStorySubsystem* Story);

	bool IsPlayerInside() const { return bPlayerInside; }
	bool IsAvailable(const UBBStorySubsystem* Story) const;
	FString GetPromptText(const UBBStorySubsystem* Story) const;
	void Use(UBBStorySubsystem* Story);
	/** Runs the spot (after the choice was answered "yes", or directly when there is no choice). */
	void ConfirmUse(UBBStorySubsystem* Story);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, Category = "Story")
	TObjectPtr<UBoxComponent> Trigger;

	UFUNCTION()
	void OnTriggerBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnTriggerEnd(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex);

private:
	bool bPlayerInside = false;
	bool bUsed = false;
};
