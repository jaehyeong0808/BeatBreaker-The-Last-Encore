// [AI: Claude, ChatGPT] 시작 - 실시간 모니터 화면 액터 코드 초안 생성 후 팀원이 수정
// BeatBreaker live monitor (2026-12-04): Eve's "실시간 연결" shown on a real screen instead of appearing out of nowhere.
// A scene capture in a hidden studio set (an Eve copy, purple light) renders into a texture shown on the screen mesh.
//  - Before OnFlag: screen dark (faint standby glow).
//  - OnFlag: static + noise sound (StaticTime), connect chirp, picture flickers in with a little static left.
//  - OffFlag: glitch, picture tears out, screen goes dark.
// Screen material parameters: Feed (texture), Static (0..1), Brightness (0..1), Glitch (0..1), Time (s).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBLiveMonitor.generated.h"

class UAudioComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class USceneCaptureComponent2D;
class USoundBase;
class UStaticMeshComponent;
class UTextureRenderTarget2D;
class UBBStorySubsystem;

UCLASS()
class ASSET_TEST_API ABBLiveMonitor : public AActor
{
	GENERATED_BODY()

public:
	ABBLiveMonitor();
	virtual void Tick(float DeltaSeconds) override;

	UPROPERTY(EditAnywhere, Category = "Live")
	FName OnFlag;

	UPROPERTY(EditAnywhere, Category = "Live")
	FName OffFlag;

	/** Screen material (M_BB_LiveScreen). */
	UPROPERTY(EditAnywhere, Category = "Live")
	TObjectPtr<UMaterialInterface> ScreenMaterial;

	/** The capture camera is put at this actor's transform (in the studio set). */
	UPROPERTY(EditAnywhere, Category = "Live")
	TObjectPtr<AActor> CameraSpot;

	/** Only these actors are drawn by the capture (the Eve copy, studio props). */
	UPROPERTY(EditAnywhere, Category = "Live")
	TArray<TObjectPtr<AActor>> ShowOnly;

	UPROPERTY(EditAnywhere, Category = "Live")
	float CaptureFOV = 32.f;

	/** Manual exposure of the capture (EV100). */
	UPROPERTY(EditAnywhere, Category = "Live")
	float CaptureExposure = 6.f;

	UPROPERTY(EditAnywhere, Category = "Live")
	FIntPoint Resolution = FIntPoint(640, 360);

	UPROPERTY(EditAnywhere, Category = "Live")
	float StaticTime = 1.4f;

	UPROPERTY(EditAnywhere, Category = "Live")
	TObjectPtr<USoundBase> StaticSound;

	UPROPERTY(EditAnywhere, Category = "Live")
	TObjectPtr<USoundBase> ConnectSound;

	/** Brightness of the standby screen before the link. */
	UPROPERTY(EditAnywhere, Category = "Live")
	float StandbyBrightness = 0.04f;

	/** While live, the link drops as soon as the current story line contains this text (empty = only OffFlag). */
	UPROPERTY(EditAnywhere, Category = "Live")
	FString EndOnLine = TEXT("연결이 끊");

	UFUNCTION(BlueprintCallable, Category = "Live")
	void StartLink();

	UFUNCTION(BlueprintCallable, Category = "Live")
	void EndLink();

	UFUNCTION(BlueprintPure, Category = "Live")
	int32 GetLinkState() const { return LinkState; }

	/** Shown again once the link has ended (the screen cover the link hid), so the monitor looks switched off as before. */
	UPROPERTY(EditAnywhere, Category = "Live")
	TArray<TObjectPtr<AActor>> ShowWhenEnded;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, Category = "Live")
	TObjectPtr<USceneComponent> Root;

	UPROPERTY(VisibleAnywhere, Category = "Live")
	TObjectPtr<UStaticMeshComponent> Screen;

	UPROPERTY(VisibleAnywhere, Category = "Live")
	TObjectPtr<USceneCaptureComponent2D> Capture;

private:
	UBBStorySubsystem* GetStory() const;
	void OnStoryFlagChanged(FName Flag);
	void Apply(float Static, float Brightness, float Glitch);
	void SwitchOff();

	UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> Target;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Mid;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> StaticComp;

	int32 LinkState = 0;   // 0 off, 1 static, 2 live, 3 ending, 4 ended
	float StateTime = 0.f;
	float Clock = 0.f;
};
// [AI] 끝
