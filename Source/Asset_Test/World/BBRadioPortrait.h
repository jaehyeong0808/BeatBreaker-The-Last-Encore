// [AI: Claude, ChatGPT] 시작 - 무전 초상 화면 코드 초안 생성 후 팀원이 수정
// Radio call portrait (2026-12-12): a live picture of the person on the other end of the radio, shown by the story HUD
// on the left of the screen while a RADIO line plays and the player keeps walking (comms-window style, like the
// picture-in-picture radio calls of many action games).
// The speaker is a stand-in figure in a small set far under the map (it holds a radio prop); this actor's scene capture
// films it only while a call is up. Talking: radio at the mouth. Listening (the other side speaks): radio lowered.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBRadioPortrait.generated.h"

class USceneCaptureComponent2D;
class UTextureRenderTarget2D;
class UAnimationAsset;

UCLASS()
class ASSET_TEST_API ABBRadioPortrait : public AActor
{
	GENERATED_BODY()

public:
	ABBRadioPortrait();

	/** Line speaker this portrait belongs to (e.g. "케인"). */
	UPROPERTY(EditAnywhere, Category = "Radio")
	FString Speaker;

	/** Only these are filmed (the figure, its radio, the backdrop). */
	UPROPERTY(EditAnywhere, Category = "Radio")
	TArray<TObjectPtr<AActor>> ShowOnly;

	/** The skeletal stand-in that talks. */
	UPROPERTY(EditAnywhere, Category = "Radio")
	TObjectPtr<AActor> Figure;

	UPROPERTY(EditAnywhere, Category = "Radio")
	TObjectPtr<UAnimationAsset> TalkAnim;

	UPROPERTY(EditAnywhere, Category = "Radio")
	TObjectPtr<UAnimationAsset> ListenAnim;

	UPROPERTY(EditAnywhere, Category = "Radio")
	FIntPoint Resolution = FIntPoint(400, 480);

	UPROPERTY(EditAnywhere, Category = "Radio")
	float CaptureFOV = 26.f;

	UPROPERTY(EditAnywhere, Category = "Radio")
	float CaptureExposure = 0.f;

	/** Call up / down; bTalking = this speaker has the line (else listening). */
	void SetCallState(bool bActive, bool bTalking);
	UTextureRenderTarget2D* GetTarget() const { return Target; }

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, Category = "Radio")
	TObjectPtr<USceneCaptureComponent2D> Capture;

	UPROPERTY(Transient)
	TObjectPtr<UTextureRenderTarget2D> Target;

	bool bActive = false;
	int32 AnimState = -1;   // 0 listen, 1 talk
};
// [AI] 끝
