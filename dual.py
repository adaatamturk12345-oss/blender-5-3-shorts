"""Synchronize German and English narration against one animation timeline."""
import json
import math
import os
from pathlib import Path
import subprocess
import wave

from voice import speak

LANGS = ("en", "de")
RATE = 48000


def validate_pair(plan):
    for lang in LANGS:
        meta=plan["metadata"][lang]
        if not (1 <= len(meta["title"].strip()) <= 100 and
                1 <= len(meta["description"].strip()) <= 5000):
            raise ValueError("Check title and description for "+lang)
    for i,beat in enumerate(plan["beats"],1):
        de=beat.get("de","")
        if not 1 <= len(de.split()) <= 25 or any(c in de for c in "\n\r[]{}<>"):
            raise ValueError(f"Invalid German line {i}")


def sync(lengths, pause, fps):
    frames=math.ceil((max(lengths)+pause*48)*fps/RATE)
    total=frames*RATE//fps
    return frames, [total-n for n in lengths]


def prepare_pair(plan,out,args):
    from produce import captions,effect,write_wav
    validate_pair(plan)
    fps=15 if args.profile=="draft" else 30
    engine="recorded" if args.de_wav_dir else args.de_engine
    if engine=="windows" and os.name!="nt":
        raise ValueError("Provide --de-wav-dir or a supported German engine")
    if engine=="recorded":
        for i in range(1,len(plan["beats"])+1):
            path=args.de_wav_dir/f"{i:02}.wav"
            if not path.is_file():
                raise FileNotFoundError(path)
    plan.update(fps=fps,profile=args.profile,engine=args.engine,de_engine=engine,bilingual=True)
    tracks={lang:bytearray() for lang in LANGS}
    subs={lang:[] for lang in LANGS}
    fx=bytearray()
    for i,b in enumerate(plan["beats"]):
        folder=out/str(i)
        for lang in LANGS:
            (folder/lang).mkdir(parents=True)
        rec=args.de_wav_dir/f"{i+1:02}.wav" if args.de_wav_dir else None
        de,pause=speak(dict(b,text=b["de"]),engine,args.de_voice,folder/"de","de",rec)
        en,other=speak(b,args.engine,args.voice,folder/"en")
        lengths=[len(en)//2,len(de)//2]
        frames,pads=sync(lengths,max(pause,other),fps)
        b.update(frames=frames,dir=str(folder),pad_ms=dict(zip(LANGS,[round(p/48) for p in pads])))
        if max(pads)-min(pads)>RATE*.45:
            print(f"Check shot {i+1}: shorten the longer line before final render", b["pad_ms"])
        for lang,data,line,pad in zip(LANGS,[en,de],[b["text"],b["de"]],pads):
            for start,end,text in captions(line,len(fx)/(2*RATE),len(data)/(2*RATE),folder/lang):
                subs[lang].append(f"{len(subs[lang])+1}\n{start} --> {end}\n{text}\n")
            tracks[lang].extend(data+bytes(2*pad))
        fx.extend(effect(b["fx"],frames*RATE//fps))
    (out/"frames").mkdir()
    write_wav(out/"fx.wav",fx)
    for lang in LANGS:
        write_wav(out/f"voice-{lang}.wav",tracks[lang])
        (out/f"{lang}.srt").write_text("\n".join(subs[lang]),encoding="utf8")
        mix(out,lang,len(fx)//2)
    for name,obj in [("job",plan),("metadata",plan["metadata"])]:
        (out/f"{name}.json").write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf8")
    (out/"credits.txt").write_text("AI narration / KI-Stimme · 3D illustration\n"+"\n".join(plan["sources"]),encoding="utf8")


def mix(out,lang,samples):
    graph=("[1:a]volume=0.20[fx];[0:a][fx]amix=inputs=2:normalize=0,"
           "loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,apad,"
           f"atrim=end_sample={samples}[audio]")
    dest=out/f"mix-{lang}.wav"
    subprocess.run(["ffmpeg","-loglevel","error","-n","-i",str(out/f"voice-{lang}.wav"),
                    "-i",str(out/"fx.wav"),"-filter_complex",graph,"-map","[audio]",
                    "-c:a","pcm_s16le",str(dest)],check=True)
    with wave.open(str(dest)) as track:
        if track.getframerate()!=RATE or track.getnframes()!=samples:
            raise ValueError("Audio alignment error: "+lang)
