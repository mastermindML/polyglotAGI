---
name: games
description: Engines, gameplay, shaders and tools.
languages: C++, C#, GDScript, Lua, Rust, HLSL, GLSL, WGSL
---

# Games and graphics

Engines, gameplay, shaders and tools.

| Area | Languages | Used for |
|---|---|---|
| Engines | C++, Rust | Rendering, physics, audio |
| Gameplay | C# (Unity), C++ (Unreal), GDScript (Godot), Lua | Rules and behaviour |
| Shaders | HLSL, GLSL, WGSL | Work on the GPU |

## Rules for the code

- Keep game speed independent of frame rate.
- Avoid allocating memory every frame.
- State the engine and its version.
- In a networked game, let the server decide.
- Offer remapped controls, subtitles and reduced motion.
