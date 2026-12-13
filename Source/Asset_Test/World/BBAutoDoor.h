#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBAutoDoor.generated.h"

class UBoxComponent;
class UStaticMeshComponent;
class USceneComponent;
class USoundBase;

/**
 * Double door that swings open when the player walks into its trigger.
 * The actor's +X axis points to the side the leaves swing toward.
 */
UCLASS()
class ASSET_TEST_API ABBAutoDoor : public AActor
{
	GENERATED_BODY()

public:
	ABBAutoDoor();

	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;

	UFUNCTION(BlueprintCallable, Category = "Door")
	void OpenDoor();

	UFUNCTION(BlueprintCallable, Category = "Door")
	void CloseDoor();

	/** Mesh used for each leaf. Its +X axis is the leaf width, pivot at the hinge edge. */
	UPROPERTY(EditAnywhere, Category = "Door")
	TObjectPtr<UStaticMesh> LeafMesh;

	/** Native width of LeafMesh along its X axis, used to scale the leaves to fill the opening. */
	UPROPERTY(EditAnywhere, Category = "Door")
	float LeafMeshWidth = 140.f;

	UPROPERTY(EditAnywhere, Category = "Door")
	float OpeningWidth = 400.f;

	UPROPERTY(EditAnywhere, Category = "Door")
	float OpenAngle = 100.f;

	/** Fraction of the full swing per second. */
	UPROPERTY(EditAnywhere, Category = "Door")
	float OpenSpeed = 1.2f;

	UPROPERTY(EditAnywhere, Category = "Door")
	bool bStayOpen = true;

	UPROPERTY(EditAnywhere, Category = "Door")
	FVector TriggerExtent = FVector(300.f, 260.f, 150.f);

	UPROPERTY(EditAnywhere, Category = "Door")
	TObjectPtr<USoundBase> OpenSound;

	/**
	 * 2026-12-04: the player pushes the door open. When the player enters the (small) trigger, Leon turns to the door,
	 * plays PushAnim while still stepping forward, and the leaves swing away from him at PushContact.
	 */
	UPROPERTY(EditAnywhere, Category = "Door|Push")
	bool bPushOpen = true;

	UPROPERTY(EditAnywhere, Category = "Door|Push")
	TObjectPtr<class UAnimationAsset> PushAnim;

	UPROPERTY(EditAnywhere, Category = "Door|Push")
	float PushContact = 0.33f;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<USceneComponent> Root;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<USceneComponent> LeftHinge;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<USceneComponent> RightHinge;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UStaticMeshComponent> LeftLeaf;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UStaticMeshComponent> RightLeaf;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UBoxComponent> Trigger;

	UFUNCTION()
	void OnTriggerBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnTriggerEnd(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex);

private:
	void ApplyAlpha();
	bool IsPlayerPawn(const AActor* Actor) const;

	void TickPush(float DeltaSeconds);
	void EndPush();

	float Alpha = 0.f;
	float TargetAlpha = 0.f;
	float SwingSign = 1.f;
	float PushClock = -1.f;      // >= 0 while Leon pushes
	bool bPushOpened = false;
};
