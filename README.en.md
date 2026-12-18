# K-07 Workshop

[中文](README.md) · [Editable model](assembly/Assembly.blend) · [48-second assembly film](https://github.com/heqian1006-alt/K07-Workshop/releases/latest/download/K07-Assembly-48s.mp4)

A Python-driven mech built in Blender. Inspect 362 meshes, modify the turbine, or animate the machine from the feet up. The 12 shots include a full turntable, an exploded view and a transition from wireframe to coated metal.

![Assembly sequence](docs/assembly.jpg)

## Quick start

- **Explore** — Open `assembly/Assembly.blend` in Blender 5.3. It is a scene library, so a library-file warning may appear. Select **K07 | Workshop** and press Numpad 0.
- **Model** — Open [reactor.py](examples/reactor.py) in Blender's Text Editor and press Alt + P. It adds a separate scene with a 120-frame spinning rotor. No external packages required.
- **Animate** — Download the entire repository. With the supplied Assembly.blend open, load the adjacent `animate.py` from disk in Blender's Text Editor and run it. Open the new **K07 • Assembly** scene in K07_Build.blend. The script refuses to overwrite a previous build.
- **Render** — Reopen the original model in a writable checkout. Run `assembly/extract.py` in Blender to reset the pose and regenerate parts.json and hull.bin (~332 MiB). Save custom animation elsewhere first. Follow the [shell commands in the main guide](README.md#输出-gpu-版短片). Use `python gpu.py video` for libx264 or `python gpu.py nvenc` for NVIDIA encoding. Both require OpenGL 4.3. The standalone renderer reads timeline.py, not edits to Blender keyframes.
- **Study** — The model and film folders contain production scripts. They depend on earlier scenes, textures and shot data not distributed here. The full cinematic film cannot be rebuilt from this release.

Tested on Windows with Blender 5.3.0 and Python 3.10. [MIT](LICENSE) covers code and text. [CC BY 4.0](LICENSE-MODEL.txt) covers the model, part metadata, preview images and release video. Commercial use and adaptations are welcome with attribution. Credit **[K-07 Workshop by heqian1006-alt](https://github.com/heqian1006-alt/K07-Workshop)**, link [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and indicate changes. Third-party trademarks, film footage and music are excluded.
