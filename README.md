# Uncharted Studio

A small, original video-rendering prototype for Uncharted Evidence. It does not publish videos or generate research, and is not MoneyPrinterTurbo.

## First test
Run the Render preview workflow under Actions and download the artifact. It uses the standard Ubuntu runner; no API keys, credits, paid runners or external stock footage. The example is an engineering preview only, not a public Short.
 
Locally: install Python 3.10+, FFmpeg, DejaVu fonts and optionally eSpeak NG. Run:
```bash
python3 render.py episodes/demo.json
```

The renderer supports one to ten English scenes with optional local images (paths relative to the episode JSON folder). It creates a 1080x1920 H.264/AAC MP4 plus a JSON validation report. For this prototype the voice is eSpeak NG or FFmpeg Flite, captions are scene-level, and there is no soundtrack.

Next: test a higher-quality TTS (Kokoro), scene-level assets and research/source checks; evaluate MoneyPrinterTurbo separately. Do not automatically publish unfinished previews. Never put credentials or private media in this public repository.
