# Promo video

`CyberSec-AI-Agent-ad.mp4`: 48-second 16:9 advert (1920×1080, 30 fps, H.264 + AAC) with an original synthesized soundtrack.

To re-render after editing the scenes in `ad.html` or the music in `music.py` (needs Node with Playwright, Python with numpy, and ffmpeg):

```bash
cd docs/promo
python3 music.py
ffmpeg -y -i music_raw.wav -af "aecho=0.8:0.5:60|120:0.18|0.10,highpass=f=28,loudnorm=I=-15:TP=-1.5:LRA=9" music.wav
node render.js        # writes CyberSec-AI-Agent-ad.mp4
```

## AI Guardians SOC introduction (with voice-over)

`AI-Guardians-SOC-Intro.mp4`: a 3-minute introduction (1920×1080, 30 fps, H.264 + AAC) in the sales-deck theme. It has an English voice-over at 1.3× speed, an original soundtrack, and screenshots from a demo portal with sample data only. Designed and developed by RJ Nehra and the Tech Guardians team.

The sources are in `intro/`. To re-render:

1. Put the deck screenshots and `logo.png` beside `intro.html`.
2. Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx GitHub release, and run `pip install kokoro-onnx soundfile`.
3. Run `python3 vo.py 1.3`, `python3 timeline.py`, `python3 music.py` and `node render.js video`.
4. Mix the voice over the music with ffmpeg (sidechain ducking), then mux the audio into the video.
