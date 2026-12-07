"""3D backgrounds for Built Like That: shots render their set in three.js (sets/scenes.js, headless Chromium),
characters/captions are drawn on top in skia and placed with the same camera projection."""
import json, math, os, subprocess
import numpy as np
import skia
from blt import W, H, FPS, lerp, ease, clamp, vignette, draw_caption

_HERE = os.path.dirname(os.path.abspath(__file__))
CHAR_PX = 506.0      # Guy height in px at s = 1
CHAR_M = 1.75        # Guy height in metres


class Cam:
    def __init__(self, pos, target, fov=48):
        self.pos, self.target, self.fov = np.array(pos, float), np.array(target, float), float(fov)

    def lerp(self, o, u):
        return Cam(self.pos + (o.pos - self.pos) * u, self.target + (o.target - self.target) * u, lerp(self.fov, o.fov, u))

    def basis(self):
        f = self.target - self.pos; f /= np.linalg.norm(f)
        r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
        u = np.cross(r, f)
        return f, r, u

    def project(self, p):
        """world point -> (screen x, screen y, pixels per metre at that depth)"""
        f, r, u = self.basis(); d = np.array(p, float) - self.pos
        z = max(1e-3, d @ f); k = 1 / math.tan(math.radians(self.fov) / 2)
        sx = (1 + (d @ r) * k / (z * W / H)) / 2 * W
        sy = (1 - (d @ u) * k / z) / 2 * H
        return sx, sy, H / 2 * k / z

    def js(self): return dict(pos=self.pos.round(4).tolist(), target=self.target.round(4).tolist(), fov=round(self.fov, 3))


def place(cam, x, z, y=0.0, height=CHAR_M):
    """screen feet position + Guy scale for a character standing at world (x, y, z)"""
    sx, sy, ppm = cam.project((x, y, z))
    return sx, sy, ppm * height / CHAR_PX


class Shot3D:
    """set: scene name in scenes.js; cams: (Cam from, Cam to); state(lt, d, t) -> dict; draw(c, lt, d, t, cam)"""
    def __init__(self, t0, set_, cams, state=None, draw=None, move="ease"):
        self.t0, self.set, self.cams, self.state, self.draw, self.move = t0, set_, cams, state or (lambda lt, d, t: {}), draw, move

    def cam(self, lt, d):
        u = clamp(lt / max(0.1, d))
        u = ease(u) * 0.6 + u * 0.4 if self.move == "ease" else u
        return self.cams[0].lerp(self.cams[1], u)


def timeline(shots, total):
    shots = sorted(shots, key=lambda s: s.t0)
    ends = [s.t0 for s in shots[1:]] + [total]
    return shots, ends


def shot_at(shots, ends, t):
    idx = 0
    for i, s in enumerate(shots):
        if t >= s.t0: idx = i
    return idx, shots[idx], ends[idx]


def make_job(shots, total, frames_dir, fps=FPS, only=None):
    shots, ends = timeline(shots, total)
    frames = []
    for f in range(int(total * fps)):
        t = f / fps
        i, s, e = shot_at(shots, ends, t)
        if only is not None and f not in only: continue
        lt = t - s.t0; d = e - s.t0
        st = s.state(lt, d, t); st.setdefault("t", round(t, 4))
        frames.append(dict(set=s.set, cam=s.cam(lt, d).js(), state=st, out=f"{frames_dir}/{f:05d}.jpg"))
    return dict(frames=frames)


def render_backgrounds(job, job_path):
    os.makedirs(os.path.dirname(job_path), exist_ok=True)
    json.dump(job, open(job_path, "w"))
    subprocess.run(["node", os.path.join(_HERE, "sets", "run.js"), job_path], check=True)


def _grade():
    sat, con = 1.18, 1.08
    lr, lg, lb = 0.2126, 0.7152, 0.0722
    m = [lr * (1 - sat) + sat, lg * (1 - sat), lb * (1 - sat), 0, 0,
         lr * (1 - sat), lg * (1 - sat) + sat, lb * (1 - sat), 0, 0,
         lr * (1 - sat), lg * (1 - sat), lb * (1 - sat) + sat, 0, 0,
         0, 0, 0, 1, 0]
    m = np.array(m, float).reshape(4, 5)
    m[:3, :3] *= con; m[:3, 4] += (1 - con) * 0.5
    return skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m.flatten().tolist()))


def build_frame3d(shots, chunks, total, frames_dir, overlay=None, fps=FPS):
    shots, ends = timeline(shots, total)
    grade = _grade(); cache = {}

    def frame(c, t):
        f = min(int(round(t * fps)), int(total * fps) - 1)
        i, s, e = shot_at(shots, ends, f / fps)
        lt = t - s.t0; d = e - s.t0; cam = s.cam(lt, d)
        path = f"{frames_dir}/{f:05d}.jpg"
        if path not in cache:
            cache.clear(); cache[path] = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(path)) if os.path.exists(path) else None
        img = cache[path]
        if img is not None: c.drawImageRect(img, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear), grade)
        else: c.clear(skia.Color(60, 60, 70))
        if s.draw: s.draw(c, lt, d, t, cam)
        vignette(c, 0.32)
        if overlay: overlay(c, t)
        draw_caption(c, chunks, t)
    return frame
