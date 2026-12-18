"""Beat-level direction. No automatic calls to paid services."""
import base64
import json
import os
import re
import subprocess
import urllib.request
import wave
from functools import lru_cache
from setup_voice import weights

# Kokoro speed, pitch ratio, breath in ms, Eleven v3 cue, OpenAI direction.
STYLES = {
    "hook": (1.08, 1.065, 115, "excited", "Open mid-action. Challenge the listener, rising pitch, emphatic verb. No announcer greeting."),
    "rush": (1.14, 1.04, 65, "rushed", "Accelerate with controlled urgency. Punch the verb and keep numbers clear."),
    "suspense": (.99, .99, 235, "curious", "Lean in, quiet and tense. Slow on the final word, then stop."),
    "reveal": (1.04, 1.065, 165, "surprised", "Sudden realization. Hit the surprising noun hard, then fall in pitch."),
    "explain": (1.08, 1.01, 90, "thoughtful", "Explain conversationally, make each contrast audible. Avoid a level cadence."),
    "gravity": (.96, .98, 280, "serious", "Lower your register. Restrained and respectful. No manufactured excitement."),
}


def post(url, headers, data):
    req = urllib.request.Request(url, json.dumps(data).encode(),
                                 {"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=150) as response:
        return response.read()


@lru_cache(maxsize=1)
def local():
    import onnxruntime as ort
    ort.disable_telemetry_events()
    from kokoro_onnx import Kokoro
    return Kokoro(*weights())


def speak(beat, engine, voice, folder, language="en", recording=None):
    speed, pitch, pause, tag, direction = STYLES[beat["style"]]
    text = beat["text"]
    raw, wav = folder/"take.wav", folder/"voice.wav"
    if engine == "recorded":
        raw = recording
    elif engine == "windows":
        from windows_voice import synthesize
        synthesize(text, voice, speed, raw)
    elif engine == "kokoro":
        if language != "en":
            raise ValueError("This Kokoro bundle only supports English in Studio")
        import soundfile as sf
        # Pitch and speaking rate are applied together to preserve consonants.
        samples, hz = local().create(text, sentence_pause=.12, voice=voice or "am_michael",
                                     lang="en-us", speed=speed/pitch)
        from performance import perform
        samples = perform(samples,beat["style"])
        sf.write(raw, samples, hz)
    elif engine == "openai":
        raw.write_bytes(post("https://api.openai.com/v1/audio/speech",
            {"Authorization": "Bearer "+os.environ["OPENAI_API_KEY"]},
            {"model": "gpt-4o-mini-tts", "voice": voice or "cedar",
             "input": text, "response_format": "wav",
             "instructions": ("Speak natural standard German for Germany. Keep a consistent documentary voice. " if language=="de" else "Same American documentary storyteller throughout. ")+direction}))
    elif engine == "eleven":
        vid = voice or os.environ["ELEVENLABS_VOICE_ID"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", vid):
            raise ValueError("Invalid voice id")
        result = json.loads(post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps",
            {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
            {"model_id": "eleven_v3", "language_code":language, "text": f"[{tag}] {text}"}))
        raw = folder/"take.mp3"
        raw.write_bytes(base64.b64decode(result["audio_base64"]))
        (folder/"alignment.json").write_text(json.dumps(result.get("alignment")))
    else:
        raise ValueError(engine)
    chain = f"aresample=24000,asetrate={round(24000*pitch)},aresample=48000," if engine in ("kokoro","windows") else ""
    chain += "highpass=f=70,acompressor=threshold=0.12:ratio=2:attack=10:release=100,loudnorm=I=-17:TP=-2:LRA=8"
    subprocess.run(["ffmpeg","-loglevel","error","-n","-protocol_whitelist","file","-i",str(raw),"-af",chain,
                    "-ar","48000","-ac","1","-c:a","pcm_s16le",str(wav)], check=True)
    with wave.open(str(wav)) as f:
        data = f.readframes(f.getnframes())
    if len(data) < 9600 or max(map(abs,memoryview(data).cast("h"))) < 500:
        raise ValueError("Silent or empty take")
    return data, pause
