# 3D Model Asset Directory for Blender 3D Pipeline

Place local 3D CAD models here to render custom engineering explainers via the `--visuals blender_3d` pipeline.

### Supported File Formats
- `.glb` / `.gltf` (glTF 2.0 Binary / JSON) - *Recommended, preserves PBR materials & hierarchy*
- `.obj` (Wavefront OBJ + MTL)
- `.stl` (Stereolithography 3D CAD mesh)

### Usage
Run Pipeline 2 Style B with `./reel` or `orchestrate.py`:
```zsh
./reel p2 --style b --topic "How a Jet Engine Turbine Works" --model assets/3d_models/turbine.glb --duration 15 --upload none
# Or via orchestrator:
./venv/bin/python orchestrate.py --topic "How a Jet Engine Turbine Works" --visuals blender_3d --model turbine.glb --tts kokoro --upload none
```

If `--model` is omitted, the router automatically checks this directory for filenames matching topic keywords (e.g. `jet_engine.glb`, `piston.obj`, `motor.stl`).

### Auto-Centering & Studio Lighting
The engine automatically:
1. Calculates the combined world-space bounding box.
2. Centers the model at `(0, 0, 0.1)`.
3. Scales the model uniformly to fit vertical 9:16 safe margins (`max dimension = 3.0 units`).
4. Applies dark studio 3-point lighting + 5-shot cinematic camera choreography.
5. Emits beat-synchronized glowing 3D callout badges.
