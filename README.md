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

## Kokoro voice experiment (v0.2)
The separate **Kokoro voice test** workflow runs the open-weight Kokoro-82M model on a standard CPU runner. Model weights are downloaded from Hugging Face; no paid inference API is called. The workflow checks the rendered output and stops on failure rather than secretly replacing the voice. It is a bounded smoke test, not an episode production schedule.
 
For an environment with Kokoro and CPU PyTorch installed:
```bash
python render.py episodes/demo.json --tts kokoro --voice am_michael --output out/kokoro.mp4
```
Available voice choices: am_michael, am_adam, af_heart, bf_emma. The basic offline engine remains the default. Both are technical previews: caption timing is scene-level and no soundtrack is included.

## Cinematic prototype (v0.3)
The example `episodes/cinematic-demo.json` uses an original AI-generated ocean triptych, included as an encoded JPEG solely for a public technical demo. The renderer accepts original or properly licensed local images, optional panel selection, and three camera treatments: push, pull and drift. It uses FFmpeg zoom/pan and fades, not a generative video model. Illustrative scenes carry an AI illustration label. The example's fictional scenes must not be presented as genuine footage.

Run the **Cinematic preview** workflow, or use `python render.py episodes/cinematic-demo.json --output out/cinematic.mp4` locally. The workflow uses Kokoro CPU narration. No publication or paid API is invoked.
