using UnrealBuildTool;
public class BackyardEditorTarget : TargetRules { public BackyardEditorTarget(TargetInfo Target) : base(Target) { Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest; ExtraModuleNames.AddRange(new string[]{"Backyard","BackyardEditor"}); } }
