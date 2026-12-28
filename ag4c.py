#!/usr/bin/env python3
"""
ag4c.py — 3D ASCII Christmas Tree (Terminal Renderer)
Faithful recreation of the viral 3D ASCII Christmas tree animation.
Run: python ag4c.py
Press Ctrl+C to exit.
"""

from __future__ import annotations

import math
import os
import shutil
import sys
import time
import numpy as np

# ── Editable HUD config ────────────────────────────────────────────
HUD_LABEL = "@999.2006.01.19 · 2026"
HUD_TITLE = "py ag4c.py"
FPS = 30

# ── Scene constants ────────────────────────────────────────────────
TAU = math.tau
NEEDLE, TRUNK, BALL, LIGHT, GARLAND, GIFT, RIBBON, SNOWCAP, GROUND, STAR = range(10)
Y0, Y1 = 0.42, 2.55

RAMP_DARK = " .:-=+*#%@"
RAMP_LIGHT = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
RAMP_ASCII = " .,:;-~=+*oO#%@"


def fib(n: int) -> np.ndarray:
    """Fibonacci sphere points for smooth round ornaments."""
    i = np.arange(n) + 0.5
    y = 1.0 - 2.0 * i / n
    r = np.sqrt(np.maximum(0.0, 1.0 - y * y))
    th = np.pi * (3.0 - np.sqrt(5.0)) * i
    return np.stack([r * np.cos(th), y, r * np.sin(th)], axis=1)


def envelope(y: np.ndarray | float) -> np.ndarray | float:
    """Conical foliage radius envelope from base Y0 to tip Y1."""
    f = np.clip((y - Y0) / (Y1 - Y0), 0.0, 1.0)
    return 0.03 + 0.84 * (1.0 - f) ** 1.08


class Parts:
    def __init__(self) -> None:
        self.P, self.N, self.C, self.K = [], [], [], []
        self.T, self.PH, self.SH = [], [], []

    def add(
        self,
        p: np.ndarray,
        n: np.ndarray,
        col: np.ndarray,
        kind: int,
        t0: float | np.ndarray = 0.0,
        ph: float | np.ndarray = 0.0,
        shine: float | np.ndarray = 0.0,
    ) -> None:
        m = len(p)
        self.P.append(np.asarray(p, dtype=np.float32))
        self.N.append(np.broadcast_to(np.asarray(n, dtype=np.float32), (m, 3)).copy())
        self.C.append(np.broadcast_to(np.asarray(col, dtype=np.float32), (m, 3)).copy())
        self.K.append(np.full(m, kind, dtype=np.int32))
        for lst, v in ((self.T, t0), (self.PH, ph), (self.SH, shine)):
            lst.append(np.broadcast_to(np.asarray(v, dtype=np.float32), (m,)).copy())

    def done(self) -> list[np.ndarray]:
        return [
            np.concatenate(v)
            for v in (self.P, self.N, self.C, self.K, self.T, self.PH, self.SH)
        ]


def build() -> list[np.ndarray]:
    rng = np.random.default_rng(7)
    q = Parts()
    tips: list[np.ndarray] = []

    # ── needles: whorls of drooping branches, dense at the tips ────
    tiers = np.linspace(Y0 + 0.02, Y1 - 0.04, 24)
    for i, y in enumerate(tiers):
        R = float(envelope(y))
        nb = int(7 + 11 * (1.0 - (y - Y0) / (Y1 - Y0)))
        for b in range(nb):
            a = TAU * b / nb + i * 0.618 * TAU + rng.normal(0.0, 0.2)
            L = R * rng.uniform(0.82, 1.06)
            n = int(120 + 600 * L)
            s = rng.random(n) ** 0.65
            d = np.array([math.cos(a), 0.0, math.sin(a)])
            side = np.array([-math.sin(a), 0.0, math.cos(a)])
            spread = (0.035 + 0.11 * s) * rng.normal(0.0, 1.0, n)
            yy = (
                y
                + 0.07 * s * L
                - 0.22 * (s * L) ** 2
                + 0.03 * rng.normal(0.0, 1.0, n)
            )
            p = d[None] * (s * L)[:, None] + side[None] * spread[:, None]
            p[:, 1] = yy
            nrm = d[None] * 0.75 + np.array([0.0, 0.55, 0.0]) + rng.normal(0.0, 0.25, (n, 3))
            nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-6
            ao = 0.35 + 0.65 * s ** 1.3
            tone = ao * rng.uniform(0.75, 1.1, n)
            col = np.array([0.07, 0.30, 0.11]) + np.array([0.05, 0.24, 0.09]) * s[:, None]
            t0 = 1.2 + 5.2 * (y - Y0) / (Y1 - Y0) + 0.45 * s
            snow = (s > 0.52) & (rng.random(n) < 0.065)
            q.add(p[~snow], nrm[~snow], col[~snow] * tone[~snow, None], NEEDLE, t0[~snow])
            if np.any(snow):
                q.add(
                    p[snow],
                    nrm[snow],
                    np.array([0.92, 0.95, 1.0]) * ao[snow, None],
                    SNOWCAP,
                    t0[snow],
                )
            tips.append(d * (L * 0.93) + np.array([0.0, y + 0.07 * L - 0.22 * L * L, 0.0]))

    # ── trunk ──────────────────────────────────────────────────────
    h, a = np.meshgrid(np.linspace(-0.05, 0.6, 36), np.linspace(0.0, TAU, 36), indexing="ij")
    p = np.stack([0.085 * np.cos(a), h, 0.085 * np.sin(a)], axis=-1).reshape(-1, 3)
    nn = np.stack([np.cos(a), np.zeros_like(a), np.sin(a)], axis=-1).reshape(-1, 3)
    bark = (0.75 + 0.25 * np.sin(h * 90.0 + a * 3.0)).ravel()
    q.add(p, nn, np.array([0.42, 0.26, 0.14])[None] * bark[:, None], TRUNK, 0.6)

    # ── tinsel garland: a drooping gold spiral, in swags ───────────
    u = np.linspace(0.0, 1.0, 1600)
    turns = 3.6
    yg = Y0 + 0.15 + (Y1 - Y0 - 0.45) * u
    ag = TAU * turns * u + 0.9
    swag = -0.06 * np.abs(np.sin(ag * 2.5))
    rg = envelope(yg) * 1.02 + 0.02
    base = np.stack([rg * np.cos(ag), yg + swag, rg * np.sin(ag)], axis=1)
    nrm_g = np.stack([np.cos(ag), np.full_like(ag, 0.25), np.sin(ag)], axis=1)
    for k in range(5):
        off = rng.normal(0.0, 0.015, base.shape)
        t0 = 1.8 + 5.8 * u + k * 0.06
        col = np.array([0.98, 0.80, 0.24]) if k % 2 == 0 else np.array([1.0, 0.92, 0.58])
        q.add(base + off, nrm_g, col, GARLAND, t0, shine=0.9)

    # ── ornaments (baubles) ────────────────────────────────────────
    sphere = fib(26)
    ball_cols = [
        np.array([0.95, 0.14, 0.16]),  # red
        np.array([0.98, 0.78, 0.18]),  # gold
        np.array([0.16, 0.52, 0.98]),  # blue
        np.array([0.92, 0.94, 0.98]),  # silver
    ]
    for idx, tip in enumerate(tips[::3]):
        if tip[1] > Y1 - 0.22:
            continue
        rad = 0.048 + 0.014 * (idx % 2)
        c = ball_cols[idx % len(ball_cols)]
        t0 = 2.6 + 5.2 * (tip[1] - Y0) / (Y1 - Y0)
        q.add(tip + sphere * rad, sphere, c, BALL, t0, shine=1.0)

    # ── twinkling lights ───────────────────────────────────────────
    light_cols = [
        np.array([1.0, 0.88, 0.42]),
        np.array([1.0, 0.30, 0.22]),
        np.array([0.28, 0.82, 1.0]),
        np.array([0.38, 1.0, 0.46]),
    ]
    for idx in range(170):
        u_l = rng.random() ** 0.85
        yl = Y0 + 0.06 + (Y1 - Y0 - 0.12) * u_l
        rl = float(envelope(yl)) * rng.uniform(0.68, 1.04)
        al = rng.uniform(0.0, TAU)
        pl = np.array([[rl * math.cos(al), yl, rl * math.sin(al)]])
        nl = np.array([[math.cos(al), 0.2, math.sin(al)]])
        t0 = 3.2 + 5.6 * u_l + rng.uniform(0.0, 0.4)
        q.add(pl, nl, light_cols[idx % len(light_cols)], LIGHT, t0, ph=rng.uniform(0.0, TAU))

    # ── golden topper star ─────────────────────────────────────────
    star_pts = []
    for k in range(10):
        ang = k * TAU / 10.0 + math.pi / 2.0
        r_s = 0.21 if k % 2 == 0 else 0.085
        for s in np.linspace(0.0, 1.0, 22):
            x = r_s * math.cos(ang) * s
            yy = r_s * math.sin(ang) * s
            star_pts.append([x, Y1 + 0.14 + yy, 0.0])
            star_pts.append([x, Y1 + 0.14 + yy, 0.025 * (1.0 - s)])
            star_pts.append([x, Y1 + 0.14 + yy, -0.025 * (1.0 - s)])
    sp = np.array(star_pts, dtype=np.float32)
    sn = np.tile(np.array([[0.0, 0.2, 1.0]], dtype=np.float32), (len(sp), 1))
    q.add(sp, sn, np.array([1.0, 0.88, 0.24]), STAR, 8.2, shine=1.0)

    # ── gift boxes around the base ─────────────────────────────────
    gifts = [
        (np.array([-0.68, 0.0, 0.42]), (0.28, 0.22, 0.26), 0.3, [0.88, 0.16, 0.18], [0.98, 0.82, 0.22]),
        (np.array([0.62, 0.0, 0.35]), (0.30, 0.20, 0.26), -0.4, [0.16, 0.36, 0.88], [0.96, 0.78, 0.18]),
        (np.array([0.36, 0.0, 0.62]), (0.22, 0.24, 0.22), 0.5, [0.92, 0.72, 0.16], [0.92, 0.14, 0.18]),
        (np.array([-0.42, 0.0, -0.58]), (0.26, 0.18, 0.24), -0.25, [0.82, 0.18, 0.22], [0.95, 0.95, 0.95]),
        (np.array([0.12, 0.0, -0.72]), (0.24, 0.22, 0.24), 0.18, [0.18, 0.62, 0.28], [0.98, 0.82, 0.24]),
    ]
    for pos, (sx, sy, sz), yaw, bcol, rcol in gifts:
        pts, nrms, cols, kinds = [], [], [], []
        g = np.linspace(-0.5, 0.5, 11)
        ca, sa = math.cos(yaw), math.sin(yaw)
        rot = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
        for u1 in g:
            for u2 in g:
                rib = abs(u1) < 0.11 or abs(u2) < 0.11
                faces = [
                    ([u1 * sx, u2 * sy + sy / 2, sz / 2], [0, 0, 1]),
                    ([u1 * sx, u2 * sy + sy / 2, -sz / 2], [0, 0, -1]),
                    ([sx / 2, u2 * sy + sy / 2, u1 * sz], [1, 0, 0]),
                    ([-sx / 2, u2 * sy + sy / 2, u1 * sz], [-1, 0, 0]),
                    ([u1 * sx, sy, u2 * sz], [0, 1, 0]),
                ]
                for lp, ln in faces:
                    pts.append(rot @ np.array(lp) + pos)
                    nrms.append(rot @ np.array(ln))
                    cols.append(rcol if rib else bcol)
                    kinds.append(RIBBON if rib else GIFT)
        pts_a = np.array(pts, dtype=np.float32)
        nrms_a = np.array(nrms, dtype=np.float32)
        cols_a = np.array(cols, dtype=np.float32)
        kinds_a = np.array(kinds, dtype=np.int32)
        m_r = kinds_a == RIBBON
        q.add(pts_a[~m_r], nrms_a[~m_r], cols_a[~m_r], GIFT, 8.6)
        q.add(pts_a[m_r], nrms_a[m_r], cols_a[m_r], RIBBON, 8.8)

    # ── snowy ground disc ──────────────────────────────────────────
    gx, gz = np.meshgrid(np.linspace(-2.2, 2.2, 72), np.linspace(-2.2, 2.2, 72), indexing="ij")
    gr = np.sqrt(gx * gx + gz * gz)
    mask = gr < 2.15
    gx, gz, gr = gx[mask], gz[mask], gr[mask]
    gy = 0.015 * np.sin(gx * 3.0) * np.cos(gz * 3.0)
    gp = np.stack([gx, gy, gz], axis=1)
    gn = np.tile(np.array([[0.0, 1.0, 0.0]]), (len(gp), 1))
    shade = np.clip(0.92 - 0.30 * (gr / 2.15), 0.25, 0.95)
    q.add(gp, gn, np.stack([shade * 0.88, shade * 0.92, shade], axis=1), GROUND, 0.0)

    return q.done()


def render_frame(
    scene: list[np.ndarray],
    t: float,
    w: int,
    h: int,
    stars: np.ndarray,
) -> tuple[str, int, float, int]:
    P, N, C, K, T, PH, SH = scene
    yaw = t * 0.28 + 0.14
    cy, sy = math.cos(yaw), math.sin(yaw)
    rot = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float32)

    visible = T <= t
    if not np.any(visible):
        visible = np.zeros(len(P), dtype=bool)
    p = P[visible] @ rot.T
    n = N[visible] @ rot.T
    c = C[visible]
    k = K[visible]
    ph = PH[visible]

    # Dome-to-tree reveal wave at the top frontier
    frontier = (t - T[visible]) < 0.25
    is_snow_wave = frontier & ((k == NEEDLE) | (k == SNOWCAP))

    # Camera projection
    cam_z = 4.25
    cam_y = 1.28
    px = p[:, 0]
    py = p[:, 1] - cam_y
    pz = p[:, 2] + cam_z
    valid = pz > 0.3
    px, py, pz, n, c, k, ph, is_snow_wave = (
        px[valid],
        py[valid],
        pz[valid],
        n[valid],
        c[valid],
        k[valid],
        ph[valid],
        is_snow_wave[valid],
    )

    scale = min(w * 0.56, h * 1.15) * 1.25
    sx = np.rint(w * 0.5 + (px / pz) * scale * 1.0).astype(np.int32)
    sy_i = np.rint(h * 0.54 - (py / pz) * scale * 0.52).astype(np.int32)
    inb = (sx >= 0) & (sx < w) & (sy_i >= 0) & (sy_i < h)

    sx, sy_i, pz, n, c, k, ph, is_snow_wave = (
        sx[inb],
        sy_i[inb],
        pz[inb],
        n[inb],
        c[inb],
        k[inb],
        ph[inb],
        is_snow_wave[inb],
    )

    # Z-buffer (painter's order via sort farthest -> nearest)
    order = np.argsort(-pz)
    zbuf = np.full((h, w), np.inf, dtype=np.float32)
    chbuf = np.full((h, w), " ", dtype="<U1")
    rgb = np.zeros((h, w, 3), dtype=np.uint8)

    # Background stars / snow
    for st in stars:
        x_s = int(st[0] * w)
        y_s = int((st[1] + t * st[2]) % 1.0 * (h - 2))
        if 0 <= x_s < w and 0 <= y_s < h - 2:
            tw = 0.5 + 0.5 * math.sin(t * 2.5 + st[3])
            chbuf[y_s, x_s] = "*" if tw > 0.78 else ("." if tw > 0.35 else "·")
            br = int(120 + 135 * tw)
            rgb[y_s, x_s] = (br, br, min(255, br + 20))

    light_dir = np.array([0.45, 0.72, -0.52], dtype=np.float32)
    light_dir /= np.linalg.norm(light_dir)

    ndotl = np.clip(n @ light_dir, 0.0, 1.0)
    lum = 0.30 + 0.70 * ndotl
    lights_on = int(np.sum(k == LIGHT))

    sx_o, sy_o, pz_o = sx[order], sy_i[order], pz[order]
    c_o, lum_o, k_o, ph_o, wave_o = c[order], lum[order], k[order], ph[order], is_snow_wave[order]

    ramp_len = len(RAMP_ASCII) - 1
    for i in range(len(order)):
        x, y, z = int(sx_o[i]), int(sy_o[i]), float(pz_o[i])
        if z >= zbuf[y, x]:
            continue
        zbuf[y, x] = z
        kind = int(k_o[i])
        lv = float(lum_o[i])
        col = c_o[i] * (0.45 + 0.75 * lv)
        if wave_o[i]:
            ch = "@"
            col = np.array([0.92, 0.95, 1.0])
        elif kind == GROUND:
            ch = "=" if (y + x) % 2 == 0 else "-"
            col = c_o[i] * 0.85
        elif kind == LIGHT:
            pulse = 0.45 + 0.55 * math.sin(t * 5.0 + float(ph_o[i]))
            ch = "@" if pulse > 0.72 else ("o" if pulse > 0.42 else "*")
            col = c_o[i] * (0.85 + 0.65 * pulse)
        elif kind == STAR:
            ch = "*" if (i % 2 == 0) else "+"
            col = c_o[i] * (1.0 + 0.25 * math.sin(t * 4.0))
        elif kind == BALL:
            ch = "O" if lv > 0.62 else "o"
        elif kind == GARLAND:
            ch = "*" if lv > 0.55 else "~"
        else:
            idx = min(ramp_len, max(1, int(lv * ramp_len)))
            ch = RAMP_ASCII[idx]
        chbuf[y, x] = ch
        rgb[y, x] = np.clip(col * 255.0, 0, 255).astype(np.uint8)

    lines: list[str] = []
    letters = 0
    for y in range(h):
        parts: list[str] = []
        last_rgb = None
        for x in range(w):
            ch = chbuf[y, x]
            if ch == " ":
                if last_rgb is not None:
                    parts.append("\x1b[0m")
                    last_rgb = None
                parts.append(" ")
            else:
                letters += 1
                cr, cg, cb = int(rgb[y, x, 0]), int(rgb[y, x, 1]), int(rgb[y, x, 2])
                cur = (cr, cg, cb)
                if cur != last_rgb:
                    parts.append(f"\x1b[38;2;{cr};{cg};{cb}m")
                    last_rgb = cur
                parts.append(ch)
        if last_rgb is not None:
            parts.append("\x1b[0m")
        lines.append("".join(parts))

    deg = (math.degrees(yaw) % 360.0)
    return "\n".join(lines), letters, deg, lights_on


def main() -> None:
    if os.name == "nt":
        os.system("")  # Enable ANSI VT100 on Windows
    scene = build()
    rng = np.random.default_rng(42)
    stars = np.column_stack([
        rng.random(140),
        rng.random(140),
        rng.uniform(0.01, 0.04, 140),
        rng.uniform(0.0, TAU, 140),
    ])

    sys.stdout.write("\x1b[2J\x1b[?25l")
    t0 = time.perf_counter()
    try:
        while True:
            t_frame = time.perf_counter()
            t = t_frame - t0
            cols, rows = shutil.get_terminal_size((100, 34))
            w = max(48, min(140, cols))
            h = max(20, min(44, rows - 5))
            frame, letters, deg, lights = render_frame(scene, t, w, h, stars)
            hud1 = f"\x1b[38;2;190;200;215m{HUD_LABEL}\x1b[0m   \x1b[38;2;255;105;120mt {t:05.2f}s\x1b[0m"
            hud2 = f"rotation {deg:06.2f}°    lights {lights}    letters {letters:,}"
            hud3 = f"{HUD_TITLE:<{max(12, w - 18)}}running · {FPS} fps"
            sys.stdout.write("\x1b[H" + frame + "\n" + hud1 + "\n" + hud2 + "\n" + hud3 + "\x1b[K")
            sys.stdout.flush()
            elapsed = time.perf_counter() - t_frame
            delay = (1.0 / FPS) - elapsed
            if delay > 0:
                time.sleep(delay)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")


if __name__ == "__main__":
    main()
