// BeatBreaker story: a locked passage (door, shutter) that opens or closes on story flags.
// Open when OpenFlag is set; otherwise closed when CloseFlag is set; otherwise bStartsOpen.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBStoryGate.generated.h"

class UBoxComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
class USoundBase;

UCLASS()
class ASSET_TEST_API ABBStoryGate : public AActor
{
	GENERATED_BODY()

public:
	ABBStoryGate();
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaSeconds) override;

	/** Half size of the blocked opening (X = thickness). */
	UPROPERTY(EditAnywhere, Category = "Gate")
	FVector Extent = FVector(12.f, 150.f, 140.f);

	UPROPERTY(EditAnywhere, Category = "Gate")
	bool bStartsOpen = false;

	UPROPERTY(EditAnywhere, Category = "Gate")
	FName OpenFlag;

	UPROPERTY(EditAnywhere, Category = "Gate")
	FName CloseFlag;

	/** Show a visible shutter panel. Without it the gate is an invisible wall. */
	UPROPERTY(EditAnywhere, Category = "Gate")
	bool bShowPanel = true;

	UPROPERTY(EditAnywhere, Category = "Gate")
	FLinearColor PanelColor = FLinearColor(0.08f, 0.09f, 0.1f, 1.f);

	/** Thin glowing strip on the panel: red while locked, green while open. */
	UPROPERTY(EditAnywhere, Category = "Gate")
	bool bShowStatusLight = true;

	UPROPERTY(EditAnywhere, Category = "Gate")
	float MoveTime = 1.2f;

	/** Rolling shutter: opens upwards and comes down from above when it closes (default: sinks into the floor). */
	UPROPERTY(EditAnywhere, Category = "Gate")
	bool bRollUp = false;

	/** (2026-12-12) Sliding door: the panel slides sideways (along local Y) into the wall instead of sinking. */
	UPROPERTY(EditAnywhere, Category = "Gate")
	bool bSlide = false;

	/** With bSlide: two leaves that part in the middle (false: one leaf slides toward SlideSign). */
	UPROPERTY(EditAnywhere, Category = "Gate", meta = (EditCondition = "bSlide"))
	bool bSlidePair = true;

	/** With bSlide and one leaf: +1 slides toward local +Y, -1 toward -Y. */
	UPROPERTY(EditAnywhere, Category = "Gate", meta = (EditCondition = "bSlide"))
	float SlideSign = 1.f;

	/** Heard (2D) when the gate unlocks / starts to open during play. Default: SW_BB_DoorUnlock. */
	UPROPERTY(EditAnywhere, Category = "Gate|Sound")
	TObjectPtr<USoundBase> UnlockSound;

	/** Heard at the gate while it moves (opening or closing). Default: SW_BB_ShutterMove. */
	UPROPERTY(EditAnywhere, Category = "Gate|Sound")
	TObjectPtr<USoundBase> MoveSound;

	UPROPERTY(EditAnywhere, Category = "Gate|Sound")
	float SoundVolume = 1.f;

	UFUNCTION(BlueprintPure, Category = "Gate")
	bool IsOpen() const { return bTargetOpen; }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, Category = "Gate")
	TObjectPtr<USceneComponent> Root;

	UPROPERTY(VisibleAnywhere, Category = "Gate")
	TObjectPtr<UBoxComponent> Blocker;

	UPROPERTY(VisibleAnywhere, Category = "Gate")
	TObjectPtr<UStaticMeshComponent> Panel;

	UPROPERTY(VisibleAnywhere, Category = "Gate")
	TObjectPtr<UStaticMeshComponent> StatusLight;

	/** Second leaf of a sliding pair (hidden otherwise). */
	UPROPERTY(VisibleAnywhere, Category = "Gate")
	TObjectPtr<UStaticMeshComponent> Panel2;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> Panel2MID;

private:
	bool ComputeOpen() const;
	void OnStoryFlagChanged(FName Flag);
	void ApplyAlpha();
	void UpdateStatusColor();

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> PanelMID;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> LightMID;

	bool bTargetOpen = false;
	float Alpha = 0.f; // 0 = closed, 1 = open
};
