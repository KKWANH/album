"""Per-song synth/keys/bass tone profiles for the recipe document (external reviewer Devin, 2026-12-10).
usage: <venv python> recipes.py -> results.json, table.md
Each stem: loudest 12 s window (1 s steps), then tone_match.profile on that window.
"""
import json, os, sys
import numpy as np

ROOT = r"C:\Projects\album"
sys.path.insert(0, os.path.join(ROOT, "_tools"))
import tone_match as tm

sys.stdout.reconfigure(encoding="utf-8")
OUT = os.path.dirname(os.path.abspath(__file__))
WIN = 12.0
SONGS = [
    ("1 고물", "01 고물/스템 (98BPM)", ["3 Bass.wav", "5 Keyboard.wav", "8 Synth.wav"]),
    ("2 초록 불", "02 초록 불/스템 (108BPM)", ["3 Bass.mp3", "5 Keyboard.mp3", "7 Synth.mp3"]),
    ("3 기계가 아닙니다", "03 기계가 아닙니다/스템 (113BPM)", ["3 Bass.wav", "5 Keyboard.wav", "8 Synth.wav"]),
    ("4 웃돈 (B)", "06 웃돈/웃돈 B 드림팝 (3d3178d3)/스템 (70BPM)", ["3 Bass.wav", "5 Keyboard.wav", "8 Synth.wav"]),
    ("5 mOTORIK", "04 mOTORIK/스템 (132BPM)", ["2 Bass.wav", "4 Keyboard.wav", "7 Synth.wav"]),
    ("6 Interlude (바로크 레퍼런스)", "05 Interlude/레퍼런스/Interlude 바로크 (cc79c979)/스템 (104BPM)", ["2 Keyboard.wav", "3 Synth.wav"]),
    ("7 Green Christmas (A)", "07 Green Christmas/Green Christmas A 원형 (cbf74344)/스템 (195BPM)", ["3 Bass.wav", "5 Keyboard.wav", "6 Synth.wav"]),
    ("8 기다려 줘서 감사합니다", "보관/기다려 줘서 감사합니다 (다음 발매용)/스템 (72BPM)", ["3 Bass.wav", "5 Keyboard.wav", "8 Synth.wav"]),
    ("9 High Flight", "08 High Flight/High Flight (f8492fa5)/스템 (103BPM)", ["3 Bass.wav", "5 Keyboard.wav", "8 Synth.wav"]),
]

MAX_END = {"5 mOTORIK": 127 * 4 * 60 / 132}  # album edit: bars 1-127 (트랙리스트)


def loudest(x, sr):
    m = x.mean(1)
    sec = np.array([np.mean(m[i * sr:(i + 1) * sr] ** 2) for i in range(len(m) // sr)])
    w = int(WIN)
    if len(sec) <= w:
        return 0.0, len(m) / sr
    run = np.convolve(sec, np.ones(w), "valid")
    s = int(np.argmax(run))
    return float(s), float(s + w)


results = []
for song, d, stems in SONGS:
    for st in stems:
        path = os.path.join(ROOT, d, st)
        if not os.path.exists(path):
            results.append({"song": song, "stem": st, "missing": True}); continue
        x, sr = tm.load(path)
        if song in MAX_END:
            x = x[:int(MAX_END[song] * sr)]
        s, e = loudest(x, sr)
        seg = x[int(s * sr):int(e * sr)]
        full_rms = 20 * np.log10(np.sqrt(np.mean(x.mean(1) ** 2)) + 1e-12)
        p = tm.profile(seg, sr)
        results.append({"song": song, "stem": st, "start": s, "end": e, "full_rms_db": float(full_rms), "p": p})
        print(song, st, f"{s:.0f}-{e:.0f}s", f"rms {p['rms_db']:.1f}", p["note"], p["waveform"], f"cen {p['centroid_hz']:.0f}", flush=True)

with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8") as fh:
    json.dump(tm.jsonable(results), fh, ensure_ascii=False, indent=1)

f = lambda v, nd=0: "—" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{nd}f}"
lines = ["| 곡 | 스템 | 구간 s | RMS | 음 | 파형 | h2 | 밝기 Hz | 머리/몸통 | Attack ms | Decay ms | Sustain dB | 사이드/미드 중·고 | 120-250 | 250-500 | 500-1k | 1-2k | 2-5k | 확신 |",
         "|" + "---|" * 19]
for r in results:
    if r.get("missing"):
        lines.append(f"| {r['song']} | {r['stem']} | 없음 |" + " |" * 16); continue
    p = r["p"]
    sm = p["stereo"]["side_mid_db"] if p["stereo"] else [None] * 3
    h2 = p["harmonics_db"][1] if p["harmonics_db"] else None
    conf = ",".join(k for k, v in (("음높이", p["low_conf"]), ("엔벨로프", p["env_low_conf"])) if v) or "—"
    b = p["bands_db"]
    lines.append(f"| {r['song']} | {r['stem']} | {r['start']:.0f}-{r['end']:.0f} | {f(p['rms_db'],1)} | {p['note']} | {p['waveform']} | {f(h2)} | {f(p['centroid_hz'])} | {f(p['filter_env_ratio'],2)} | {f(p['attack_ms'])} | {f(p['decay_ms'])} | {f(p['sustain_db'],1)} | {f(sm[1])}/{f(sm[2])} | {f(b[2])} | {f(b[3])} | {f(b[4])} | {f(b[5])} | {f(b[6])} | {conf} |")
with open(os.path.join(OUT, "table.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
