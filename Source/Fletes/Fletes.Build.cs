using UnrealBuildTool;

/** @brief Declara las dependencias del módulo de juego compartido por ambos prototipos. */
public class Fletes : ModuleRules
{
	/**
	 * @brief Configura las cabeceras y los módulos de física, geometría y audio.
	 * @param Target Destino de compilación de Unreal Build Tool.
	 */
	public Fletes(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "ChaosVehicles" });
		PrivateDependencyModuleNames.AddRange(new string[] { "ProceduralMeshComponent", "PhysicsCore", "AudioMixer", "SlateCore" });
	}
}
