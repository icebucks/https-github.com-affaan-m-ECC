"""Narration: Piper TTS (local, free) per line + word timings (faster-whisper).
lines: list of dicts {text, say?, gap?}. Returns timing dict, cached in <out>/<name>_voice.json."""
import hashlib, json, os, re, wave
import numpy as np
import soundfile as sf

ENGINE = os.environ.get("BLT_TTS", "kokoro")                         # kokoro (natürlicher) | piper
KOKORO_VOICE = os.environ.get("BLT_KOKORO_VOICE", "am_michael")
KOKORO_SPEED = float(os.environ.get("BLT_KOKORO_SPEED", "1.08"))
KOKORO_PY = "/home/user/.venv-clipsai/bin/python"
VOICE = os.environ.get("BLT_VOICE", "/root/.cache/piper-en/en_US-ryan-high.onnx")
SPEED = float(os.environ.get("BLT_SPEED", "0.9"))      # piper length_scale (<1 = faster)
SR = 24000 if os.environ.get("BLT_TTS", "kokoro") == "kokoro" else 22050


def _tok(s): return [w for w in re.split(r"\s+", s.strip()) if w]


def _tts(voice, text, path):
    from piper import SynthesisConfig
    cfg = SynthesisConfig(length_scale=SPEED, noise_scale=0.6, noise_w_scale=0.75)
    with wave.open(path, "wb") as wf:
        voice.synthesize_wav(text, wf, syn_config=cfg)


def _trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x
    return x[max(0, idx[0] - int(0.02 * SR)): idx[-1] + int(0.06 * SR)]


def narrate(lines, out_dir, name):
    os.makedirs(out_dir, exist_ok=True)
    key = hashlib.md5(json.dumps([lines, ENGINE, VOICE, SPEED, KOKORO_VOICE, KOKORO_SPEED]).encode()).hexdigest()[:10]
    jpath = f"{out_dir}/{name}_voice.json"; wpath = f"{out_dir}/{name}_voice.wav"
    if os.path.exists(jpath) and os.path.exists(wpath):
        d = json.load(open(jpath))
        if d.get("key") == key: return d
    from faster_whisper import WhisperModel
    import subprocess
    if ENGINE == "kokoro":
        job = dict(voice=KOKORO_VOICE, speed=KOKORO_SPEED, items=[dict(text=ln.get("say", ln["text"]), out=f"{out_dir}/_l{i}.wav") for i, ln in enumerate(lines)])
        json.dump(job, open(f"{out_dir}/_tts.json", "w"))
        subprocess.run([KOKORO_PY, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tts_kokoro.py"), f"{out_dir}/_tts.json"], check=True)
    else:
        from piper import PiperVoice
        voice = PiperVoice.load(VOICE)
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    t = 0.15; chunks = [np.zeros(int(0.15 * SR))]; out_lines = []; words = []
    for i, ln in enumerate(lines):
        tmp = f"{out_dir}/_l{i}.wav"
        if ENGINE != "kokoro": _tts(voice, ln.get("say", ln["text"]), tmp)
        x, sr = sf.read(tmp, dtype="float32"); os.remove(tmp)
        if sr != SR:
            from scipy.signal import resample_poly
            g = np.gcd(SR, sr); x = resample_poly(x, SR // g, sr // g).astype("float32")
        x = _trim(x); dur = len(x) / SR
        from scipy.signal import resample_poly
        g16 = np.gcd(16000, SR); x16 = resample_poly(x, 16000 // g16, SR // g16).astype("float32")   # whisper expects 16 kHz
        segs, _ = model.transcribe(x16, language="en", word_timestamps=True, beam_size=1)
        ww = [w for s in segs for w in s.words]
        toks = _tok(ln["text"]); says = _tok(ln.get("say", ln["text"]))
        if len(ww) == len(says) == len(toks):
            tim = [(max(0, w.start), min(dur, w.end)) for w in ww]
        else:   # proportional by characters inside the spoken span
            a = ww[0].start if ww else 0.0; b = ww[-1].end if ww else dur
            L = np.cumsum([0] + [len(k) + 1 for k in toks]); L = L / L[-1]
            tim = [(a + (b - a) * L[k], a + (b - a) * L[k + 1]) for k in range(len(toks))]
            print(f"  [voice] line {i}: whisper {len(ww)} words vs script {len(toks)} -> proportional")
        for k, (tok, (s0, s1)) in enumerate(zip(toks, tim)):
            words.append(dict(w=tok, t0=round(t + s0, 3), t1=round(t + s1, 3), line=i, k=k))
        out_lines.append(dict(t0=round(t, 3), t1=round(t + dur, 3), text=ln["text"]))
        chunks.append(x); gap = ln.get("gap", 0.22); chunks.append(np.zeros(int(gap * SR)))
        t += dur + gap
    y = np.concatenate(chunks); y = y / max(1e-6, np.abs(y).max()) * 0.89
    sf.write(wpath, y, SR)
    d = dict(key=key, dur=round(len(y) / SR, 3), lines=out_lines, words=words, wav=wpath)
    json.dump(d, open(jpath, "w"), indent=1)
    return d
