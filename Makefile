PY=python3
SCENE=scenes/guardian.py
.PHONY: all model validate frames video preview java clean
all: video preview java
model:
	$(PY) tools/build_all.py
validate: model
	$(PY) tools/validate.py
frames: validate
	$(PY) tools/scene_render.py $(SCENE)
video: frames
	ffmpeg -y -framerate 24 -i out/frames/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out/scene.mp4
preview: model
	$(PY) tools/build_preview.py $(SCENE)
java: model
	$(PY) tools/export_java.py $(SCENE)
clean:
	rm -rf out site
