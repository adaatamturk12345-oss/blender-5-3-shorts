"""Shared local renderer for agent-authored storyboards."""
import argparse
import array
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import multiprocessing
import tempfile
import wave

from finish import encode
from setup_voice import ROOT
from voice import STYLES, speak

RATE = 48000


def validate(plan):
    if not plan.get("topic") or not plan.get("sources"):
        raise ValueError("Provide topic and sources")
    if not 1 <= len(plan["beats"]) <= 32:
        raise ValueError("Expected 1–32 shots")
    for b in plan["beats"]:
        if b["style"] not in STYLES or b["fx"] not in {"sweep","none","hit","metal"}:
            raise ValueError("Unknown style or effect")
        if b["scene"] not in {"model","wave","crest","tank","street","aftermath","design"}:
            raise ValueError("Unknown scene")
        if b["scene"]=="design":
            from design import check
            check(b["parts"])
        if b["scene"]=="model":
            name=b["asset"]
            if not name.isascii() or not name.replace("_","").isalnum() or not (ROOT/"assets"/(name+".glb")).is_file():
                raise ValueError("Missing or invalid local GLB")
        if not 1 <= len(b["text"].split()) <= 25 or any(c in b["text"] for c in "\n\r[]{}<>"):
            raise ValueError("Use short plain narration")


def effect(kind,n):
    samples=array.array("h",[0])*n
    if kind=="none":
        return samples.tobytes()
    rng=random.Random(8)
    low=0
    for i in range(min(n,RATE)):
        t=i/RATE
        low=.95*low+.05*rng.uniform(-1,1)
        if kind=="sweep":
            y=(low*1.45+.24*math.sin(2*math.pi*(130*t-49*t*t)))*math.sin(math.pi*t)**2
        elif kind=="metal":
            y=(.27*math.sin(4200*t)+.18*math.sin(6750*t)+low)*math.exp(-8*t)
        else:
            y=(.72*math.sin(2*math.pi*(128*t-58*t*t))+.18*math.sin(1560*t)+1.4*low)*math.exp(-6*t)
        samples[i]=int(30000*max(-1,min(1,y))*min(1,i/150,(n-i)/200))
    return samples.tobytes()


def write_wav(file, data):
    with wave.open(str(file),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE","not compressed"))
        w.writeframes(data)


def stamp(seconds):
    msec=round(seconds*1000)
    return f"00:{msec//60000:02}:{msec//1000%60:02},{msec%1000:03}"


def captions(text, start, duration, folder):
    words=text.split()
    # Prefer the provider's real character clock when it matches the script.
    alignment=folder/"alignment.json"
    if alignment.exists():
        a=json.loads(alignment.read_text())
        if a and text in "".join(a["characters"]):
            pos="".join(a["characters"]).index(text)
            times=[]
            for word in words:
                pos="".join(a["characters"]).index(word,pos)
                times.append(a["character_start_times_seconds"][pos])
                pos+=len(word)
            if times[-1]>=duration:
                times=[]
        else:
            times=[]
    else:
        times=[]
    if not times:
        weights=[len(w)+2+int(w.endswith((".",",","?","!")))*3 for w in words]
        times=[duration*sum(weights[:i])/sum(weights) for i in range(len(words))]
    times.append(duration)
    i=0
    while i<len(words):
        j=i+1
        while j<len(words) and j-i<4 and len(" ".join(words[i:j+1]))<=20 and not words[j-1].endswith((".","!","?")):
            j+=1
        yield (stamp(start+times[i]),stamp(start+times[j])," ".join(words[i:j]).upper())
        i=j


def prepare(plan, out, args):
    validate(plan)
    if getattr(args,"bilingual",False):
        from dual import prepare_pair
        return prepare_pair(plan,out,args)
    fps=15 if args.profile=="draft" else 30
    plan.update(fps=fps,profile=args.profile,engine=args.engine,voice=args.voice)
    voice,fx=bytearray(),bytearray()
    subs=[]
    for i,b in enumerate(plan["beats"]):
        folder=out/str(i)
        folder.mkdir()
        data,pause=speak(b,args.engine,args.voice,folder)
        length=len(data)//2
        frames=math.ceil((length/RATE+pause/1000)*fps)
        total=frames*RATE//fps
        b.update(frames=frames,dir=str(folder))
        for start,end,line in captions(b["text"],len(voice)/(2*RATE),length/RATE,folder):
            subs.append(f"{len(subs)+1}\n{start} --> {end}\n{line}\n")
        voice.extend(data+bytes(2*(total-length)))
        fx.extend(effect(b["fx"],total))
    write_wav(out/"voice.wav",voice)
    write_wav(out/"fx.wav",fx)
    (out/"frames").mkdir()
    (out/"frames"/"captions.srt").write_text("\n".join(subs),encoding="utf8")
    (out/"job.json").write_text(json.dumps(plan,indent=2,ensure_ascii=False),encoding="utf8")
    (out/"credits.txt").write_text("AI-generated narration. Illustrative 3D reconstruction.\n"+"\n".join(plan["sources"]),encoding="utf8")


def assemble(out):
    plan=json.loads((out/"job.json").read_text(encoding="utf8"))
    frames=out/"frames"
    n=0
    for i,b in enumerate(plan["beats"]):
        for f in range(1,b["frames"]+1):
            src=out/str(i)/"png"/f"shot_{f:04}.png"
            n+=1
            dest=frames/f"shot_{n:04}.png"
            try:
                os.link(src,dest)
            except OSError:
                if dest.exists():
                    raise
                shutil.copyfile(src,dest)
    result=out/"film.mp4"
    if plan.get("bilingual"):
        subprocess.run(["ffmpeg","-loglevel","error","-n","-framerate",str(plan["fps"]),
                        "-start_number","1","-i",str(frames/"shot_%04d.png"),
                        "-i",str(out/"mix-en.wav"),"-c:v","libx264","-pix_fmt","yuv420p",
                        "-crf","17","-c:a","aac","-b:a","192k","-movflags","+faststart",
                        "-metadata:s:a:0","language=eng",str(result)],check=True)
    else:
        encode(argparse.Namespace(frames=frames,fps=plan["fps"],voice=out/"voice.wav",
               fx=out/"fx.wav",captions=True,output=result))
    meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(result)]))
    streams={s["codec_type"]:s for s in meta["streams"]}
    video=streams["video"]
    if video["width"]*16!=video["height"]*9 or int(video["nb_frames"])!=n or abs(float(streams["audio"]["duration"])-n/plan["fps"])>.08:
        raise ValueError("Unexpected dimensions, frame count or audio duration")
    print("Validated",result,n,"frames")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("--engine",choices=["kokoro","openai","eleven"],default="kokoro")
    p.add_argument("--voice")
    p.add_argument("--bilingual",action="store_true")
    group=p.add_mutually_exclusive_group()
    group.add_argument("--de-engine",choices=["windows","openai","eleven"],default="windows")
    group.add_argument("--de-wav-dir",type=Path)
    p.add_argument("--de-voice")
    p.add_argument("--profile",choices=["draft","preview","final"],default="draft")
    p.add_argument("--audio-only", action="store_true")
    p.add_argument("--hook", action="store_true")
    p.add_argument("--blender",default=os.getenv("BLENDER") or shutil.which("blender") or
        r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
    args=p.parse_args()
    if (args.de_wav_dir or args.de_voice or args.de_engine!="windows") and not args.bilingual:
        p.error("Use --bilingual for German options")
    if not all(shutil.which(c) for c in ("ffmpeg","ffprobe")):
        p.error("Install FFmpeg and FFprobe")
    if not args.audio_only and not shutil.which(args.blender):
        p.error("Set BLENDER to the executable path")
    plan=json.loads(args.plan.read_text(encoding="utf-8-sig"))
    if args.hook:
        plan["beats"]=plan["beats"][:3]
    (ROOT/"runs").mkdir(exist_ok=True)
    out=Path(tempfile.mkdtemp(dir=ROOT/"runs",prefix="film-"))
    print(out,flush=True)
    # Keep the ONNX runtime out of the render process and release model memory.
    worker=multiprocessing.get_context("spawn").Process(target=prepare,args=(plan,out,args))
    worker.start()
    worker.join()
    if worker.exitcode:
        raise SystemExit("Narration failed. Inspect the preceding error.")
    if not args.audio_only:
        subprocess.run([args.blender,"-b","--offline-mode","--factory-startup","--python-exit-code","1",
                        "-P",str(ROOT/"film_scene.py"),"--",str(out/"job.json")],check=True)
        assemble(out)


if __name__=="__main__":
    main()
