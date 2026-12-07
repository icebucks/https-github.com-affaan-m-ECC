"""Run with the venv that has kokoro:  /home/user/.venv-clipsai/bin/python -I tts_kokoro.py job.json
job = {"voice": "am_michael", "speed": 1.05, "items": [{"text": ..., "out": ...wav}]}  -> 24 kHz mono wavs"""
import json, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline
job = json.load(open(sys.argv[1]))
v = job.get("voice", "am_michael")
pipe = KPipeline(lang_code="b" if v.startswith("b") else "a")
for it in job["items"]:
    a = np.concatenate([x.audio.numpy() for x in pipe(it["text"], voice=v, speed=job.get("speed", 1.0))])
    sf.write(it["out"], a, 24000)
