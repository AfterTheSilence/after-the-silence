# After the Silence studio
Daily pipeline: premise (season1_plan.md) -> script (episode.json) -> 6 watercolor keyframes (Figma generate_image, see frame_prompts.md)
-> `python3 -I build_episode.py episode.json FRAMES_DIR out.mp4` (voice, music, scenes, glowing-pen captions) -> GitHub release asset -> Metricool Instagram Story 08:00 ET.
Setup in a fresh machine: `pip install --break-system-packages kokoro-onnx soundfile scikit-image scipy opencv-python-headless numpy pillow font-intuitive`
then download kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx releases (tag model-files-v1.0) into this folder. ffmpeg required.
Frames are k1.png..k6.png (9:16). Output is 1080x1920, 30 fps, <=60 s, about 20 MB.

Pronunciation: add "pronounce":{"Word":"Spoken"} to the episode json to change how the narrator says a word without changing the caption. Dre is always said "Dray": every episode that names him must include "pronounce":{"Dre":"Dray"}.
