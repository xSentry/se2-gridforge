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
    SerializationContext Context(Stream f, EntityProxySerializationContext proxies = null) =>
        new(f, "blueprint", proxies ?? new EntityProxySerializationContext(), resolver);
    T Read<T>(Stream stream, EntityProxySerializationContext proxies = null)
    {
        using var r = new BinaryArchiveReader(Context(stream, proxies), false);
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
    var mode = args.Length > 4 ? args[4] : "";
    var targetPath = args[3];
    void Decode<T>()
    {
        using var input = File.OpenRead(folder);
        var value = Read<T>(input);
        if (mode == "mapping" && value is Keen.VRage.Library.Filesystem.ContentCache.ContentBlobData data)
            data.BlobData.Clear();
        using var target = Context(new FileStream(targetPath, FileMode.CreateNew));
        new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<T>().Serialize(target, value);
    }
    if (mode == "batch")
    {
        foreach (var request in JsonSerializer.Deserialize<string[][]>(File.ReadAllText(folder)))
        {
            (folder, targetPath, mode) = (request[0], request[1], request[2]);
            DecodeResource();
        }
        return;
    }
    void DecodeResource()
    {
        switch (mode)
        {
            case "sets": Decode<DefinitionSetCollection>(); return;
            case "mapping":
            case "cache": Decode<Keen.VRage.Library.Filesystem.ContentCache.ContentBlobData>(); return;
            case "world": Decode<Keen.VRage.Core.Worlds.ModList>(); return;
            case "mesh":
            {
                using var input = File.OpenRead(folder);
                using var archive = new BinaryArchiveReader(Context(input), false);
                var reader = new Keen.VRage.Core.Model.Serialization.Binary.VRageBinaryModelReader(archive);
                var model = reader.ReadModelData();
                var lod = reader.ReadLOD(0);
                var verts = lod.ReadVertexData();
                var mesh = lod.ReadMeshData();
                if (mesh.Parts.Sum(p => p.IndicesCount) != verts.TriangleIndices.Length)
                    throw new InvalidDataException("Inconsistent mesh part sizes");
                using var writer = new BinaryWriter(new FileStream(targetPath, FileMode.CreateNew));
                var header = JsonSerializer.SerializeToUtf8Bytes(new {
                    count = verts.Vertices.Length,
                    parts = mesh.Parts.Select(p => new { name = p.Material.Id.ToString(),
                        count = p.IndicesCount, material = model.MaterialAssignments.GetValueOrDefault(p.Material) })
                });
                writer.Write(header.Length);
                writer.Write(header);
                for (int i = 0; i < verts.Vertices.Length; ++i)
                {
                    var point = verts.Vertices[i];
                    var normal = Keen.VRage.Core.Render.VertexFormatHelper.UnpackNormal(verts.Normals[i]);
                    var uv = verts.TexCoords[i].ToVector2();
                    writer.Write(point.X); writer.Write(point.Y); writer.Write(point.Z);
                    writer.Write(normal.X); writer.Write(normal.Y); writer.Write(normal.Z);
                    writer.Write(uv.X); writer.Write(uv.Y);
                }
                foreach (var index in verts.TriangleIndices) writer.Write(index);
                return;
            }
            default: throw new InvalidDataException("Unknown resource type");
        }
    }
    if (mode is "sets" or "cache" or "mapping" or "world" or "mesh") { DecodeResource(); return; }
    T LoadJson<T>(string file, EntityProxySerializationContext proxies = null)
    {
        using var context = Context(File.OpenRead(file), proxies);
        return new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<T>().Deserialize(context);
    }
    var binary = Path.Combine(folder, "grid.json.vrb");
    EntityBundle bundle;
    if (File.Exists(binary))
    {
        using var snapshot = File.OpenRead(Path.Combine(folder, "snapshot.vrb"));
        var schemas = Read<EOBUpdateContext>(snapshot);
        if (mode is "schema" or "verify" or "baseline" or "review")
        {
            using var context = Context(new FileStream(args[5], FileMode.CreateNew));
            new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<EOBUpdateContext>().Serialize(context, schemas);
        }
        using var input = File.OpenRead(binary);
        var ids = new EntityProxySerializationContext();
        bundle = Read<EntityBundle>(input, ids);
        if (mode is "baseline" or "review" && ids.IdToEntity.Values.Except(bundle.Entities).Any())
            throw new InvalidDataException("A component references an entity outside this bundle");
        if (mode == "baseline" && !Encode(schemas).SequenceEqual(Encode(LoadJson<EOBUpdateContext>(args[5]))))
            throw new InvalidDataException("Snapshot cannot round-trip through native JSON");
    }
    else
    {
        var proxies = new EntityProxySerializationContext();
        if (mode == "edit")
        {
            using var input = File.OpenRead(Path.Combine(args[6], "grid.json.vrb"));
            var original = Read<EntityBundle>(input, proxies);
            var shadow = LoadJson<EntityBundle>(args[7], proxies);
            bundle = LoadJson<EntityBundle>(Path.Combine(folder, "grid.json"), proxies);
            // Reuse untouched components directly. JSON can round packed values.
            // Require every component we DO change to survive a control round trip.
            var keep = JsonSerializer.Deserialize<int[][]>(File.ReadAllText(args[8]));
            var before = Encode(original);
            foreach (var row in keep)
            {
                var src = original.Builders[row[0]];
                var control = shadow.Builders[row[0]];
                var dst = bundle.Builders[row[3]];
                if (row[1] >= 0)
                {
                    src = src.ObjectBuilders.OfType<HierarchyComponentObjectBuilder>().Single().Children[row[1]];
                    control = control.ObjectBuilders.OfType<HierarchyComponentObjectBuilder>().Single().Children[row[1]];
                    if (row[2] >= 0)
                        dst = dst.ObjectBuilders.OfType<HierarchyComponentObjectBuilder>().Single().Children[row[2]];
                }
                foreach (var slot in row.Skip(4))
                {
                    control.ObjectBuilders[slot] = src.ObjectBuilders[slot];
                    if (row[2] != -2) dst.ObjectBuilders[slot] = src.ObjectBuilders[slot];
                }
            }
            if (!before.SequenceEqual(Encode(shadow)))
                throw new InvalidDataException("An edited component loses data in native JSON");
        }
        else bundle = LoadJson<EntityBundle>(Path.Combine(folder, "grid.json"), proxies);
        if (mode is "create" or "edit")
        {
            using var schema = Context(File.OpenRead(Path.Combine(folder, "snapshot.json")));
            Save("snapshot.vrb", new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<EOBUpdateContext>().Deserialize(schema));
        }
    }
    if (mode is "verify" or "equipment" or "baseline" or "review" || mode == "named" && args.Length > 5)
    {
        var proxies = new EntityProxySerializationContext();
        if (mode == "review")
        {
            // Compare using the patch's stable proxy IDs even after removals.
            var ids = JsonSerializer.Deserialize<int[]>(File.ReadAllText(args[7]));
            if (ids.Length != bundle.Entities.Count) throw new InvalidDataException("Entity count changed");
            for (int i = 0; i < ids.Length; i++)
                proxies.EntityToId.Add(bundle.Entities[i], ids[i]);
        }
        using var context = Context(new FileStream(mode is "equipment" or "named" ? args[5] : args[6], FileMode.CreateNew), proxies);
        new Keen.VRage.Library.Serialization.Json.JsonStreamSerializer<EntityBundle>().Serialize(context, bundle);
    }
    var paint = args.Length > 4 && args[4] == "paint" ?
        JsonSerializer.Deserialize<Dictionary<string, float[]>>(File.ReadAllText(args[6])) : null;
    var repairs = mode == "paint" ?
        JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(args[7])) : null;
    var debugNames = new Dictionary<string, string>();
    var grids = new List<object>();
    foreach (var grid in bundle.Builders)
    {
        if (!grid.ObjectBuilders.OfType<CubeGridObjectBuilder>().Any()) continue;
        var address = grids.Count.ToString();
        if (repairs != null && repairs.Remove(address, out var gridName)) grid.DebugName = gridName;
        if (mode is "schema" or "named") debugNames[address] = grid.DebugName;
        var world = grid.ObjectBuilders.OfType<WorldTransformComponentObjectBuilder>().Single().Transform;
        var blocks = new List<object>();
        foreach (var child in grid.ObjectBuilders.OfType<HierarchyComponentObjectBuilder>().SelectMany(h => h.Children))
        {
            var block = child.ObjectBuilders.OfType<CubeBlockObjectBuilder>().Single();
            var key = $"{address}/{blocks.Count}";
            if (repairs != null && repairs.Remove(key, out var blockName)) child.DebugName = blockName;
            if (mode is "schema" or "named") debugNames[key] = child.DebugName;
            if (paint != null && paint.Remove(key, out var color))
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
    if (repairs?.Count > 0) throw new InvalidDataException("Unknown DebugName target");
    if (paint != null || mode is "create" or "edit") Save("grid.json.vrb", bundle);
    using var output = new FileStream(args[3], FileMode.CreateNew);
    if (mode is "schema" or "named")
        JsonSerializer.Serialize(output, new { roots = bundle.Roots, grids, debugNames });
    else JsonSerializer.Serialize(output, new { roots = bundle.Roots, grids });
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
