// [AI: Claude, ChatGPT] 시작 - 박자 판정·콤보·회피·BREAK 게이지·상대 패턴 등 박자 전투 코드 초안 생성 후 팀원이 수치·동작 수정
// BeatBreaker beat fight (2026-12-04): replaces the stand-in "beat performance" of a spot with a real fight on the music.
//  - Start: a staged intro (camera shots on the beat, name card, the opponent's taunt), then a 4-beat count-in
//    (drum-stick clicks, "4 3 2 1", BREAK) and control comes back on a downbeat. A retry uses only the count-in.
//  - Every opponent attack is announced (red ring that closes in on the strike beat + drum hit on each prep beat)
//    and lands exactly on a beat. Shockwaves run along the floor (jump over them), zones blow up after 3 beats.
//  - Player: left mouse = attack (the impact is put on the nearest beat, so a well-timed press hits on the beat).
//    Every press is judged PERFECT / GOOD / BAD / MISS. Four presses in a row on the beat = 4-beat combo, the 4th is a
//    FINISHER (spin kick). Right mouse = dodge (dash with i-frames, echo counter on a just dodge), Space = jump.
//  - (2026-12-05 v2) No Q/E/R cooldown skills any more: hits fill the BREAK gauge (more for PERFECT, finishers, echo
//    counters). Full gauge + Q = BEAT BREAK: Leon dashes in, the opponent is stunned and four rings appear one after
//    another on its body (head, chest, hand, foot), each closing in on the next beat with the key to press inside
//    (LMB / RMB / LMB / Q). Each ring is judged; four PERFECTs = FULL BREAK.
//  - Score: judge points x combo multiplier, finishers, just dodges, counters, break notes. At the end a "공연 평가"
//    result: rank S..D from the accuracy (a hit taken counts as a missed note), judge counts, max combo.
//  - Damage mode (Kane, the robot): opponent health, sections end at health thresholds (music + pattern change).
//    Restore mode (Eve): no health, "기록 복원" progress per section, checked at the end of each music loop.
//  - Arena lights pulse with the beat; hits flash the light, the screen and the opponent.
// Numbers follow BeatBreaker_흐름.txt (start values).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CollisionQueryParams.h"
#include "Story/BBStoryTypes.h"
#include "BBBeatFight.generated.h"

class UAnimationAsset;
class UAudioComponent;
class UCapsuleComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UNiagaraSystem;
class UPointLightComponent;
class USkeletalMeshComponent;
class USoundBase;
class UStaticMeshComponent;
class UBBFightHUD;
class UBBStorySubsystem;
class ACharacter;
class APlayerController;
class ULightComponent;
class UCameraShakeBase;

UENUM(BlueprintType)
enum class EBBFightMode : uint8
{
	Damage,   // opponent health (Kane, practice robot)
	Restore   // "기록 복원" progress, no health (Eve)
};

UENUM(BlueprintType)
enum class EBBFightMove : uint8
{
	Strike,     // prep 2 -> 1 hit -> gap 3          (K1 / E1 / robot)
	Double,     // prep 2 -> 2 hits 1 beat apart -> gap 3 (K2 / E2)
	Shockwave,  // prep 3 -> ring along the floor -> gap 4 (K3 / S1). Jump over it or dodge through it.
	Teleport,   // prep 2 (purple mark beside / behind the player) -> blink there -> 1 hit -> gap 3 (E3)
	Zone,       // big area marked red for 3 beats -> blows up (S2). Walk out of it.
	Rush        // half-beat flurry: prep 2 -> 3 hits half a beat apart -> gap 3 (Kane phase 2, faster song)
};

USTRUCT(BlueprintType)
struct FBBFightSection
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	FString Label;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	TObjectPtr<USoundBase> Music;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float MusicVolume = 0.8f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float Bpm = 120.f;

	/** Track time of a downbeat (bar start). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float FirstBeat = 0.f;

	/** Track time where this section starts (intro / count-in included). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float MusicStart = 0.f;

	/** Loop: when the track reaches LoopEnd it jumps back to LoopStart (both on bar lines). LoopEnd <= LoopStart = no loop. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float LoopStart = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float LoopEnd = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	TArray<EBBFightMove> Pattern;

	/** Moves follow each other without gaps; only the last move of the pattern has a 4-beat gap (Kane phase 2). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	bool bChain = false;

	/** Damage mode: the section ends when health fraction <= this (0 = end of the fight). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float EndHealthFraction = 0.f;

	/** Restore mode: progress needed (checked at the end of a music loop). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float Goal = 100.f;

	/** Light color of the section (pulse light, rings). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	FLinearColor Color = FLinearColor(1.f, 0.15f, 0.1f, 1.f);

	/** Big text when the section starts (e.g. "PHASE 2"). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	FString Banner;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	FName FlagOnStart;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	FName FlagOnDone;

	/** (2026-12-13) Set the first time the player gains record progress in this section (first hit or dodge), e.g. Eve's "첫 번째 기록이 맞아 들어가고 있어". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	FName FlagOnFirstProgress;

	/** Arena lights of this section (pulse on the beat). Empty = the fight's ArenaLights. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	TArray<TObjectPtr<AActor>> Lights;

	/**
	 * (2026-12-05) Kane's drums laid over the song so the beat can be heard clearly (흐름: "드럼 효과음을 곡 위에 얹어"):
	 * 0 = none, 1 = kick on every beat, 2 = + snare on 2 and 4, 3 = + closed hat on the off-beats.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	int32 DrumLayer = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Section")
	float DrumVolume = 0.5f;
};

UCLASS()
class ASSET_TEST_API ABBBeatFight : public AActor
{
	GENERATED_BODY()

public:
	ABBBeatFight();
	virtual void Tick(float DeltaSeconds) override;

	// ---------------- Story ----------------
	UPROPERTY(EditAnywhere, Category = "Fight")
	FName StartFlag;

	/** Set when the fight is won (after the finishing beat). */
	UPROPERTY(EditAnywhere, Category = "Fight")
	TArray<FName> DoneFlags;

	UPROPERTY(EditAnywhere, Category = "Fight")
	FString Objective;

	UPROPERTY(EditAnywhere, Category = "Fight")
	EBBFightMode Mode = EBBFightMode::Damage;

	UPROPERTY(EditAnywhere, Category = "Fight")
	TArray<FBBFightSection> Sections;

	// ---------------- Opponent ----------------
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	TObjectPtr<AActor> Opponent;

	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	FString OpponentName = TEXT("케인");

	/** Small line of the name card, e.g. "ECHO 드러머". */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	FString OpponentTitle;

	/** Big latin name of the name card, e.g. "KANE". */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	FString OpponentCardName;

	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float OpponentHealth = 2500.f;

	/** Where the opponent stands when the fight (or a retry) starts. Empty = where it is. */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	TObjectPtr<AActor> OpponentStart;

	/** Where the player stands when the fight (or a retry) starts. */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	TObjectPtr<AActor> PlayerStart;

	/** The opponent stays inside this radius around the fight actor. */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float ArenaRadius = 650.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float OpponentReach = 230.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float OpponentSpeed = 420.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float StrikeDamage = 12.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float WaveDamage = 10.f;

	/** Eve: teleports / afterimages are purple. */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	FLinearColor OpponentColor = FLinearColor(1.f, 0.2f, 0.1f, 1.f);

	/** Extra beats of rest after each move (not in chained sections): room for Leon to answer (Eve's rehearsal). */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float ExtraGapBeats = 0.f;

	/** Radius of the red zone (S2). It is placed where Leon stands when it appears and does not follow him. */
	UPROPERTY(EditAnywhere, Category = "Fight|Opponent")
	float ZoneRadius = 380.f;

	/** Restore mode: played when Leon's blow lands while she is not attacking ("받아내는 동작", a stage partner). */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentReceive;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentReceiveRate = 1.3f;

	/**
	 * (2026-12-13) Hit reactions, both modes: played on whoever was hit when Leon's blow lands and they are not in an attack.
	 * A random one each time, never the same twice in a row; during the R flurry every blow restarts a short sharp one.
	 * Empty = the old behaviour (OpponentReceive, Restore mode only).
	 */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TArray<TObjectPtr<UAnimationAsset>> OpponentHitReacts;

	/** Big blows (4th combo hit, E, counters, the last R blow). Empty = a random OpponentHitReacts. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentHitHeavy;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentHitReactRate = 1.15f;

	// ---------------- 2 vs 1 (the finale, 2026-12-06) ----------------
	// A second performer. The two take turns: after each move of the pattern the attacker and the partner swap
	// (pattern entries 0, 2, 4... = Opponent, 1, 3, 5... = Partner; keep the pattern length even). The one waiting
	// circles to Leon's side (PartnerFlankDistance) so the blows come from both sides, like a staged 2-on-1 bout.
	// Each performer keeps its own moves: the Partner* animations / colour are swapped in with it.
	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	TObjectPtr<AActor> Partner;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	TObjectPtr<AActor> PartnerStart;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	FLinearColor PartnerColor = FLinearColor(1.f, 0.16f, 0.08f, 1.f);

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	float PartnerFlankDistance = 420.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	TObjectPtr<UAnimationAsset> PartnerStrike;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	float PartnerStrikeHit = 0.97f;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	TObjectPtr<UAnimationAsset> PartnerStrike2;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	float PartnerStrike2Hit = 0.5f;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	TObjectPtr<UAnimationAsset> PartnerSlam;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	float PartnerSlamHit = 1.2f;

	UPROPERTY(EditAnywhere, Category = "Fight|Partner")
	TObjectPtr<UAnimationAsset> PartnerReceive;

	/** A show, not a test (the finale, 흐름: 패배 조건 없음): hits still count against the rank, but Leon never goes down. */
	UPROPERTY(EditAnywhere, Category = "Fight")
	bool bNoDefeat = false;

	// Kane's drum layer (see FBBFightSection::DrumLayer).
	UPROPERTY(EditAnywhere, Category = "Fight|Look")
	TObjectPtr<USoundBase> DrumKick;

	UPROPERTY(EditAnywhere, Category = "Fight|Look")
	TObjectPtr<USoundBase> DrumSnare;

	UPROPERTY(EditAnywhere, Category = "Fight|Look")
	TObjectPtr<USoundBase> DrumHat;

	// ---------------- Intro ----------------
	/** Camera actors shown one after another during the intro (IntroShotBeats each). */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	TArray<TObjectPtr<AActor>> IntroShots;

	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	int32 IntroShotBeats = 4;

	/** Who counts in (shown with the count): "케인의 스틱". */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	FString CountLabel = TEXT("COUNT");

	/** (2026-12-13) Camera held during the 1-2-3-4 count (first start only; retries count from the player view). Empty = player view. */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	TObjectPtr<AActor> CountShot;

	/** Someone who counts in on screen (Kane clicking his sticks). CountAnim is timed so its hits land on the four count beats. */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	TObjectPtr<AActor> CountActor;

	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	TObjectPtr<UAnimationAsset> CountAnim;

	/** Time of the first hit in CountAnim (s, at rate 1). */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	float CountAnimFirstHit = 0.5f;

	/** Time between two hits in CountAnim (s, at rate 1): the play rate becomes HitPeriod / beat length. */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	float CountAnimHitPeriod = 0.5f;

	/** Played (looping) on CountActor when the fight starts (Kane back to drumming). */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	TObjectPtr<UAnimationAsset> CountActorAfter;

	/** Sound of each count beat (a real stick click). Empty = the built-in click. */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	TObjectPtr<USoundBase> CountClick;

	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	float CountClickVolume = 1.f;

	/** Text at the moment control comes back. */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	FString GoText = TEXT("BREAK!");

	/** Beat label of the beat guide. */
	UPROPERTY(EditAnywhere, Category = "Fight|Intro")
	FString BeatLabel;

	// ---------------- Look ----------------
	UPROPERTY(EditAnywhere, Category = "Fight|Look")
	TArray<TObjectPtr<AActor>> ArenaLights;

	/** How strongly lights pulse on the beat (0 = steady). */
	UPROPERTY(EditAnywhere, Category = "Fight|Look")
	float LightPulse = 0.7f;

	// ---------------- Animations ----------------
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TArray<TObjectPtr<UAnimationAsset>> PlayerCombo;

	/** Contact time (seconds into each PlayerCombo anim). */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TArray<float> PlayerComboHit;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerDash;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerHurt;

	/** Seconds into PlayerHurt where the reaction starts (e.g. the shove victim anim). */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float PlayerHurtStart = 0.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerSkillQ;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float PlayerSkillQHit = 0.73f;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerSkillE;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float PlayerSkillEHit = 0.9f;

	/** Leon's fighting stance during the intro. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerStance;

	// ---- Team Leon set (2026-12-07): finisher, dodges by direction, death ----
	/** 4th hit of the 4-beat combo and the Q note of a BEAT BREAK. Empty = PlayerSkillE. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerFinisher;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float PlayerFinisherHit = 1.067f;

	/** Dodge anims by direction (relative to the opponent; Leon keeps facing it). Empty = PlayerDash, turned to the dash. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerDodgeFwd;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerDodgeBack;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerDodgeLeft;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerDodgeRight;

	/** Start / rate of the directional dodge anims (their travel is ~0.2..0.85 s; the dash itself lasts 0.22 s). */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float PlayerDodgeStart = 0.15f;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float PlayerDodgeRate = 2.6f;

	/** Leon goes down (health 0). Holds its last frame. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> PlayerDeath;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float PlayerDeathStart = 0.3f;

	// ---- Skills (2026-12-07): E spin kick (cooldown), R ENCORE (ultimate, charged by 3 beat breaks) ----
	/**
	 * (2026-12-07 home) E is off: it was a second kick next to the 4-beat finisher with its own cooldown, outside the
	 * rhythm loop (attack - dodge/counter - Q - R). Turn on to bring the spin kick back.
	 */
	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	bool bEnableSkillE = false;

	/** E = PlayerSkillE / PlayerSkillEHit, judged on the beat like an attack. */
	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	float SkillECooldown = 10.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	float SkillEDamage = 35.f;

	/** A PERFECT basic attack takes this much off the E cooldown. */
	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	float PerfectCooldownCut = 0.5f;

	/** Beat breaks needed IN THIS FIGHT before R is ready; using R spends the charge (3 more breaks for the next one). */
	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	int32 UltimateBreaksNeeded = 3;

	/** R ENCORE: after the Q note of a break, a big R ring; R on its beat = a flurry with every blow on the beat. */
	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	TObjectPtr<UAnimationAsset> PlayerEncore;

	/** Contact times in PlayerEncore, one per blow. */
	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	TArray<float> PlayerEncoreHits;

	/** Beats after the R press on which the blows land (same count as PlayerEncoreHits; the last one is the big one). */
	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	TArray<float> EncoreBeats;

	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	float EncoreHitDamage = 12.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Skill")
	float EncoreFinalDamage = 45.f;

	// ---- Kane's takedown (2026-12-07): when Leon goes down, the opponent takes him to the floor (paired anims) ----
	UPROPERTY(EditAnywhere, Category = "Fight|Takedown")
	TObjectPtr<UAnimationAsset> OpponentTakedown;

	UPROPERTY(EditAnywhere, Category = "Fight|Takedown")
	TObjectPtr<UAnimationAsset> PlayerTakedownVictim;

	/** Leon is placed this far in front of the opponent's mesh, facing it (the pair's authored spacing). */
	UPROPERTY(EditAnywhere, Category = "Fight|Takedown")
	float TakedownDistance = 150.f;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentIdle;

	/**
	 * (2026-12-07 home) Steps of the opponents (and the 2v1 partner) when they move between moves: forward / back /
	 * left / right relative to where they face. Played (rate matched to the speed) instead of sliding in the stance.
	 * Empty = loaded by skeleton (Mixamo walk set for Leon's skeleton, UE mannequin walk set for the robot).
	 */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TArray<TObjectPtr<UAnimationAsset>> OpponentSteps;

	/** Speed (cm/s) at which OpponentSteps play at rate 1. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentStepSpeed = 150.f;

	/** (2026-12-08) Jog set (fwd / back / left / right) used above about 250 cm/s; empty = loaded by skeleton. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TArray<TObjectPtr<UAnimationAsset>> OpponentJogs;

	/** Speed (cm/s) at which OpponentJogs play at rate 1. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentJogSpeed = 360.f;

	/** Played once during the intro (taunt / warm-up). */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentTaunt;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentStrike;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentStrikeHit = 0.97f;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentStrike2;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentStrike2Hit = 0.47f;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentSlam;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentSlamHit = 1.2f;

	/** End of the fight (Kane exhausted). Holds its last frame. */
	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	TObjectPtr<UAnimationAsset> OpponentDefeat;

	UPROPERTY(EditAnywhere, Category = "Fight|Anim")
	float OpponentDefeatStart = 0.f;

	// ---------------- Echo counter (2026-12-05) ----------------
	// A dodge pressed on the opponent's strike beat (JustWindow before it, LateWindow after it) is a JUST dodge:
	// an echo (cyan afterimage) of Leon stays where the blow came, and on the NEXT beat Leon - and from ECHO x2 on
	// the echo too, from the other side - counter automatically (no further input). Consecutive just dodges without
	// being hit stack ECHO x1..x3 (damage x1 / x1.5 / x2). No right-click = never a dodge or a counter
	// (being invulnerable after a hit or during the encore does not count).

	/** Leon's counter move (played so its contact frame lands on the next beat). Empty = PlayerSkillE. */
	UPROPERTY(EditAnywhere, Category = "Fight|Counter")
	TObjectPtr<UAnimationAsset> PlayerCounter;

	UPROPERTY(EditAnywhere, Category = "Fight|Counter")
	float PlayerCounterHit = 0.967f;

	UPROPERTY(EditAnywhere, Category = "Fight|Counter")
	float CounterDamage = 30.f;

	/** Seconds before a strike in which a right-click counts as a just dodge. */
	UPROPERTY(EditAnywhere, Category = "Fight|Counter")
	float JustWindow = 0.15f;

	/** Seconds after a strike in which a (late) right-click still avoids it and counts as just. */
	UPROPERTY(EditAnywhere, Category = "Fight|Counter")
	float LateWindow = 0.07f;

	// ---------------- Tutorial (practice robot, 2026-12-05 v2) ----------------
	// Each step first EXPLAINS (big card, the robot stands still, nothing counts) and then lets the player PRACTISE.
	// Steps: 0 basic attack x4 -> 1 attack on the beat x6 (beat guide appears, metronome clicks on the beat while it is
	// explained) -> 2 4-beat combo: 2 finishers -> 3 the robot strikes: dodge x3 (echo counter) -> 4 fill the BREAK gauge
	// -> 5 BEAT BREAK x1 -> 6 knock it down (robot strikes again) -> result.
	// The robot only attacks in steps 3 and 6 (practice part). Until step 6 its health stays above TutorialHealthFloor.
	// A retry resumes the step where Leon went down (without the explanation).
	UPROPERTY(EditAnywhere, Category = "Fight|Tutorial")
	bool bTutorial = false;

	/** Played once during the attack practice, after TutorialEchoHit connected hits (the monitor event). */
	UPROPERTY(EditAnywhere, Category = "Fight|Tutorial")
	TArray<FBBLine> TutorialEchoLines;

	UPROPERTY(EditAnywhere, Category = "Fight|Tutorial")
	int32 TutorialEchoHit = 3;

	/** Big wall screen comparing Rion's moves with the accident-day signal (fed with hits and the match). Optional. */
	UPROPERTY(EditAnywhere, Category = "Fight|Tutorial")
	TObjectPtr<class ABBSyncScreen> SyncScreen;

	/** Fraction of the robot's health it keeps until the skills have been taught. */
	UPROPERTY(EditAnywhere, Category = "Fight|Tutorial")
	float TutorialHealthFloor = 0.15f;

	// ---------------- Tests ----------------
	UFUNCTION(BlueprintCallable, Category = "Fight")
	void StartFight();

	/** Skips the intro / count-in (tests). */
	UFUNCTION(BlueprintCallable, Category = "Fight")
	void SkipIntro();

	UFUNCTION(BlueprintCallable, Category = "Fight")
	void PressAttack() { bInjectAttack = true; }

	UFUNCTION(BlueprintCallable, Category = "Fight")
	void PressDodge() { bInjectDodge = true; }

	/** 0 = Q (BEAT BREAK), 1 = E (spin kick), 2 = R (ENCORE note). */
	UFUNCTION(BlueprintCallable, Category = "Fight")
	void PressSkill(int32 Index) { InjectSkill = Index; }

	/** Tests: unlock R (sets the break flags) or lock it again. */
	UFUNCTION(BlueprintCallable, Category = "Fight")
	void SetUltimateUnlocked(bool bUnlocked);

	UFUNCTION(BlueprintPure, Category = "Fight")
	bool IsUltimateUnlocked() const;

	/** Beat breaks counted for the R unlock (0..UltimateBreaksNeeded). */
	UFUNCTION(BlueprintPure, Category = "Fight")
	int32 GetBreaksUsed() const;

	UFUNCTION(BlueprintPure, Category = "Fight")
	bool IsEncoreRunning() const { return bEncoreActive; }

	/** (2026-12-08) Seconds since R was revealed (big R key stamp on the HUD), -1 = none. */
	UFUNCTION(BlueprintPure, Category = "Fight")
	float GetUltRevealAge() const { return UltRevealAt < 0.0 ? -1.f : static_cast<float>(Clock() - UltRevealAt); }

	/** Seconds since R was pressed outside a BEAT BREAK (the HUD R key shakes), -1 = none. */
	float GetUltPokeAge() const { return UltPokeAt < 0.0 ? -1.f : static_cast<float>(Clock() - UltPokeAt); }

	/** Tests: right-click as a break-note key (same as PressDodge outside a break). */
	UFUNCTION(BlueprintCallable, Category = "Fight")
	void PressConfirm() { bInjectConfirm = true; }

	UFUNCTION(BlueprintPure, Category = "Fight")
	float GetBreakGaugeValue() const { return BreakGauge; }

	UFUNCTION(BlueprintPure, Category = "Fight")
	bool IsBreakRunning() const { return bBreakActive; }

	/** Tests: the key of the next break note ("LMB" / "RMB" / "Q") and seconds until its beat (-1 = none). */
	UFUNCTION(BlueprintPure, Category = "Fight")
	FString GetNextBreakKey() const;

	UFUNCTION(BlueprintPure, Category = "Fight")
	float GetTimeToNextBreakNote() const;

	UFUNCTION(BlueprintPure, Category = "Fight")
	int32 GetScoreValue() const { return Score; }

	/** Tests: 0 = the step is being explained, 1 = practice. */
	UFUNCTION(BlueprintPure, Category = "Fight")
	int32 GetTutorialPhase() const { return TutPhase; }

	UFUNCTION(BlueprintPure, Category = "Fight")
	FString GetRankValue() const { return Rank; }

	/** Ends the fight as won (tests / Tab). */
	UFUNCTION(BlueprintCallable, Category = "Fight")
	void ForceWin();

	UFUNCTION(BlueprintPure, Category = "Fight")
	FString GetStateName() const;

	UFUNCTION(BlueprintPure, Category = "Fight")
	float GetPlayerHealth() const { return PlayerHP; }

	UFUNCTION(BlueprintPure, Category = "Fight")
	float GetOpponentHealthValue() const { return OppHP; }

	UFUNCTION(BlueprintPure, Category = "Fight")
	int32 GetSectionIndex() const { return SectionIndex; }

	/** Tests: seconds until the next opponent strike (-1 = none planned). */
	UFUNCTION(BlueprintPure, Category = "Fight")
	float GetTimeToNextStrike() const;

	/** Tests: tutorial stage (-1 = not a tutorial / not started), echo stack. */
	UFUNCTION(BlueprintPure, Category = "Fight")
	int32 GetTutorialStage() const { return TutStage; }

	UFUNCTION(BlueprintPure, Category = "Fight")
	int32 GetEchoStackValue() const { return EchoStack; }

	// ---------------- HUD queries ----------------
	enum class EState : uint8 { Idle, Intro, Count, Fight, Down, Retry, Won, Done };
	EState GetState() const { return State; }
	/** (2026-12-12) Its music plays (area music stays away). */
	bool IsMusicPlaying() const;
	float GetPlayerHealthFraction() const { return PlayerHP / FMath::Max(PlayerMaxHP, 1.f); }
	float GetOpponentFraction() const;
	float GetSectionProgressFraction() const;
	int32 GetSectionCount() const { return Sections.Num(); }
	const FBBFightSection* GetSection() const { return Sections.IsValidIndex(SectionIndex) ? &Sections[SectionIndex] : nullptr; }
	float GetCooldownFraction(int32 Skill) const;   // 0 = ready
	float GetCooldownRemaining(int32 Skill) const;
	float GetSkillFlash(int32 Skill) const { return Skill >= 0 && Skill < 3 ? SkillFlash[Skill] : 0.f; }
	int32 GetCombo() const { return Combo; }
	bool IsFightUIVisible() const { return State != EState::Idle && State != EState::Done; }
	int32 GetEchoStack() const { return EchoStack; }
	/** 1 right after a just dodge / counter hit, decays (HUD flash of the echo pips). */
	float EchoFlash = 0.f;

	/** Tutorial cue card for the HUD: what to press, how many times, results of the beat practice. */
	struct FTutorialCard
	{
		FString Step;                 // "REHEARSAL 1 / 7"
		FString Title;                // "기본 공격"
		FString Hint;                 // one line under the title (practice card)
		FString Body;                 // explanation (several lines)
		TArray<FString> Keys;         // key caps: "LMB", "RMB", "Q", ...
		int32 Count = 0;
		int32 Goal = 0;
		TArray<int32> Dots;           // beat practice: 0 perfect, 1 good, 2 bad, 3 miss per attempt
		float DoneAge = -1.f;         // >= 0: stage finished this long ago
		float Age = 0.f;              // seconds since the stage began
		bool bExplain = false;        // the step is being explained (big card)
		float ExplainFrac = 0.f;      // 0..1 of the explanation time
		bool bGaugeStep = false;      // shows the gauge percentage instead of a count
	};
	bool GetTutorialCard(FTutorialCard& Out) const;

	/** BREAK gauge 0..1 and whether Q can be used now. */
	float GetBreakGauge() const { return BreakGauge; }
	bool IsBreakReady() const { return BreakGauge >= 1.f && !bBreakActive; }
	bool IsBreakActive() const { return bBreakActive; }
	/** 0 dodge, 1 Q, 2 R: open yet (tutorial steps)? */
	bool IsTaughtForHUD(int32 What) const { return IsTaught(What); }
	float BreakFlash = 0.f;          // 1 when the gauge gets full / a break starts, decays

	/** Break notes for the HUD (rings on the opponent's body). */
	struct FBreakNoteView
	{
		FVector World = FVector::ZeroVector;
		FString Key;                  // "LMB" / "RMB" / "Q"
		float BeatsLeft = 0.f;        // until the note's beat (negative = past)
		int32 Judge = -1;             // -1 not yet, 0 perfect .. 3 miss
		float JudgeAge = 0.f;
		bool bFinal = false;
		bool bUltimate = false;       // the R ENCORE note (big, centre)
	};
	bool GetBreakNotes(TArray<FBreakNoteView>& Out) const;

	/** Score / result. */
	struct FScoreView
	{
		int32 Score = 0;
		int32 Counts[4] = { 0, 0, 0, 0 };   // perfect, good, bad, miss
		int32 MaxCombo = 0;
		int32 Just = 0;
		int32 Hurt = 0;
		float Accuracy = 0.f;
		FString Rank;
		float ResultAge = -1.f;             // >= 0 while the result is shown
	};
	FScoreView GetScoreView() const;
	float ScorePop = 0.f;            // 1 when points are added, decays

	/** Center text (count, banners): text + age in seconds. */
	FString CenterText;
	FString CenterSub;
	float CenterAge = 99.f;
	FLinearColor CenterColor = FLinearColor::White;
	bool bCenterBig = true;
	float NameCardAge = -1.f;
	float FlashAge = 99.f;
	FLinearColor FlashColor = FLinearColor::White;
	float FlashStrength = 0.f;
	float HurtAge = 99.f;
	float BeatPulse = 0.f;      // 1 on a beat, decays
	bool bDownbeatPulse = false;
	FString RetryHint;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<USceneComponent> Root;

	/** Ring closing in on the strike beat (telegraph). */
	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<UStaticMeshComponent> TelegraphRing;

	/** Expanding shockwave ring. */
	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<UStaticMeshComponent> WaveRing;

	/** Danger zone disc (S2) / teleport mark. */
	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<UStaticMeshComponent> ZoneDisc;

	/** Blue ring from Leon on PERFECT hits / encore. */
	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<UStaticMeshComponent> PlayerWave;

	/** (2026-12-07) Visual-only burst ring: the teleport landing / teleport strike (no damage of its own). */
	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<UStaticMeshComponent> BlastRing;

	/** Flash light over the arena (hits, beats). */
	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<UPointLightComponent> HitLight;

	/** Keeps the player from walking through the (collision-less) stand-in. */
	UPROPERTY(VisibleAnywhere, Category = "Fight")
	TObjectPtr<UCapsuleComponent> OpponentBlocker;

private:
	struct FPlannedMove
	{
		EBBFightMove Move = EBBFightMove::Strike;
		double StartBeat = 0.0;
		TArray<double> StrikeBeats;
		TArray<bool> StrikeDone;
		TArray<bool> AnimStarted;
		double EndBeat = 0.0;
		FVector Target = FVector::ZeroVector;
		bool bTeleported = false;
		int32 TelegraphTicks = -1;
	};

	struct FPendingHit
	{
		double Time = 0.0;          // clock time of the impact
		float Damage = 0.f;
		float Points = 0.f;
		int32 Judge = 0;            // 0 perfect, 1 good, 2 miss (EBBBeatJudge - 1)
		bool bSkill = false;
		bool bBig = false;
		bool bDone = false;
		int32 Kind = 0;             // 0 basic, 1 Q, 2 E, 3 encore, 4 echo counter
		int32 Chain = 0;            // basic: step of the 3-hit chain
	};

	// echo counter
	void JustDodge(bool bLate);
	void StartCounterMove();
	void ShowEchoGhost(const FVector& Where, const FRotator& MeshRot);
	void TickEchoGhost(float Dt);
	// tutorial
	void TutorialBegin(int32 Stage, bool bExplain = true);
	void TutorialStartPractice();
	void TutorialProgress(int32 Stage, int32 Add = 1, int32 Dot = -1);
	void TutorialTick(float Dt);
	bool TutorialRobotAttacks() const;
	// beat break / gauge / score
	void AddGauge(float Amount);
	void StartBreak();
	void TickBreak(float Dt);
	void JudgeBreakNote(int32 Index, const FString& Key);
	void EndBreak();
	FVector BreakNoteWorld(int32 Bone) const;
	void AddScore(int32 Points, bool bUseCombo);
	void CountJudge(int32 Judge);
	void ComputeRank();
	static int32 JudgeOf(float Offset);
	// input locks (UE counts SetIgnoreMoveInput calls: keep exactly one lock of our own)
	void LockMove(bool bLock);
	void LockLook(bool bLock);

	UBBStorySubsystem* GetStory() const;
	ACharacter* GetPlayer() const;
	APlayerController* GetPC() const;
	void OnStoryFlagChanged(FName Flag);
	void LoadDefaults();

	void BeginSection(int32 Index, bool bFromRetry);
	void StartMusicAt(float TrackTime);
	void TickMusic();
	double Clock() const;
	double BeatNow() const;
	double BeatToClock(double Beat) const;

	void TickIntro(float Dt);
	void TickCount(float Dt);
	void BeginCount(bool bShort);
	void TickFight(float Dt);
	void TickOpponent(float Dt, double Beat);
	void PlanNextMove(double FromBeat);
	void ResolveStrike(FPlannedMove& M, int32 StrikeIndex);
	void TickPlayer(float Dt);
	void TickFightCamera(float Dt);
	void TickEffects(float Dt);
	void TickLights(float Dt, double Beat);

	void DoAttack(int32 Kind);   // 0 basic, 1 Q, 2 E
	void DoSkillE();
	void StartEncore(double RBeat);
	void TickEncore();
	void CountBreakForUltimate();
	/** Big moves (finisher, E): the impact goes on the NEXT beat so the whole wind-up can play, then a natural follow-through. */
	double PlayBigMove(UAnimationAsset* Anim, float Hit, double ImpactClock);
	/** Tutorial: may this be used yet (0 dodge, 1 Q break, 2 R)? Outside the tutorial everything is open. */
	bool IsTaught(int32 What) const;
	void NotTaughtYet(int32 What);
	// opponent steps
	void TickOpponentSteps(AActor* Actor, const FVector& HipsOffset, FVector& LastPos, FVector& Vel, int32& StepAnim, float Dt, bool bFree);
	UAnimationAsset* StepAnimFor(AActor* Actor, int32 Dir) const;
	FVector OppLastPos = FVector::ZeroVector;       // logical (hips-lock offset removed) position last tick
	FVector PartnerLastPos = FVector::ZeroVector;
	int32 OppStepAnim = -1;             // -1 = stance, 0..3 = which step anim plays
	int32 PartnerStepAnim = -1;
	FVector OppStepVel = FVector::ZeroVector;       // smoothed ground velocity
	FVector PartnerStepVel = FVector::ZeroVector;
	UPROPERTY(Transient) TArray<TObjectPtr<UAnimationAsset>> StepsLeonSkel;
	UPROPERTY(Transient) TArray<TObjectPtr<UAnimationAsset>> StepsMannequin;
	UPROPERTY(Transient) TArray<TObjectPtr<UAnimationAsset>> JogsLeonSkel;
	UPROPERTY(Transient) TArray<TObjectPtr<UAnimationAsset>> JogsMannequin;
	// R charge (per fight)
	int32 BreakCharges = 0;
	double UltRevealAt = -1.0;
	double UltPokeAt = -1.0;
	// big-move follow-through: play rate switches at the impact
	double PlayerRateSwitchClock = -1.0;
	float PlayerRateAfter = 1.f;
	// Eve: the record of a section is complete -> next section on the next bar
	double RestoreAdvanceBeat = -1.0;
	// (2026-12-13) bars the advance has been put off (Eve striking / break / counter) - capped so it always happens
	int32 RestorePostpones = 0;
	// tutorial: "not taught yet" message throttle
	double NotTaughtClock = -10.0;
	void StartTakedown();
	void DoDodge();
	void ApplyHit(FPendingHit& Hit);
	void HurtPlayer(float Damage, const TCHAR* What);
	void OnPlayerDown();
	void Retry();
	void Win();
	void FinishWin();
	void EndFight();

	void PlayOnPlayer(UAnimationAsset* Anim, float Rate, float StartPos, double EndClock, bool bLock);
	void ReturnPlayerAnim();
	void PlayOnOpponent(UAnimationAsset* Anim, float Rate, float StartPos, bool bLoop);
	void StartOpponentAnimForStrike(UAnimationAsset* Anim, float Hit, double StrikeClock, float PrepSeconds);
	void FaceOpponentToPlayer(float Dt, float Speed);
	void LockHips(USkeletalMeshComponent* Mesh, AActor* MeshOwner, FVector& Offset);
	void Flash(const FLinearColor& Color, float Strength);
	void Center(const FString& Text, const FString& Sub, const FLinearColor& Color, bool bBig = true);
	void PlaySfx(USoundBase* Sound, float Volume = 1.f, float Pitch = 1.f);
	void SetRing(UStaticMeshComponent* Ring, UMaterialInstanceDynamic* Mid, const FVector& Where, float Radius, const FLinearColor& Color, float Alpha, float Thickness, float Fill);
	void HideRing(UStaticMeshComponent* Ring);
	void SpawnSpark(const FVector& Where, const FLinearColor& Color);
	void SetDangerBeats();
	float BeatSeconds() const;
	FVector OpponentLocation() const;
	FVector OpponentChest() const;
	void SetOpponentLocation(const FVector& Where, bool bSweep = true);
	FCollisionQueryParams OppMoveQuery() const;
	FVector SweepOppMove(const FVector& From, const FVector& To) const;
	FVector FindFreeOppSpot(const FVector& Want) const;
	void ResetFightState();
	// 2 vs 1
	void SwapAttackers();
	void TickPartner(float Dt);
	void PlayOnActor(AActor* Actor, UAnimationAsset* Anim, float Rate, bool bLoop);
	USoundBase* PickPunch(bool bHeavy) const;
	bool bAttackersSwapped = false;
	FVector PartnerHipsOffset = FVector::ZeroVector;
	float PartnerSide = 1.f;            // which side of Leon the waiting partner circles to (+1 / -1)
	// Stage edges (2026-12-06): the arena is a circle, a stage is not - nobody may step, dodge or be knocked
	// off where there is no floor (the finale stage's front lip is 550 cm from the centre, the arena 600).
	bool HasStageFloor(const FVector& At) const;
	FVector PullOntoStage(const FVector& Where) const;
	void FindArenaFloor();
	float ArenaFloorZ = 0.f;
	bool bArenaFloorValid = false;
	FVector LastSafePlayerLoc = FVector::ZeroVector;
	bool bLastSafeValid = false;
	bool bPlayerLedgeWasAllowed = true;

	EState State = EState::Idle;
	int32 SectionIndex = 0;
	float PlayerMaxHP = 100.f;
	float PlayerHP = 100.f;
	float OppHP = 2500.f;
	float SectionPoints = 0.f;
	float TotalPointsDone = 0.f;
	bool bSectionGoalToastShown = false;
	bool bFirstProgressFlagged = false;
	bool bCountAnimStarted = false;
	bool bCountWithShot = false;
	int32 Combo = 0;
	int32 ChainStep = 0;
	double LastAttackClock = -10.0;
	double LastAttackBeat = -100.0;
	double PlayerBusyUntil = -1.0;     // attack / hurt animation (clock)
	double PlayerAnimEnd = -1.0;
	double InvulnUntil = -1.0;
	double DodgeUntil = -1.0;
	double DodgeCooldownUntil = -1.0;
	FVector DodgeDir = FVector::ZeroVector;
	double LungeUntil = -1.0;
	FVector LungeTarget = FVector::ZeroVector;
	float LungeSpeed = 0.f;
	float Cooldown[3] = { 0.f, 0.f, 0.f };
	float CooldownMax[3] = { 6.f, 10.f, 30.f };
	float SkillFlash[3] = { 0.f, 0.f, 0.f };
	int32 EncoreLeft = 0;
	double EncoreNextBeat = 0.0;
	// R ENCORE
	bool bEncoreActive = false;
	TArray<double> EncoreClocks;        // impact clock of each blow
	int32 EncoreSeg = 0;                // next blow whose clock re-syncs the anim
	double EncoreEndClock = -1.0;
	bool bTakedown = false;             // the paired takedown plays: no hip locks
	TArray<FPendingHit> PendingHits;
	TArray<FPlannedMove> Moves;
	int32 PatternIndex = 0;
	double OppStanceUntilBeat = 0.0;
	double IntroStartBeat = 0.0;
	double CountStartBeat = 0.0;
	int32 LastCountShown = -1;
	int32 LastIntroShot = -1;
	int32 LastBeatSeen = -1000;
	int32 LastDrumHalfBeat = -1000;     // drum layer: last half-beat that was played
	double OppReceiveUntil = -1.0;      // back to idle after the receive / hit-reaction motion
	int32 LastHitReact = -1;
	void TickDrums(double Beat, float Dt);
	double DownSince = -1.0;
	double WonSince = -1.0;
	bool bWinFlagsSet = false;
	FVector OppHipsOffset = FVector::ZeroVector;
	FVector PlayerHipsOffset = FVector::ZeroVector;
	FVector OppHome = FVector::ZeroVector;
	FRotator OppHomeRot = FRotator::ZeroRotator;
	float OppFloorZ = 0.f;
	double WaveStartClock = -1.0;
	FVector WaveCenter = FVector::ZeroVector;
	float WaveRadiusPrev = 0.f;
	bool bWaveHitChecked = false;
	double PlayerWaveStart = -1.0;
	FVector PlayerWaveCenter = FVector::ZeroVector;
	float PlayerWaveMax = 600.f;
	double BlastStart = -1.0;            // teleport burst ring
	FVector BlastCenter = FVector::ZeroVector;
	float BlastMax = 300.f;
	float BlastDur = 0.4f;
	void StartBlast(const FVector& Where, float MaxRadius, float Duration);
	double ZoneBlastClock = -1.0;
	float HitLightLevel = 0.f;
	FLinearColor HitLightColor = FLinearColor::White;
	float OppFlash = 0.f;
	FLinearColor OppFlashColor = FLinearColor::White;
	float SpeedUntil = 0.f;

	// echo counter
	double DodgePressClock = -10.0;    // clock of the last real dodge press (right-click / PressDodge)
	FVector DodgeFromPos = FVector::ZeroVector;
	int32 EchoStack = 0;
	bool bCounterQueued = false;
	bool bCounterStarted = false;
	double CounterStartClock = -1.0;
	double CounterClock = -1.0;        // impact of the counter (a beat)
	int32 CounterStack = 0;
	double PendingHurtClock = -1.0;    // a strike that will hurt unless a (late) dodge comes first
	float PendingHurtDamage = 0.f;
	double GhostUntil = -1.0;
	FVector GhostFrom = FVector::ZeroVector;
	FVector GhostTo = FVector::ZeroVector;
	FVector GhostMeshOffset = FVector::ZeroVector;
	bool bGhostStrikes = false;

	// tutorial
	int32 TutStage = -1;
	int32 TutPhase = 1;                // 0 explain, 1 practice
	float TutExplainLeft = 0.f;
	float TutExplainTotal = 1.f;
	int32 TutClickBeat = -1000;
	int32 TutClicksLeft = 0;
	int32 TutCount = 0;
	TArray<int32> TutDots;
	float TutAge = 0.f;
	float TutDoneAge = -1.f;
	bool bTutEchoLinesPlayed = false;
	bool bTutResume = false;           // retry: resume the step without its explanation

	// beat break / gauge
	struct FBreakNote
	{
		double Beat = 0.0;
		int32 Bone = 0;                 // 0 head, 1 chest, 2 hand, 3 foot
		FString Key;
		int32 Judge = -1;
		double JudgeClock = 0.0;
	};
	float BreakGauge = 0.f;
	bool bBreakActive = false;
	double BreakStartBeat = 0.0;
	TArray<FBreakNote> BreakNotes;
	double BreakEndClock = -1.0;
	bool bBreakFinishShown = false;

	// score
	int32 Score = 0;
	int32 JudgeCounts[4] = { 0, 0, 0, 0 };
	int32 MaxCombo = 0;
	int32 JustCount = 0;
	int32 HurtCount = 0;
	FString Rank;
	float Accuracy = 0.f;

	// input locks held by the fight
	bool bMoveLocked = false;
	bool bLookLocked = false;
	bool bInjectConfirm = false;
	bool bPrevConfirm = true;

	// music
	double MusicTrackAtClock = 0.0;     // track time = MusicTrackAtClock + (clock - MusicClockAt)
	double MusicClockAt = 0.0;
	int32 BeatClockId = -1;
	TArray<TPair<TWeakObjectPtr<ULightComponent>, float>> PulseLights;
	TMap<TWeakObjectPtr<ULightComponent>, FLinearColor> PulseColors;

	// input
	bool bPrevAttack = true;
	bool bPrevDodge = true;
	bool bPrevSkill[3] = { true, true, true };
	bool bPrevRetry = true;
	bool bPrevSkip = true;
	bool bInjectAttack = false;
	bool bInjectDodge = false;
	int32 InjectSkill = -1;
	bool bSkipIntro = false;

	UPROPERTY(Transient) TObjectPtr<UAudioComponent> MusicComp;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> OldMusicComp;
	/** (2026-12-12 v2) Recent effect loudness (decaying sum of volumes): bursts are scaled down so they never swamp / clip the music. */
	float SfxLoad = 0.f;
	double SfxLoadAt = 0.0;
	UPROPERTY(Transient) TObjectPtr<UBBFightHUD> HUD;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> TelegraphMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> WaveMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> ZoneMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> PlayerWaveMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> BlastMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> OppFlashMID;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> RingMaterial;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> FlashMaterial;
	UPROPERTY(Transient) TObjectPtr<UNiagaraSystem> SparkSystem;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndHit;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndHitSoft;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndPerfect;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndHurt;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndTelegraph;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndShock;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndDodge;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndClick;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndBreak;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndTeleport;
	UPROPERTY(Transient) TObjectPtr<USoundBase> SndEncore;
	/** Recorded punches (Kenney Impact Sounds, CC0) with a low thump layered under them, 5 variations each. */
	UPROPERTY(Transient) TArray<TObjectPtr<USoundBase>> SndPunchHeavy;
	UPROPERTY(Transient) TArray<TObjectPtr<USoundBase>> SndPunchLight;
	UPROPERTY(Transient) TSubclassOf<UCameraShakeBase> ShakeHit;
	UPROPERTY(Transient) TSubclassOf<UCameraShakeBase> ShakeHurt;
	UPROPERTY(Transient) TObjectPtr<UAnimationAsset> PlayerIdleFallback;
	UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> EchoGhost;
	/** Side camera for the takedown (spawned when Leon goes down, removed on retry). */
	UPROPERTY(Transient) TObjectPtr<class ACameraActor> TakedownCam;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> EchoMID;
	// (2026-12-12) R ENCORE presentation: a low orbiting camera on the pair, FOV punch per blow, knockback on the last.
	UPROPERTY(Transient) TObjectPtr<class ACameraActor> EncoreCam;
	double EncoreCamStart = -1.0;
	double EncoreCamKillAt = -1.0;
	FVector EncoreCamPivot = FVector::ZeroVector;
	FVector EncoreCamFwd = FVector::ForwardVector;
	float EncoreCamSide = 1.f;
	float EncoreFovKick = 0.f;
	double KnockStart = -1.0;
	FVector KnockFrom = FVector::ZeroVector;
	FVector KnockTo = FVector::ZeroVector;
	void StartEncoreCamera();
	void TickEncoreCamera(float Dt);
	void EndEncoreCamera(bool bInstant);
};
// [AI] 끝
