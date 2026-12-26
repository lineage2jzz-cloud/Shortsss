"""Uncharted Studio: deterministic, zero-API-cost video rendering prototype."""
import argparse, base64, json, math, shutil, subprocess, tempfile, textwrap
from pathlib import Path

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True, timeout=240)

def probe(path):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))

def wrapped(text, width):
    return "\n".join(textwrap.wrap(text, width=width, break_long_words=False))

def draw(file, font, size, y, color="white"):
    return (f"drawtext=fontfile={font}:textfile={file}:expansion=none:"
            f"fontsize={size}:fontcolor={color}:x=(w-tw)/2:y={y}:line_spacing=15")

class Narrator:
    """Explicit selection: never silently switch voices after a model failure."""
    def __init__(self, engine, voice):
        self.engine = engine
        self.voice = voice
        self.pipeline = None
        if engine == "kokoro":
            import torch
            from kokoro import KPipeline
            torch.set_num_threads(2)
            self.pipeline = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M", device="cpu")

    def speak(self, text, spoken, wav):
        if self.engine == "kokoro":
            import numpy as np
            import soundfile as sf
            chunks = [audio.detach().cpu().numpy() for _, _, audio in self.pipeline(
                text, voice=self.voice, speed=0.96) if audio is not None]
            if not chunks:
                raise RuntimeError("Kokoro returned no narration.")
            samples = np.concatenate(chunks)
            if not np.isfinite(samples).all() or np.max(np.abs(samples)) < 0.001:
                raise RuntimeError("Invalid or silent Kokoro output.")
            sf.write(wav, samples, 24000, subtype="PCM_16")
        elif shutil.which("espeak-ng"):
            run("espeak-ng","-v","en-us","-s","155","-f",spoken,"-w",wav)
        else:
            run("ffmpeg","-v","error","-y","-f","lavfi","-i",f"flite=textfile={spoken}:voice=slt",wav)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("episode", type=Path)
    p.add_argument("--output", type=Path, default=Path("out/preview.mp4"))
    p.add_argument("--tts", choices=["basic","kokoro"], default="basic")
    p.add_argument("--voice", choices=["am_michael","af_heart","am_adam","bf_emma"], default="am_michael")
    args = p.parse_args()
    narrator = Narrator(args.tts, args.voice)
    episode = json.loads(args.episode.read_text())
    scenes = episode["scenes"]
    if not 1 <= len(scenes) <= 10:
        raise ValueError("Provide 1–10 scenes.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output = args.output.resolve()
    colors = ["0x101e2c","0x24332d","0x2e243b","0x35271d"]
    with tempfile.TemporaryDirectory(prefix="uncharted-") as tmp:
        d = Path(tmp)
        clips = []
        total = 0
        for i, scene in enumerate(scenes):
            title, narration = scene["title"], scene["narration"]
            if not isinstance(title,str) or not isinstance(narration,str) or not 1 <= len(title) <= 55 or not 1 <= len(narration) <= 200:
                raise ValueError("Invalid scene text length.")
            if any(len(word) > 22 for word in (title+" "+narration).split()):
                raise ValueError("Unusually long word; review caption layout.")
            name = d / f"scene{i}"
            spoken = name.with_suffix(".txt")
            spoken.write_text(narration, encoding="utf-8")
            wav = name.with_suffix(".wav")
            narrator.speak(narration, spoken, wav)
            duration = float(probe(wav)["format"]["duration"]) + 0.5
            total += duration
            if total > 60:
                raise ValueError("Preview exceeds 60 seconds; shorten the script.")
            heading = d / f"heading{i}.txt"
            heading.write_text(wrapped(title.upper(), 16), encoding="utf-8")
            caption = d / f"caption{i}.txt"
            caption.write_text(wrapped(narration, 26), encoding="utf-8")
            badge = d / f"label{i}.txt"
            badge.write_text(f"UNCHARTED STUDIO  /  PREVIEW {i+1:02d}", encoding="utf-8")
            clip = name.with_suffix(".mp4")
            bg = scene.get("image")
            if bg:
                root = args.episode.parent.resolve()
                asset = (root / bg).resolve()
                if not asset.is_relative_to(root) or not asset.is_file():
                    raise ValueError("Image must be a local file inside the episode folder.")
                if asset.suffix == ".b64":
                    if asset.stat().st_size > 2_000_000:
                        raise ValueError("Encoded preview image exceeds size limit.")
                    decoded = d / f"image{i}.jpg"
                    decoded.write_bytes(base64.b64decode(asset.read_text().strip(), validate=True))
                    asset = decoded
                panel, count = scene.get("panel", 0), scene.get("panels", 1)
                if not isinstance(panel, int) or not isinstance(count, int) or not 1 <= count <= 6 or not 0 <= panel < count:
                    raise ValueError("Invalid panel index.")
                motion = scene.get("motion", "push")
                frames = max(2, math.ceil(duration*FPS))
                if motion == "push":
                    z = f"1.02+0.14*on/{frames-1}"
                    x, y = "iw/2-iw/zoom/2", "ih/2-ih/zoom/2"
                elif motion == "pull":
                    z = f"1.16-0.14*on/{frames-1}"
                    x, y = "iw/2-iw/zoom/2", "ih/2-ih/zoom/2"
                elif motion == "drift":
                    z = "1.15"
                    x, y = f"(iw-iw/zoom)*(0.15+0.7*on/{frames-1})", "ih/2-ih/zoom/2"
                else:
                    raise ValueError("Unknown motion style.")
                inp = ["-i",asset]
                filters = [f"crop=iw/{count}:ih:iw*{panel}/{count}:0",
                    f"scale=1440:2560:force_original_aspect_ratio=increase","crop=1440:2560",
                    f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS}",
                    "setsar=1","drawbox=x=0:y=0:w=iw:h=260:color=black@0.48:t=fill"]
                badge.write_text("UNCHARTED EVIDENCE  /  AI ILLUSTRATION", encoding="utf-8")
                caption.write_text(wrapped(narration, 28), encoding="utf-8")
            else:
                inp = ["-f","lavfi","-i",f"color=c={colors[i%len(colors)]}:s={W}x{H}:r={FPS}"]
                filters = ["drawbox=x=60:y=80:w=960:h=1760:color=0xc9a969@0.6:t=3"]
            if bg:
                filters += [draw(badge,FONT,30,"90","0xc9a969"),
                    draw(heading,BOLD,61,"185"),
                    "drawbox=x=70:y=1190:w=940:h=460:color=black@0.72:t=fill",
                    draw(caption,FONT,45,"1420-th/2"),
                    "fade=t=in:st=0:d=0.20",f"fade=t=out:st={duration-0.24:.3f}:d=0.24","format=yuv420p"]
            else:
                filters += ["drawbox=x=96:y=280:w=888:h=3:color=0xc9a969:t=fill",
                    draw(badge,FONT,33,"150","0xc9a969"),
                    draw(heading,BOLD,72,"440"),
                    "drawbox=x=100:y=1100:w=880:h=440:color=black@0.45:t=fill",
                    draw(caption,FONT,48,"1320-th/2"),
                    "format=yuv420p"]
            run("ffmpeg","-v","error","-y",*inp,"-i",wav,"-vf",",".join(filters),
                "-af","apad","-t",f"{duration:.3f}","-r",FPS,"-c:v","libx264","-preset",("veryfast" if bg else "ultrafast"),
                "-threads","2","-crf","23","-c:a","aac","-ar","48000","-ac","1",clip)
            clips.append(clip)
        manifest = d / "concat.txt"
        manifest.write_text("".join(f"file '{c}'\n" for c in clips))
        run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",manifest,
            "-c","copy","-movflags","+faststart",output)
    info = probe(output)
    v = next(s for s in info["streams"] if s["codec_type"]=="video")
    a = next(s for s in info["streams"] if s["codec_type"]=="audio")
    assert (v["width"],v["height"],v["codec_name"],a["codec_name"]) == (1080,1920,"h264","aac")
    run("ffmpeg","-v","error","-i",output,"-f","null","-")
    report = {"width":v["width"],"height":v["height"],"duration":float(info["format"]["duration"]),
        "video_codec":v["codec_name"],"audio_codec":a["codec_name"],"scenes":len(scenes),"illustrated_scenes":sum(bool(s.get("image")) for s in scenes),
        "bytes":output.stat().st_size,"tts":args.tts,"voice":args.voice if args.tts=="kokoro" else ("espeak-ng" if shutil.which("espeak-ng") else "flite"),"paid_api_calls":0,"publication":"none","purpose":"engineering preview"}
    output.with_suffix(".json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
