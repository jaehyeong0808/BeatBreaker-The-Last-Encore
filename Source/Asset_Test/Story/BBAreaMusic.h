// BeatBreaker (2026-12-12): background music of one level, by story flag. Place one per level; the story subsystem
// plays it (see UBBStorySubsystem::RegisterAreaMusic): the last entry whose StartFlag is set and StopFlag is not
// wins; the same sound in the next level keeps playing without a restart; fights and staged music fade it out.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BBAreaMusic.generated.h"

class USoundBase;
class UBBStorySubsystem;

USTRUCT(BlueprintType)
struct FBBAreaMusicEntry
{
	GENERATED_BODY()

	/** Plays once this flag is set (None = from the level start). */
	UPROPERTY(EditAnywhere, Category = "Music")
	FName StartFlag;

	/** Fades out once this flag is set (None = never). */
	UPROPERTY(EditAnywhere, Category = "Music")
	FName StopFlag;

	/** A looping sound wave (sound class SC_BB_Music so cutscene lines duck it). */
	UPROPERTY(EditAnywhere, Category = "Music")
	TObjectPtr<USoundBase> Music;

	UPROPERTY(EditAnywhere, Category = "Music")
	float Volume = 0.4f;
};

UCLASS()
class ASSET_TEST_API ABBAreaMusic : public AActor
{
	GENERATED_BODY()

public:
	ABBAreaMusic();

	UPROPERTY(EditAnywhere, Category = "Music")
	TArray<FBBAreaMusicEntry> Entries;

	/** The entry that should play now (nullptr = silence). */
	const FBBAreaMusicEntry* GetActiveEntry(const UBBStorySubsystem* Story) const;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
};
