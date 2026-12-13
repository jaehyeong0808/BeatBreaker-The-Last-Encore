// [AI: Claude, ChatGPT] 시작 - 프롤로그 메시지 액터 코드 초안 생성 후 팀원이 수정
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
// [AI] 끝
