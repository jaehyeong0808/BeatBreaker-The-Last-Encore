// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class Asset_Test : ModuleRules
{
	public Asset_Test(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"AIModule",
			"StateTreeModule",
			"GameplayStateTreeModule",
			"UMG",
			"Slate",
            "SlateCore",
			"MediaAssets"   // (2026-12-13) teammate videos played full screen by story lines (FBBLine::Movie)
		});

		PrivateDependencyModuleNames.AddRange(new string[] { "Niagara", "CinematicCamera", "AudioMixer" });

		PublicIncludePaths.AddRange(new string[] {
			"Asset_Test",
			"Asset_Test/Variant_Platforming",
			"Asset_Test/Variant_Platforming/Animation",
			"Asset_Test/Variant_Combat",
			"Asset_Test/Variant_Combat/AI",
			"Asset_Test/Variant_Combat/Animation",
			"Asset_Test/Variant_Combat/Gameplay",
			"Asset_Test/Variant_Combat/Interfaces",
			"Asset_Test/Variant_Combat/UI",
			"Asset_Test/Variant_SideScrolling",
			"Asset_Test/Variant_SideScrolling/AI",
			"Asset_Test/Variant_SideScrolling/Gameplay",
			"Asset_Test/Variant_SideScrolling/Interfaces",
			"Asset_Test/Variant_SideScrolling/UI"
		});

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute set to true
	}
}
