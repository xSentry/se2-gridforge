using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.Diagnostics;
using System.Reflection;
using Keen.Game2.Simulation.Scripting;
using Keen.VRage.Scripting.Compilation;
using Keen.VRage.Scripting;
using System.IO;
AppDomain.CurrentDomain.AssemblyResolve += (_, e) =>
{
    var path = Path.Combine(args[0], new AssemblyName(e.Name).Name + ".dll");
    return File.Exists(path) ? Assembly.LoadFrom(path) : null;
};
if (args.Length != 2 || !Directory.EnumerateFiles(args[1], "*.cs", SearchOption.AllDirectories).Any()) throw new ArgumentException("Expected Game2 directory and non-empty simulation source directory");
await Run();
if (Environment.ExitCode == 0) Console.WriteLine("Installed compiler checks passed");
async Task Run()
{
    Type[] game = [typeof(Keen.VRage.Core.Render.MeshBuilder),
        typeof(Keen.VRage.Library.Utils.StringId),
        typeof(Keen.VRage.DCS.Components.Entity),
        typeof(Keen.VRage.Core.Game.Data.Blob),
        typeof(Keen.Game2.Simulation.UpdateTime),
        typeof(Keen.Game2.Client.Input.InputGameComponent),
        typeof(Keen.VRage.Physics.IPhysics),
        typeof(Keen.VRage.Multiplayer.ClientId)];
#if PLAYTEST
    var c = new ScriptCompiler();
    var desc = new ModCompilationDescriptor(ScriptingTarget.GameMod,
        [.. game.Select(t => t.Assembly), typeof(System.Text.Json.JsonTokenType).Assembly,
        typeof(System.Collections.Concurrent.ConcurrentDictionary<,>).Assembly, typeof(System.Dynamic.DynamicObject).Assembly]);
#else
    GameWhitelistProvider<ModWhitelistProvider>.AllowedAssemblies = [typeof(int), typeof(Enumerable), typeof(System.Collections.Immutable.ImmutableArray), .. game];
    GameCompilationDescriptor.MetaDatas = [.. game, typeof(System.Text.Json.JsonTokenType), typeof(System.Collections.Concurrent.ConcurrentDictionary<,>), typeof(System.Dynamic.DynamicObject)];
    var c = new ScriptCompiler();
    var desc = new ModCompilationDescriptor();
#endif
    desc.SetAssemblyBundle(new Keen.VRage.Library.Reflection.BundleInfo("GridForge", new Version(0, 0, 0, 0)));
    var scripts = Directory.GetFiles(args[1], "*.cs", SearchOption.AllDirectories).Select(f => new Script(Path.GetFileName(f), File.ReadAllText(f))).ToArray();
    // Reuse the installed parser and analyzers. This internal method can change with SE2 updates.
    var trees = (IEnumerable<CSharpSyntaxTree>)typeof(ScriptCompiler)
        .GetMethod("ParseSyntaxTrees", BindingFlags.NonPublic | BindingFlags.Instance)
        .Invoke(c, new object[] { scripts, desc });
    var comp = CSharpCompilation.Create("GridForge.Simulation", trees, desc.MetadataReferences, desc.CompilationOptions);
    var a = desc.GetAnalyzers(comp);
    CSharpGeneratorDriver.Create(a.SourceGenerators, a.AnalyzerOptions?.AdditionalFiles, desc.ParseOptions, a.AnalyzerOptions?.AnalyzerConfigOptionsProvider).RunGeneratorsAndUpdateCompilation(comp, out var output, out var gd);
    var diagnostics = await output.WithAnalyzers(a.Analyzers, a.AnalyzerOptions).GetAllDiagnosticsAsync();
    foreach (var diag in gd.Concat(diagnostics))
    {
        if (diag.Severity != Microsoft.CodeAnalysis.DiagnosticSeverity.Error && diag.Id != "AD0001")
            continue;
        Console.WriteLine(diag);
        Environment.ExitCode = 1;
    }
}
