# Promo video

`CyberSec-AI-Agent-ad.mp4`: 48-second 16:9 advert (1920×1080, 30 fps, H.264 + AAC) with an original synthesized soundtrack.

To re-render after editing the scenes in `ad.html` or the music in `music.py` (needs Node with Playwright, Python with numpy, and ffmpeg):

```bash
cd docs/promo
python3 music.py
ffmpeg -y -i music_raw.wav -af "aecho=0.8:0.5:60|120:0.18|0.10,highpass=f=28,loudnorm=I=-15:TP=-1.5:LRA=9" music.wav
node render.js        # writes CyberSec-AI-Agent-ad.mp4
```

## Guardian SOC introduction (with voice-over)

`Guardian-SOC-Intro.mp4`: 1 min 49 s introduction (1920×1080, 30 fps, H.264 + AAC) with an English voice-over, an original soundtrack, and screenshots taken from a demo portal that holds sample data only. Developed by RJ Nehra, Tech Guardians.

The sources are in `intro/`. To re-render: put the screenshots and `logo.png` beside `intro.html`. Then download the Kokoro model files (`kokoro-v1.0.onnx` and `voices-v1.0.bin`, from the kokoro-onnx GitHub release), `pip install kokoro-onnx soundfile`, and run `vo.py`, `timeline.py`, `music.py` and `node render.js video`. Last, mix the audio and mux it with ffmpeg, as in the commands in this session's history.
