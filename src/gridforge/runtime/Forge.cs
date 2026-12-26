using System;
using Keen.Game2.Simulation.Utils;
using Keen.Game2.Simulation.WorldObjects.CubeBlocks;
using Keen.Game2.Simulation.WorldObjects.CubeGrids;
using Keen.VRage.Core.Game.Systems;
using Keen.VRage.Core.Game.Definitions;
using Keen.VRage.DCS.Components;
using Keen.VRage.Library.Definitions;
using Keen.VRage.Library.Mathematics;
using Keen.VRage.Library.Utils;
using Keen.VRage.Physics.Data;
using D = Keen.VRage.Library.Mathematics.Base6Directions.Direction;

namespace GridForge.Generated;

// One builder per root. Static unless the plan requests dynamic motion.
internal sealed partial class Forge
{
    static readonly ColorHSV Coal = new(.59f,.16f,.24f,1);
    static readonly ColorHSV Steel = new(.57f,.09f,.64f,1);
    static readonly ColorHSV Red = new(.008f,.78f,.67f,1);
    static readonly ColorHSV Amber = new(.095f,.88f,.94f,1);
    static readonly ColorHSV Oxide = new(.048f,.84f,.84f,1);
    static readonly ColorHSV Violet = new(.72f,.55f,.80f,1);
    static readonly ColorHSV Chalk = new(.68f,.055f,.91f,1);
    readonly GridBuilder grid;

    internal Forge(Session host, string name, Vector3D position, Vector3 forward, Vector3 up, bool dynamicGrid = false)
    {
        grid = new GridBuilder(host);
        grid.SetDebugName(name);
        grid.SetPosition(position);
        grid.SetRotation(forward,up);
        grid.SetMotionType(dynamicGrid ? BodyArgs.Motion.Dynamic : BodyArgs.Motion.Static);
    }

    // Called only on newly built grids. Query occupied cells, since some
    // block pivots are outside their footprint.
    static void TerminalGroup(Entity root, string name, params Vector3I[] cells)
    {
        var groups = root.TryGet<CubeGridGroupsComponent>();
        var blocks = root.TryGet<CubeGridComponent>();
        if (groups == null || blocks == null) return;
        GridGroup group = null;
        foreach (var cell in cells)
        {
            var block = blocks.GetBlock(cell);
            if (block == null || groups.TryGetGroupOfBlock(block) != null) continue;
            if (group == null)
            {
                group = new GridGroup { DisplayName = name, ShowInTerminal = true, Depth = 1 };
                groups.AddNewGroup(group);
            }
            groups.AddToGroup(block, group);
        }
    }

    void Block(string id, int x, int y, int z, D forward, D up, ColorHSV paint, float progress=1f)
    {
        if (!Singleton<DefinitionManager>.Instance.TryGetDefinition(new Guid(id), out PrefabDefinition prefab))
            throw new InvalidOperationException("Missing server prefab " + id);
        int i = grid.AddBlock(new Vector3I(x,y,z), new IntegerOrientation(forward,up), prefab);
        grid.SetBlockColor(i,paint);
        grid.SetBuildProgress(i,progress);
    }

    internal Entity SpawnAt(Vector3D position,Vector3 forward,Vector3 up)
    {
        grid.SetPosition(position);
        grid.SetRotation(forward,up);
        return Spawn();
    }

    internal Entity Spawn() => grid.BuildOne();
}
