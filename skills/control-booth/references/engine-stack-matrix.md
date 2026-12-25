# Engine Stack Matrix & Jargon Audit

Audit pasted chat jargon and ambitious cross-engine demands against the **actual active stack**. Keep valid native wins idiomatically; let cross-engine fiction and stale docs fall away silently without lecturing. Run `python scripts/stack_probe.py` first whenever host tooling is uncertain.

| Active stack | Real native strengths to lean on | Common chat-jargon fiction to silently drop/translate | Fast live preview path |
|---|---|---|---|
| **Web / Three.js / WebGPU** | InstancedMesh, PMREM environment maps, ACESFilmicToneMapping, directional shadow cascades, custom GLSL/WGSL shaders, Web Audio procedural foley, Canvas2D HUD | `DLSS 5`, `Nanite`, `Lumen`, `Hardware Ray Reconstruction` → translate to baked/PMREM reflections, crisp shadows, post-bloom, stylized PBR | Local Vite dev server (`127.0.0.1:<port>`) + off-stage headless capture |
| **Roblox Studio (Luau + Rojo)** | `Future` lighting technology, `SurfaceAppearance` PBR maps, `Atmosphere` + `BloomEffect`, `LinearVelocity`/`AlignOrientation`, Rojo live sync, modular `ReplicatedStorage` | `Path tracing`, `DirectX 12 bindless`, `Nanite`, `Blender modifier stack at runtime` → translate to `Future` shadows, crisp PBR `SurfaceAppearance`, clean low-poly/stylized silhouette | Rojo sync into active Studio place + dedicated Showcase staging pad |
| **Unreal Engine 5** | Lumen GI/reflections, Nanite virtualized geometry, Niagara GPU particles, Control Rig + Full-Body IK, MetaSounds, Enhanced Input | Web DOM hacks or Roblox Luau patterns; conflicting baked-GI + dynamic Lumen flags simultaneously → pick one coherent lighting pipeline | Play-In-Editor (PIE) + off-stage viewport capture |
| **Godot 4** | Forward+ SDFGI/VoxelGI, `GPUParticles3D`, `AnimationTree` blend spaces, GDScript/C# clean scene composition, instant headless/CLI run | `Nanite`, `DLSS 5`, Unity MonoBehaviour idioms → translate to Godot `MultiMeshInstance3D`, Forward+ volumetric fog, clean `.tscn` subscenes | `godot --path <dir>` off-stage check + live editor reload |
| **Unity (URP / HDRP)** | URP/HDRP post-processing volumes, Cinemachine impulse screenshake, Shader Graph, Animator state machines, Prefab variants | Cross-pipeline shaders (mixing Built-in / URP / HDRP calls) → match the active render pipeline asset | Editor Play Mode + Console error check |
| **Blender (`bpy`)** | Principled BSDF PBR shaders, Cycles path tracing (denoised), EEVEE Next real-time preview, Geometry Nodes, headless CLI renders (`blender -b file.blend -o out -f 1`) | Game-loop input terms (`coyote time`, `hitstop`) inside a pure still-render scene → focus on lighting, camera lens, roughness/bump variation, composition | Headless `blender -b` PNG render straight into `precut_gate.py --frame` |

## Auditing Bystander Jargon ("Heckler Filter")

1. **Real & native to active stack** (e.g., `Trowbridge-Reitz GGX` roughness, `ACES` tonemapping, `contact shadows`, `hitstop`) → adopt cleanly in idiomatic engine code.
2. **Real elsewhere, absent here** (e.g., `Nanite` in Three.js, `DLSS` in Roblox) → shed the buzzword silently; fulfill the underlying visual intent with the active stack's peak native primitive.
3. **Pure troll techno-babble or obsolete docs** (e.g., *"multiply the memorabilia aspect ratio of the context window"*, deprecated 5-year-old APIs) → drop quietly; if the director explicitly asks *"is that even true?"*, answer in one dry straight-man sentence.
4. **Real external tool, currently unwired** (e.g., ElevenLabs audio, Tripo3D mesh gen, Blender CLI absent per `stack_probe.py`) → substitute the strongest reachable native path (procedural Web Audio SFX, clean procedural mesh) and flag the missing wire in one plain line so the director can hook it up or skip it.
