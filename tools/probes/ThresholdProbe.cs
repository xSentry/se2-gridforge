// Stage only in a disposable EmptyWorld with the default Threshold export.
using System;
using System.Linq;
using GridForge.Generated;
using Keen.Game2.Simulation.WorldObjects.Characters;
using Keen.Game2.Simulation.WorldObjects.CubeGrids;
using Keen.VRage.Core;
using Keen.VRage.Core.Game.Systems;
using Keen.VRage.Core.Game.Components;
using Keen.VRage.Core.Systems;
using Keen.VRage.Library.Reflection.DependencyInjections;
using Keen.VRage.Library.Mathematics;

namespace GridForge.Probes;

public static partial class ThresholdProbe
{
    static int ticks;
    static void Log(string message) => Keen.VRage.Library.Diagnostics.Log.Default?.WriteLine("[GridForge] " + message);

    [OnAfterSimulation]
    static void Update(CharacterMovementServerComponent player)
    {
        if (++ticks != 180) return;
        var host = player.Entity.GetSession();
        Keen.VRage.Library.Threading.SynchronizationContext.Current.Queue.Enqueue(delegate {
            try {
                if (host.GetEntitiesOfType<CubeGridComponent>().Any()) {
                    Log("skipped occupied world");
                    return;
                }
                var pose = player.Entity.Get<WorldTransformComponent>().WorldTransform;
                var forward = WorldTransform.TransformDirection(Vector3.Forward, pose);
                var up = WorldTransform.TransformDirection(Vector3.Up, pose);
                var roots = Forge.Spawn_Threshold(host, pose.Position + forward * 10, -forward, up);
                Log($"spawn returned roots={roots.Length} blocks={roots[0].Get<CubeGridComponent>().CubeBlockStorage.CubeBlockCount}");
            } catch (Exception e) { Log("error " + e); }
        });
    }
}
