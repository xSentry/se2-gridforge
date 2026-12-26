using System;
using System.Linq;
using Keen.Game2.Simulation.WorldObjects.Characters;
using Keen.Game2.Simulation.WorldObjects.CubeBlocks;
using Keen.VRage.Core.Game.Systems;
using Keen.VRage.Core.Game.Components;
using Keen.VRage.Core.Systems;
using Keen.VRage.Library.Reflection.DependencyInjections;
using Keen.VRage.Library.Mathematics;
using Keen.VRage.Library.Utils;
using Keen.VRage.Library.Definitions;
using Keen.VRage.Core.Game.Definitions;
namespace GridForge.Probes;
public static partial class Lab
{
    static int ticks;
    static void Log(string message) => Keen.VRage.Library.Diagnostics.Log.Default?.WriteLine("[GridForge] " + message);
    [OnAfterSimulation]
    static void Update(CharacterMovementServerComponent player)
    {
        if (++ticks != 100) return;
        try {
            Log("start");
            foreach (var p in Singleton<DefinitionManager>.Instance.GetDefinitionsOfType<PrefabDefinition>()) {
                var block = p.Composition.Definitions.OfType<CubeBlockDefinition>().FirstOrDefault();
                if (block is null) continue;
                var b = block.BoundingBox;
                string faces = "";
                foreach (var pair in block.MountPointsGroupsPerDirection) faces += pair.Key + ",";
                Log($"catalog {p.Guid} {b.Min.X} {b.Min.Y} {b.Min.Z} {b.Max.X} {b.Max.Y} {b.Max.Z} {faces}");
                foreach (var pair in block.MountPointsGroupsPerDirection)
                    foreach (var group in pair.Value)
                        foreach (var cell in group)
                            Log($"mount {p.Guid} {pair.Key} {cell.X} {cell.Y} {cell.Z}");
            }
            Log("done");
        } catch(Exception e) { Log("error " + e); }
    }
}
