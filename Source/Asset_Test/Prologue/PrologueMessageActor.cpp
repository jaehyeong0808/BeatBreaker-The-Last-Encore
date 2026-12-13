#include "PrologueMessageActor.h"
#include "PrologueMessageWidget.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"
APrologueMessageActor::APrologueMessageActor() { PrimaryActorTick.bCanEverTick=false; }
void APrologueMessageActor::BeginPlay()
{
 Super::BeginPlay();
 if(auto* PC=UGameplayStatics::GetPlayerController(this,0)) { MessageWidget=CreateWidget<UPrologueMessageWidget>(PC,UPrologueMessageWidget::StaticClass()); if(MessageWidget) MessageWidget->AddToViewport(100); }
}
