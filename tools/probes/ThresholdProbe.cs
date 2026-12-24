// Lab only. Staging replaces the run token for each disposable world.
using System;
using System.Linq;
using GridForge.Generated;
using Keen.Game2.Simulation.WorldObjects.Characters;
using Keen.Game2.Simulation.WorldObjects.CubeBlocks;
using Keen.Game2.Simulation.WorldObjects.CubeBlocks.Doors;
using Keen.Game2.Simulation.WorldObjects.CubeGrids;
using Keen.VRage.Core;
using Keen.VRage.Core.Game.Components;
using Keen.VRage.Core.Game.Data;
using Keen.VRage.Core.Game.Systems;
using Keen.VRage.Core.Systems;
using Keen.VRage.DCS.Accessors;
using Keen.VRage.Library.Filesystem;
using Keen.VRage.Library.Reflection.DependencyInjections;
using Keen.VRage.Library.Mathematics;

namespace GridForge.Probes;

public static partial class ThresholdProbe
{
    const string Run = "LAB_TOKEN";
    static int ticks, frame;
    static bool spawned;
    static void Log(string message) => Keen.VRage.Library.Diagnostics.Log.Default?.WriteLine("[GridForge] " + message);

    [OnAfterSimulation]
    static void Capture(CharacterComponent actor)
    {
        if (actor.Entity.TryGet<CharacterMovementServerComponent>() != null ||
            actor.Entity.TryGet<Keen.Game2.Simulation.GameSystems.Player.PlayerCharacterNameProviderComponent>() == null) return;
        if (++frame is not (440 or 570 or 900 or 1180 or 1420)) return;
        try {
            var service = actor.Entity.GetSession().TryGet(Type.GetType("Keen.VRage.Render.Contracts.RenderContracts, VRage.Render", true));
            var target = service.GetType().GetMethod("GetMainTarget").Invoke(service, null);
            var file = new FileHandleWritable(RootPath.Temp, Run + "-" + frame + ".png");
            target.GetType().GetMethod("TakeScreenshotAsync").Invoke(target, new object[]{file, null, null, true, true});
        } catch (Exception e) { Log("error capture " + e); }
    }

    [OnAfterSimulation]
    static void Update(CharacterMovementServerComponent player)
    {
        int now = ++ticks;
        if (now is not (180 or 360 or 480 or 600 or 720 or 840 or 960 or 1080 or 1200 or 1500)) return;
        var host = player.Entity.GetSession();
        Keen.VRage.Library.Threading.SynchronizationContext.Current.Queue.Enqueue(delegate {
            try {
                var grids = host.GetEntitiesOfType<CubeGridComponent>().ToArray();
                if (now == 180) {
                    if (grids.Length != 0) {
                        Log("skipped occupied world");
                        return;
                    }
                    if (Run.Contains("Reload")) throw new InvalidOperationException("Empty checkpoint");
                    var pose = player.Entity.Get<WorldTransformComponent>().WorldTransform;
                    var forward = WorldTransform.TransformDirection(Vector3.Forward, pose);
                    var up = WorldTransform.TransformDirection(Vector3.Up, pose);
                    var roots = Forge.Spawn_Threshold(host, pose.Position + forward * 10, -forward, up);
                    spawned = true;
                    Log($"spawn returned roots={roots.Length} blocks={roots[0].Get<CubeGridComponent>().CubeBlockStorage.CubeBlockCount}");
                    return;
                }
                if (!spawned && !Run.Contains("Reload")) return;
                var grid = grids.Single();
                var parts = host.GetEntitiesOfType<CubeBlockComponent>().ToArray();
                if (parts.Length != 33 || parts.Any(e => e.Get<CubeBlockComponent>().Grid.Entity != grid))
                    throw new InvalidOperationException("Expected 33 blocks attached to one root");
                var doorEntity = parts.Single(e => e.TryGet<DoorServerComponent>() != null);
                var door = doorEntity.Get<DoorServerComponent>();
                var lights = parts.Where(e => e.DebugName.StartsWith("InteriorLight")).ToArray();
                var battery = parts.Single(e => e.DebugName.StartsWith("Battery")).Get<PowerableBlockComponent>();
                bool supply = doorEntity.Get<PowerableBlockComponent>().Supplied;
                int lit = lights.Count(e => e.Get<PowerableBlockComponent>().Supplied);
                var ratio = door.DoorOpeningData.OpenRatio;
                bool powered = now != 840 && now != 960;
                bool open = !spawned || now == 600 || now >= 1200;
                Log($"tick={now} blocks={parts.Length} door={door.DoorState} ratio={ratio} supplied={supply} lights={lit}/{lights.Length}");
                if (lights.Length != 2 || lit != (powered ? 2 : 0) || supply != powered ||
                    (now != 360 || !spawned) && !(open ? ratio >= .99 : ratio <= .01))
                    throw new InvalidOperationException("Unexpected power or door state at " + now);
                var site = grid.Data.GetWorldTransform();
                if (!spawned || now == 1500) {
                    var paint = string.Join(",", parts.Select(e => e.Get<CubeBlockComponent>().Color?.PackedValue).OrderBy(n => n));
                    Log($"snapshot {site} paint={paint}");
                    if (!spawned) {
                        Log("reload verified");
                        return;
                    }
                    Log("autosave requested");
                    host.Get<Keen.Game2.Simulation.RuntimeSystems.Saves.SaveSessionComponent>().AutosaveGame();
                    return;
                }
                if (now == 360 || now == 1200) {
                    var view = site;
                    view.Position = WorldTransform.Transform(new Vector3D(0, 0, now == 360 ? -5 : 5), site);
                    view.Orientation = Quaternion.CreateFromForwardUp(
                        WorldTransform.TransformDirection(now == 360 ? Vector3.Backward : Vector3.Forward, site),
                        WorldTransform.TransformDirection(Vector3.Up, site));
                    player.Entity.Data.Teleport(view);
                }
                if (now == 360 || now == 600) door.ToggleOpenState(false);
                if (now == 480 || now == 840 || now == 1080) door.ToggleOpenState(true);
                if (now == 720 || now == 960) battery.Enabled = now == 960;
            } catch (Exception e) { Log("error " + e); }
        });
    }
}
