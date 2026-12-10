# craftvid

Code-only Minecraft/Blockbench character, world, renderer, offline WebGL preview, Java resource pack export, and a GitHub Actions pipeline producing a 10-second 720x1280 video.

## Build

```bash
python3 tools/build_all.py
python3 tools/validate.py
python3 tools/scene_render.py scenes/guardian.py
ffmpeg -y -framerate 24 -i out/frames/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out/scene.mp4
python3 tools/build_preview.py scenes/guardian.py
python3 tools/export_java.py scenes/guardian.py
```

No third-party Python packages are required. `ffmpeg` is used only to assemble rendered PNG frames into MP4/GIF.