"""Encode consecutive Blender PNGs, optional narration, pre-mixed FX and timed SRT."""
import argparse
import subprocess
from pathlib import Path


def encode(args):
    directory = Path(args.frames).resolve()
    files = sorted(directory.glob("shot_*.png"))
    if not files or any(p.name != f"shot_{i:04}.png" for i, p in enumerate(files, 1)):
        raise ValueError("Expected consecutive shot_0001.png etc.")
    duration = len(files)/args.fps
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-n", "-framerate",
           str(args.fps), "-start_number", "1", "-i", str(directory/"shot_%04d.png")]
    for track in [args.voice, args.fx]:
        if track:
            cmd.extend(["-i", str(Path(track).resolve())])
    if args.fx and not args.voice:
        raise ValueError("FX requires a voice track")
    if args.voice:
        seconds = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", args.voice]))
        if seconds > duration + 1/args.fps:
            raise ValueError("Voice exceeds picture duration")
        mix = "[1:a]aresample=48000,apad[vo];"
        if args.fx:
            mix += "[2:a]volume=0.20[fx];[vo][fx]amix=inputs=2:normalize=0[m];"
        mix += ("[m]" if args.fx else "[vo]") + f"atrim=duration={duration},loudnorm=I=-16:TP=-1.5:LRA=9[a]"
        cmd.extend(["-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-ar", "48000"])
    if args.captions:
        if not (directory/"captions.srt").is_file():
            raise ValueError("Missing captions.srt in frame directory")
        cmd.extend(["-vf", "subtitles=captions.srt:force_style='Fontname=DejaVu Sans,Fontsize=13,Bold=1,MarginV=56,MarginL=6,MarginR=6,Outline=1.25,Shadow=0.5,PrimaryColour=&H0039E9FF'"])
    subprocess.run(cmd + ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", str(Path(args.output).resolve())],
                   cwd=directory, check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("frames")
    p.add_argument("output")
    p.add_argument("--fps", type=int, default=30, choices=[15, 24, 25, 30, 50, 60])
    p.add_argument("--voice")
    p.add_argument("--fx")
    p.add_argument("--captions", action="store_true")
    encode(p.parse_args())
