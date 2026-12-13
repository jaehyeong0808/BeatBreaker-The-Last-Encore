// [외부: https://www.unrealengine.com (Unreal Engine 5.7 Third Person 템플릿, Epic Games, Unreal Engine EULA)] 시작 - 프로젝트 생성 시 포함된 템플릿 코드, 수정 없이 사용
// Copyright Epic Games, Inc. All Rights Reserved.

#include "Asset_TestCharacter.h"
#include "Engine/LocalPlayer.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/Controller.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputActionValue.h"
#include "Asset_Test.h"

AAsset_TestCharacter::AAsset_TestCharacter()
{
	// Set size for collision capsule
	GetCapsuleComponent()->InitCapsuleSize(42.f, 96.0f);
		
	// Don't rotate when the controller rotates. Let that just affect the camera.
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	// Configure character movement
	// 2026-12-06: the player strafes. Leon's locomotion is an 8-way set (walk/jog fwd, back, left, right, diagonals),
	// but with "orient to movement" A / D swung his whole body 90-180 degrees around before running sideways
	// (reported as moving "in a fan shape"). While the player steers, Leon now keeps facing the camera direction and
	// the blend space plays the side / back steps (Tick switches the mode). Scripted moves (doors, auto walk) still
	// turn toward where they go.
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->bUseControllerDesiredRotation = false;
	// 2026-12-05: snappy turns (template 500 deg/s, accel 2048, friction 8 made W -> D slide in a wide arc).
	// 2026-12-06: 720 deg/s - also the speed Leon follows the camera while strafing.
	GetCharacterMovement()->RotationRate = FRotator(0.0f, 720.0f, 0.0f);
	GetCharacterMovement()->MaxAcceleration = 6000.f;
	GetCharacterMovement()->GroundFriction = 20.f;

	// Note: For faster iteration times these variables, and many more, can be tweaked in the Character Blueprint
	// instead of recompiling to adjust them
	GetCharacterMovement()->JumpZVelocity = 500.f;
	GetCharacterMovement()->AirControl = 0.35f;
	GetCharacterMovement()->MaxWalkSpeed = 500.f;
	GetCharacterMovement()->MinAnalogWalkSpeed = 20.f;
	GetCharacterMovement()->BrakingDecelerationWalking = 4000.f;
	GetCharacterMovement()->BrakingDecelerationFalling = 1500.0f;

	// Create a camera boom (pulls in towards the player if there is a collision)
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 400.0f;
	CameraBoom->bUsePawnControlRotation = true;

	// Create a follow camera
	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;

	// Note: The skeletal mesh and anim blueprint references on the Mesh component (inherited from Character) 
	// are set in the derived blueprint asset named ThirdPersonCharacter (to avoid direct content references in C++)
}

void AAsset_TestCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	// Set up action bindings
	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent)) {
		
		// Jumping
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Started, this, &ACharacter::Jump);
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Completed, this, &ACharacter::StopJumping);

		// Moving
		EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AAsset_TestCharacter::Move);
		EnhancedInputComponent->BindAction(MouseLookAction, ETriggerEvent::Triggered, this, &AAsset_TestCharacter::Look);

		// Looking
		EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &AAsset_TestCharacter::Look);
	}
	else
	{
		UE_LOG(LogAsset_Test, Error, TEXT("'%s' Failed to find an Enhanced Input component! This template is built to use the Enhanced Input system. If you intend to use the legacy system, then you will need to update this C++ file."), *GetNameSafe(this));
	}
}

void AAsset_TestCharacter::Move(const FInputActionValue& Value)
{
	// input is a Vector2D
	FVector2D MovementVector = Value.Get<FVector2D>();

	// route the input
	DoMove(MovementVector.X, MovementVector.Y);
}

void AAsset_TestCharacter::Look(const FInputActionValue& Value)
{
	// input is a Vector2D
	FVector2D LookAxisVector = Value.Get<FVector2D>();

	// route the input
	DoLook(LookAxisVector.X, LookAxisVector.Y);
}

void AAsset_TestCharacter::DoMove(float Right, float Forward)
{
	if (GetController() != nullptr)
	{
		if ((Right != 0.f || Forward != 0.f) && !GetController()->IsMoveInputIgnored() && GetWorld())
		{
			LastMoveInputTime = GetWorld()->GetTimeSeconds();
			// S (or a stick pulled back): Leon turns around and walks toward the camera instead of backpedalling.
			// 2026-12-06 (3): A / D too - he turns and looks where he goes ("시선도 그쪽으로"). Only W strafes, which
			// keeps him facing the camera direction while the mouse turns.
			bLastMoveBackward = Forward < -0.25f || (!bStrafeSideways && FMath::Abs(Right) > 0.25f);
		}

		// find out which way is forward
		const FRotator Rotation = GetController()->GetControlRotation();
		const FRotator YawRotation(0, Rotation.Yaw, 0);

		// get forward vector
		const FVector ForwardDirection = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X);

		// get right vector 
		const FVector RightDirection = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y);

		// add movement 
		AddMovementInput(ForwardDirection, Forward);
		AddMovementInput(RightDirection, Right);
	}
}

void AAsset_TestCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UCharacterMovementComponent* Move = GetCharacterMovement();
	if (!Move || !GetWorld())
	{
		return;
	}
	// Strafe while the player steers, and keep strafing until Leon has stopped (otherwise "orient to movement"
	// would swing him toward the leftover sideways velocity while braking). Anything else moving him (doors,
	// auto walk, fights' scripted steps) gets the old behaviour: turn toward the movement.
	// 2026-12-06 (2): only W / A / D strafe. Moving back (S, S+A, S+D) turns Leon toward the movement, so he faces
	// the camera and walks toward it (the path is still straight: velocity follows the keys, only the body turns).
	const double SinceInput = GetWorld()->GetTimeSeconds() - LastMoveInputTime;
	const bool bStrafe = IsPlayerControlled() && !bLastMoveBackward &&
		(SinceInput < 0.2 || (Move->bUseControllerDesiredRotation && SinceInput < 0.35 && GetVelocity().Size2D() > 20.f));
	if (Move->bUseControllerDesiredRotation != bStrafe)
	{
		Move->bUseControllerDesiredRotation = bStrafe;
		Move->bOrientRotationToMovement = !bStrafe;
	}
}

void AAsset_TestCharacter::DoLook(float Yaw, float Pitch)
{
	if (GetController() != nullptr)
	{
		// add yaw and pitch input to controller
		AddControllerYawInput(Yaw);
		AddControllerPitchInput(Pitch);
	}
}

void AAsset_TestCharacter::DoJumpStart()
{
	// signal the character to jump
	Jump();
}

void AAsset_TestCharacter::DoJumpEnd()
{
	// signal the character to stop jumping
	StopJumping();
}
// [외부] 끝
