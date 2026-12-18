# K-07 Workshop · 碎穹港

**一台 80 米级机甲，362 个可编辑网格，48 秒从重足到反应堆的装配动画。**

[English](README.en.md) · [下载模型](https://github.com/heqian1006-alt/K07-Workshop/releases/latest/download/Assembly.blend) · [装配短片 · MP4](https://github.com/heqian1006-alt/K07-Workshop/releases/latest/download/K07-Assembly-48s.mp4) · [完整源码包](https://github.com/heqian1006-alt/K07-Workshop/archive/refs/heads/main.zip)

![从重足、液压关节、背翼到点火和全机复位的十二个镜头](docs/assembly.jpg)

K-07 是一项用 Python 驱动 Blender 的机甲创作实验。你可以拆开每一段手指，查看膝后的液压约束，或者改动涡轮叶片的截面，再看高光怎样沿着它转动。

## 从这里开始

| 想做什么 | 入口 | 需要什么 |
| --- | --- | --- |
| 直接查看机甲 | [Assembly.blend](assembly/Assembly.blend) | Blender 5.3 |
| 从空场景生成反应堆 | [reactor.py](examples/reactor.py) | Blender 5.3 内置 Python |
| 编辑装配顺序与摄影机 | [animate.py](assembly/animate.py) · [timeline.py](assembly/timeline.py) | 下载完整仓库 |
| 渲染线框、白模与涂装过渡 | [gpu.py](assembly/gpu.py) | OpenGL 4.3、Python、FFmpeg |
| 合成环境和机械音效 | [sound60.py](film/source/sound60.py) · [mix_sfx.py](assembly/mix_sfx.py) | NumPy、SciPy |

<table><tr><td width="48%"><img src="docs/model.png" alt="机甲全身"></td><td><img src="docs/reactor.png" alt="涡轮结构"><br>在 Blender 文本编辑器打开 <code>examples/reactor.py</code>，按 Alt + P。脚本新建独立场景，生成四组网格和一台相机。按空格看 120 帧叶轮旋转。修改 <code>rotor()</code> 里的叶片数量时，记得把角度步长改为 360 除以叶片数。</td></tr></table>

### 在 Blender 中生成装配动画

1. 解压源码包，在可写目录中打开 `assembly/Assembly.blend`。模型以场景库形式保存，部分版本会提示 Library file。选择 **K07 | Workshop** 场景，按小键盘 0 进入相机。
2. 在 Blender 文本编辑器通过“打开”载入同目录的 `animate.py`，按 Alt + P。请保留脚本的磁盘路径。它读取随附的零件清单，另存为 `K07_Build.blend`。已有同名文件时先改名保存旧版。
3. 在 **K07 • Assembly** 场景播放 1–2880 帧。第 1861 帧装入胸核，第 2041 帧开始全机环绕。原始机甲仍在 Workshop 场景中。

### 输出 GPU 版短片

先从原始 `Assembly.blend` 的 Workshop 场景运行 `assembly/extract.py`，将求值网格写到同目录。脚本会更新 `parts.json` 和约 332 MiB 的 `hull.bin`，并重置当前机甲的姿态。请在副本上操作。再从仓库根目录运行以下命令。已测试 Windows、Python 3.10、Blender 5.3.0 和 NVIDIA OpenGL。

```sh
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python check.py
python film/source/sound60.py
cd assembly
python gpu.py
python gpu.py nvenc
python mix_sfx.py
ffmpeg -i build.mp4 -ss 3 -i mix_sfx.wav -t 48 -c:v copy -c:a aac -b:a 192k -movflags +faststart K07.mp4
```

`python gpu.py` 输出十二格预览。无 NVENC 时用 `python gpu.py video` 走 libx264，仍需 OpenGL。Linux 可试 `K07_EGL=1`。音效沿用原幕后片的 3 秒片头偏移。渲染会覆盖同名中间文件。Blender 工作台和 GPU 版共享时间设计，GPU 版额外使用 GLSL 材质与轮廓效果。修改 Blender 关键帧不会自动写回 Python。

## 项目边界

[各部位建模源码](model/) 与 [电影场景脚本](film/source/) 是制作档案。它们依赖历史工程、镜头数据或外部贴图，无法单靠本仓库重建原 30 秒电影。可独立运行的部分见上表。[技术说明](docs/NOTES.md) 列出了依赖和验证范围。

## 授权

- Python、GLSL、文档文字采用 [MIT](LICENSE)。
- 机甲模型、零件数据、项目预览图及发布页演示短片采用 [CC BY 4.0](LICENSE-MODEL.txt)，允许署名商用和改编。请保留许可链接并注明改动。
- 本项目为独立创作，与电影版权方无隶属关系。第三方商标、电影素材与配乐不在授权范围内。

署名示例：**K-07 Workshop by heqian1006-alt** · [项目](https://github.com/heqian1006-alt/K07-Workshop) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 已修改涂装。
