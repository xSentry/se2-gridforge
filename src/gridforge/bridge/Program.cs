using System.IO;
using System.Reflection;
using System.Text.Json;
using Keen.VRage.Core.Game.Components;
using Keen.VRage.Core.Game.Systems;
using Keen.Game2.Simulation.WorldObjects.CubeBlocks;
using Keen.Game2.Simulation.WorldObjects.CubeGrids;
using Keen.VRage.DCS.Serialization;
using Keen.VRage.Library.Definitions;
using Keen.VRage.Library.Definitions.Internal;
using Keen.VRage.Library.Serialization;
using Keen.VRage.Library.Serialization.Binary;
using Keen.VRage.Library.Serialization.Binary.Archive;
using Keen.VRage.Library.Mathematics;

AppDomain.CurrentDomain.AssemblyResolve += (_, e) =>
{
    var p = Path.Combine(args[0], new AssemblyName(e.Name).Name + ".dll");
    return File.Exists(p) ? Assembly.LoadFrom(p) : null;
};
var libs = "VRage.Library VRage.Core VRage.Core.Game VRage.DCS Game2.Simulation Game2.Client VRage.Game VRage.Game.Client"
    .Split().Select(n => Assembly.LoadFrom(Path.Combine(args[0], n + ".dll"))).ToArray();
try { Run(); }
catch (Exception e) { Console.Error.WriteLine(e.GetBaseException().Message); Environment.ExitCode = 1; }

void Run()
{
    Keen.VRage.Library.Reflection.MetadataManager.Instance.PushContext(libs);
    Keen.VRage.Library.Memory.BumpAllocator.Instance.Initialize();
    var resolver = new Resolver(args[1]);
    SerializationContext Context(Stream f) => new(f, "blueprint", new EntityProxySerializationContext(), resolver);
    T Read<T>(Stream stream)
    {
        using var r = new BinaryArchiveReader(Context(stream), false);
        return r.ReadMainChunk<T>();
    }
    byte[] Encode<T>(T value)
    {
        using var buffer = new MemoryStream();
        using (var writer = new BinaryArchiveWriter(Context(buffer), false))
            writer.AddMainChunk(value, CompressionType.Brotli);
        return buffer.ToArray();
    }
    void Save<T>(string file, T value)
    {
        var bytes = Encode(value);
        using var buffer = new MemoryStream(bytes);
        if (!Encode(Read<T>(buffer)).SequenceEqual(bytes))
            throw new InvalidDataException("Archive changed on second serialization");
        using var target = new FileStream(Path.Combine(args[5], file), FileMode.CreateNew);
        target.Write(bytes);
    }
    var folder = args[2];
    var binary = Path.Combine(folder, "grid.json.vrb");
    EntityBundle bundle;
    if (File.Exists(binary))
    {
        using var snapshot = File.OpenRead(Path.Combine(folder, "snapshot.vrb"));
        var schemas = Read<EOBUpdateContext>(snapshot);
        if (args.Length > 4 && args[4] is "schema" or "verify")
        {
            using var context = Context(new FileStream(args[5], FileMode.CreateNew));
            new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<EOBUpdateContext>().Serialize(context, schemas);
        }
        using var input = File.OpenRead(binary);
        bundle = Read<EntityBundle>(input);
    }
    else
    {
        using var context = Context(File.OpenRead(Path.Combine(folder, "grid.json")));
        bundle = new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<EntityBundle>().Deserialize(context);
        if (args.Length > 4 && args[4] == "create")
        {
            using var schema = Context(File.OpenRead(Path.Combine(folder, "snapshot.json")));
            Save("snapshot.vrb", new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<EOBUpdateContext>().Deserialize(schema));
        }
    }
    if (args.Length > 4 && args[4] is "verify" or "equipment")
    {
        using var context = Context(new FileStream(args[4] == "verify" ? args[6] : args[5], FileMode.CreateNew));
        new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<EntityBundle>().Serialize(context, bundle);
    }
    var paint = args.Length > 4 && args[4] == "paint" ?
        JsonSerializer.Deserialize<Dictionary<string, float[]>>(File.ReadAllText(args[6])) : null;
    var grids = new List<object>();
    foreach (var grid in bundle.Builders)
    {
        if (!grid.ObjectBuilders.OfType<CubeGridObjectBuilder>().Any()) continue;
        var world = grid.ObjectBuilders.OfType<WorldTransformComponentObjectBuilder>().Single().Transform;
        var blocks = new List<object>();
        foreach (var child in grid.ObjectBuilders.OfType<HierarchyComponentObjectBuilder>().SelectMany(h => h.Children))
        {
            var block = child.ObjectBuilders.OfType<CubeBlockObjectBuilder>().Single();
            if (paint != null && paint.Remove($"{grids.Count}/{blocks.Count}", out var color))
                block.Color = new ColorHSV(color[0], color[1], color[2], color[3]);
            var tr = child.ObjectBuilders.OfType<ChildTransformComponentObjectBuilder>().Single().Transform;
            var c = block.Color;
            blocks.Add(new
            {
                id = child.Definition.Guid,
                extension = child.ObjectBuilders.OfType<Keen.Game2.Simulation.WorldObjects.CubeBlocks.MechanicalBlocks.PistonObjectBuilder>()
                    .SingleOrDefault()?.CurrentPosition,
                p = new[] { tr.Position.X, tr.Position.Y, tr.Position.Z },
                q = new[] { tr.Orientation.X, tr.Orientation.Y, tr.Orientation.Z, tr.Orientation.W },
                hsv = c.HasValue ? new[] { c.Value.H, c.Value.S, c.Value.V, c.Value.A } : null,
                packed = c?.PackedValue,
                progress = block.BuildProgress
            });
        }
        grids.Add(new
        {
            id = grid.Definition.Guid,
            motion = grid.ObjectBuilders.OfType<Keen.Game2.Simulation.WorldObjects.CubeGrids.Physicss.GridPhysicsObjectBuilder>()
                .SingleOrDefault()?.MotionType.ToString(),
            blocks,
            p = new[] { world.Position.X, world.Position.Y, world.Position.Z },
            q = new[] { world.Orientation.X, world.Orientation.Y, world.Orientation.Z, world.Orientation.W }
        });
    }
    if (paint?.Count > 0) throw new InvalidDataException("Unknown paint target");
    if (paint != null || (args.Length > 4 && args[4] == "create")) Save("grid.json.vrb", bundle);
    using var output = new FileStream(args[3], FileMode.CreateNew);
    JsonSerializer.Serialize(output, new { roots = bundle.Roots, grids });
}

class Resolver : DefinitionSerializationContext
{
    readonly Dictionary<Guid, Type> types = new();
    readonly DummyDefinitionSerializationContext placeholders = new();
    public Resolver(string file)
    {
        foreach (var pair in JsonSerializer.Deserialize<Dictionary<Guid, string>>(File.ReadAllText(file)))
            types.Add(pair.Key, typeof(CubeBlockObjectBuilder).Assembly.GetType(pair.Value, true));
    }
    public override bool TryLocateDefinition(Guid id, Type hint, out Definition definition)
    {
        if (hint.IsAbstract && types.TryGetValue(id, out var t) && hint.IsAssignableFrom(t)) hint = t;
        if (hint.IsAbstract) throw new InvalidDataException($"Unresolved {hint.Name} {id}");
        return placeholders.TryLocateDefinition(id, hint, out definition);
    }
}
