// Lab only. Use SE2's client blueprint reader and the standalone paste request.
using System;
using System.Linq;
using Keen.Game2.Client.GameSystems.Blueprints;
using Keen.Game2.Simulation.GameSystems.Blueprints;
using Keen.Game2.Simulation.GameSystems.BlockPlacement;
using Keen.Game2.Simulation.WorldObjects.Characters;
using Keen.Game2.Simulation.WorldObjects.CubeBlocks;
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

public static partial class PasteProbe
{
    const string Run = "LAB_TOKEN";
    static int frame, ticks;
    static void Log(string message) => Keen.VRage.Library.Diagnostics.Log.Default?.WriteLine("[GridForge] " + message);

    static async void Paste(Session client, WorldTransform pose)
    {
        try {
            if (client.GetEntitiesOfType<CubeGridComponent>().Any())
                throw new InvalidOperationException("Occupied client world");
            var reader = (IBlueprints)client.TryGet(typeof(IBlueprints));
            if (reader == null) throw new InvalidOperationException("Missing blueprint service");
            var bp = await reader.TryLoadAsync(new BlueprintId(Run), client.Lifetime);
            if (bp == null) throw new InvalidOperationException("Container load failed");
            var loaded = await bp.TryLoadGridAsync(client.Lifetime);
            if (loaded == null) throw new InvalidOperationException("Grid load failed");
            var bundle = loaded.Bundle;
            // TryLoadGridAsync already validates the bundle, including overlaps.
            // A standalone blueprint has a grid root above the block children.
            if (bundle.Roots != 1 || bundle.Builders.Count != 1 || loaded.GridRoot == null)
                throw new InvalidOperationException("Expected one standalone grid");
            Log($"loaded {Run} {bp.Meta.BlockCount}");
            pose.Position += WorldTransform.TransformDirection(Vector3.Forward, pose) * 20;
            var args = new BlockPlacerNetworkStories.NewGridArgs { Transform = pose, Static = true };
            // Zero drag volume is one copy. No attachment target or supports.
            var result = await BlockPlacerNetworkStories.PlaceStandalone(client, args, bundle,
                Vector3I.Zero, Vector3I.Zero, new MatrixI(Vector3I.Zero, Vector3.Forward, Vector3.Up),
                default, default);
            if (!result.HasValue || !result.Value.IsNewGrid)
                throw new InvalidOperationException("Standalone placement rejected");
            Log($"placed {Run} {result.Value.BlocksBuilt}");
        } catch (Exception e) { Log("error paste " + e); }
    }

    [OnAfterSimulation]
    static void Client(CharacterComponent actor)
    {
        if (actor.Entity.TryGet<CharacterMovementServerComponent>() != null ||
            actor.Entity.TryGet<Keen.Game2.Simulation.GameSystems.Player.PlayerCharacterNameProviderComponent>() == null) return;
        int now = ++frame;
        if (now == 180) {
            var client = actor.Entity.GetSession();
            var pose = actor.Entity.Get<WorldTransformComponent>().WorldTransform;
            Keen.VRage.Library.Threading.SynchronizationContext.Current.Queue.Enqueue(delegate { Paste(client, pose); });
        }
        if (now is not (570 or 900)) return;
        try {
            var service = actor.Entity.GetSession().TryGet(Type.GetType("Keen.VRage.Render.Contracts.RenderContracts, VRage.Render", true));
            var target = service.GetType().GetMethod("GetMainTarget").Invoke(service, null);
            var file = new FileHandleWritable(RootPath.Temp, Run + "-" + now + ".png");
            target.GetType().GetMethod("TakeScreenshotAsync").Invoke(target, new object[]{file, null, null, true, true});
        } catch (Exception e) { Log("error capture " + e); }
    }

    [OnAfterSimulation]
    static void Server(CharacterMovementServerComponent player)
    {
        int now = ++ticks;
        if (now is not (80 or 420 or 720 or 1080)) return;
        var host = player.Entity.GetSession();
        Keen.VRage.Library.Threading.SynchronizationContext.Current.Queue.Enqueue(delegate {
            try {
                var grids = host.GetEntitiesOfType<CubeGridComponent>().ToArray();
                if (now == 80) {
                    if (grids.Length != 0) throw new InvalidOperationException("Occupied server world");
                    Log("empty " + Run);
                    return;
                }
                var root = grids.Single();
                var parts = host.GetEntitiesOfType<CubeBlockComponent>().ToArray();
                if (parts.Length == 0 || parts.Length != root.Get<CubeGridComponent>().CubeBlockStorage.CubeBlockCount)
                    throw new InvalidOperationException("Block count mismatch");
                var bounds = BoundingBoxI.CreateInvalid();
                foreach (var e in parts) {
                    var b = e.Get<CubeBlockComponent>();
                    if (b.Grid.Entity != root) throw new InvalidOperationException("Detached block");
                    bounds.Include(b.AABB);
                    if (now != 1080) continue;
                    var p = b.AABB.Min;
                    var o = b.BlockOrientation;
                    Log($"block {e.GetComposition().Guid} {p.X} {p.Y} {p.Z} {o.Forward} {o.Up}");
                }
                if (now == 1080) {
                    Log("paste sampled " + Run);
                    return;
                }
                var site = root.Data.GetWorldTransform();
                var direction = Vector3.Normalize(new Vector3(now == 420 ? 1 : -1, 0, now == 420 ? .55f : -.55f));
                var center = ((Vector3D)bounds.Min + (Vector3D)bounds.Max) * .125;
                var distance = Math.Max(5, ((Vector3D)bounds.Max - (Vector3D)bounds.Min).Length() * .32);
                var view = site;
                view.Position = WorldTransform.Transform(center - (Vector3D)direction * distance - Vector3.Up * .6f, site);
                view.Orientation = Quaternion.CreateFromForwardUp(WorldTransform.TransformDirection(direction, site),
                    WorldTransform.TransformDirection(Vector3.Up, site));
                player.Entity.Data.Teleport(view);
            } catch (Exception e) { Log("error server " + e); }
        });
    }
}
