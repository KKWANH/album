"""Album 「기계가 아닙니다」 measurement pass (external reviewer, 2026-12-09).
usage: Scripts/python.exe analyze.py   -> writes results.json, bars_08.csv
"""
import json, os, subprocess, sys
import numpy as np, scipy.signal as ss, pyloudnorm as pyln, librosa

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"C:\Projects\album"
SR = 48000
OUT = os.path.dirname(os.path.abspath(__file__))

# (track no., label, mix path, stem dir or None, nominal BPM from folder)
TAKES = [
    ("1", "고물 A 원래 데모 (3e6deef3, 스템 합)", "01 고물/고물 (스템 합친 레퍼런스).wav", "01 고물/스템 (98BPM)", 98),
    ("1", "고물 B 남자 +3 (40298565)", "01 고물/레퍼런스 B (40298565)/고물 B 남자 +3 (40298565)/고물 B 남자 +3 (40298565).m4a",
     "01 고물/레퍼런스 B (40298565)/고물 B 남자 +3 (40298565)/스템 (99BPM)", 99),
    ("2", "초록 불 원곡 (f3905fea)", "02 초록 불/초록 불.m4a", None, 108),
    ("2", "초록 불 B 남자 G (da1705e8)", "02 초록 불/남자 G (da1705e8)/초록 불 B 남자 G (da1705e8)/초록 불 B 남자 G (da1705e8).m4a",
     "02 초록 불/남자 G (da1705e8)/초록 불 B 남자 G (da1705e8)/스템 (108BPM)", 108),
    ("3", "기계가 아닙니다 v7 cover (39d9e9d6)", "03 기계가 아닙니다/기계가 아닙니다 v7 (cover).m4a",
     "03 기계가 아닙니다/스템 (113BPM)", 113),
    ("4", "웃돈 B 드림팝 (3d3178d3)", "04 웃돈/웃돈 B 드림팝 (3d3178d3)/웃돈 B 드림팝 (3d3178d3).m4a", "04 웃돈/웃돈 B 드림팝 (3d3178d3)/스템 (70BPM)", 70),
    ("4", "웃돈 C 로파이 (b8121686)", "04 웃돈/웃돈 C 로파이 (b8121686)/웃돈 C 로파이 (b8121686).m4a", "04 웃돈/웃돈 C 로파이 (b8121686)/스템 (64BPM)", 64),
    ("5", "mOTORIK (994bfe45) 전체", "05 mOTORIK/Motorik (연주곡).m4a", "05 mOTORIK/스템 (132BPM)", 132),
    ("6", "Interlude 바로크 (cc79c979)", "06 Interlude/레퍼런스/Interlude 바로크 (cc79c979)/Interlude 바로크 (cc79c979).m4a",
     "06 Interlude/레퍼런스/Interlude 바로크 (cc79c979)/스템 (104BPM)", 104),
    ("7", "Green Christmas A 원형 (cbf74344)", "07 Green Christmas/Green Christmas A 원형 (cbf74344)/Green Christmas A 원형 (cbf74344).m4a",
     "07 Green Christmas/Green Christmas A 원형 (cbf74344)/스템 (195BPM)", 195),
    ("7", "Green Christmas C 노이즈 (16535b44)", "07 Green Christmas/Green Christmas C 노이즈 (16535b44)/Green Christmas C 노이즈 (16535b44).m4a",
     "07 Green Christmas/Green Christmas C 노이즈 (16535b44)/스템 (69BPM)", 69),
    ("8", "기다려 줘서 감사합니다 (13410529)", "08 기다려 줘서 감사합니다/기다려 줘서 감사합니다.m4a", "08 기다려 줘서 감사합니다/스템 (72BPM)", 72),
    ("8", "(보관) 기다려 주셔서 감사합니다 v3", "보관/기다려 주셔서 감사합니다 (v3)/기다려 주셔서 감사합니다 v3.m4a", "보관/기다려 주셔서 감사합니다 (v3)/스템 (62BPM)", 62),
    ("9", "High Flight (f8492fa5)", "09 High Flight/High Flight (f8492fa5)/High Flight (f8492fa5).m4a",
     "09 High Flight/High Flight (f8492fa5)/스템 (103BPM)", 103),
    ("9", "(그루브 비교) 영수증 프렌치 (b5df48b6)", "09 High Flight/영수증 프렌치 1번 (b5df48b6)/영수증 프렌치 1번 (b5df48b6).m4a", "09 High Flight/스템 (103BPM)", 103),
]
BANDS = [("sub", 20, 60), ("body", 60, 250), ("lowmid", 250, 500), ("mid", 500, 2000), ("presence", 2000, 6000), ("air", 6000, 16000)]
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NOTES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
meter = pyln.Meter(SR)


def load(rel):
    p = os.path.join(ROOT, rel)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def db(x):
    return float(20 * np.log10(x + 1e-12))


def kweight_ms(x):
    y = x.copy()
    for f in meter._filters.values():
        y = f.apply_filter(y)
    return np.mean(y ** 2, axis=0).sum()


def st_series(x, win=3.0, hop=1.0):
    y = x.copy()
    for f in meter._filters.values():
        y = f.apply_filter(y)
    p = (y ** 2).sum(1)
    n, h = int(win * SR), int(hop * SR)
    c = np.concatenate([[0], np.cumsum(p)])
    starts = np.arange(0, max(1, len(p) - n + 1), h)
    return -0.691 + 10 * np.log10((c[starts + n] - c[starts]) / n + 1e-12)


def lra(st):
    g = st[st > -70]
    g = g[g > 10 * np.log10(np.mean(10 ** (g / 10))) - 20]
    return float(np.percentile(g, 95) - np.percentile(g, 10)) if len(g) > 2 else float("nan")


def key_of(y, sr):
    ch = librosa.feature.chroma_cqt(y=y, sr=sr).mean(1)
    best = max(((np.corrcoef(np.roll(prof, k), ch)[0, 1], NOTES[k] + (" major" if prof is MAJ else " minor"))
                for prof in (MAJ, MIN) for k in range(12)))
    second = sorted(((np.corrcoef(np.roll(prof, k), ch)[0, 1], NOTES[k] + (" major" if prof is MAJ else " minor"))
                     for prof in (MAJ, MIN) for k in range(12)))[-2]
    return best[1], round(float(best[0]), 2), second[1], round(float(second[0]), 2)


def bands(m):
    f, P = ss.welch(m, SR, nperseg=8192)
    t = P[(f >= 20) & (f < 16000)].sum()
    return {n: round(10 * np.log10(P[(f >= lo) & (f < hi)].sum() / t + 1e-12), 1) for n, lo, hi in BANDS}


def width(x):
    mid, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
    return round(db(np.sqrt(np.mean(side ** 2))) - db(np.sqrt(np.mean(mid ** 2))), 1)


def edges(x):
    m = np.abs(x).max(1)
    thr = 10 ** (-50 / 20)
    idx = np.nonzero(m > thr)[0]
    lead = idx[0] / SR if len(idx) else 0
    trail = (len(m) - idx[-1]) / SR if len(idx) else 0
    end = idx[-1] if len(idx) else len(m)
    def rms(a, b):
        seg = x[max(0, a):max(1, b)]
        return db(np.sqrt(np.mean(seg ** 2)))
    last1 = rms(end - SR, end)
    prev = rms(end - 11 * SR, end - 6 * SR)
    first2 = rms(idx[0] if len(idx) else 0, (idx[0] if len(idx) else 0) + 2 * SR)
    return dict(lead_silence_s=round(lead, 2), trail_silence_s=round(trail, 2), first2s_rms_db=round(first2, 1),
                last1s_rms_db=round(last1, 1), drop_last1s_vs_6to11s_before_db=round(last1 - prev, 1))


def flatness_centroid(m):
    S = np.abs(librosa.stft(m.astype(np.float32), n_fft=2048, hop_length=1024))
    fl = librosa.feature.spectral_flatness(S=S).mean()
    cen = librosa.feature.spectral_centroid(S=S, sr=SR).mean()
    return round(float(fl), 4), round(float(cen))


def analyze_mix(x, bpm):
    m = x.mean(1)
    st = st_series(x)
    imax = int(np.argmax(np.convolve(st, np.ones(28) / 28, mode="valid"))) if len(st) > 30 else 0
    loud_s, loud_e = imax, imax + 30
    seg = x[loud_s * SR:loud_e * SR]
    y22 = librosa.resample(m.astype(np.float32), orig_sr=SR, target_sr=22050)
    tempo, _ = librosa.beat.beat_track(y=y22, sr=22050, start_bpm=bpm)
    tp = db(np.abs(ss.resample_poly(x, 4, 1, axis=0)).max())
    I = meter.integrated_loudness(x)
    k_all = key_of(y22, 22050)
    n10 = 10 * 22050
    return dict(
        duration_s=round(len(x) / SR, 1), lufs_i=round(I, 1), true_peak_dbtp=round(tp, 1), plr_db=round(tp - I, 1),
        lra_lu=round(lra(st), 1), st_max=round(float(st.max()), 1), st_p10=round(float(np.percentile(st[st > -70], 10)), 1),
        loudest30_start_s=loud_s, loudest30_pos=round(loud_s / max(1, len(st)), 2),
        loudest30_lufs=round(meter.integrated_loudness(seg), 1),
        tempo_librosa=round(float(np.atleast_1d(tempo)[0]), 1), tempo_folder=bpm,
        key=k_all[0], key_r=k_all[1], key2=k_all[2], key2_r=k_all[3],
        key_first10=key_of(y22[:n10], 22050)[0], key_last10=key_of(y22[-n10:], 22050)[0],
        width_db=width(x), width_loud30_db=width(seg),
        bands=bands(m), bands_loud30=bands(seg.mean(1)), **edges(x),
        st_curve=[round(float(v), 1) for v in st[::5]],
    ), (loud_s, loud_e)


def analyze_stems(stem_dir, win, bpm, bars_csv=None):
    d = os.path.join(ROOT, stem_dir)
    files = sorted(f for f in os.listdir(d) if f.lower().endswith((".wav", ".mp3")))
    out, total, loud_ms = {}, None, {}
    bar = 60 / bpm * 4
    per_bar = {}
    for f in files:
        x = load(os.path.join(stem_dir, f))
        total = x.copy() if total is None else (total[:len(x)] + x[:len(total)])
        name = os.path.splitext(f)[0].split(" ", 1)[1]
        s, e = win
        seg = x[s * SR:e * SR]
        ms_all, ms_loud = kweight_ms(x), kweight_ms(seg)
        loud_ms[name] = ms_loud
        fl, cen = flatness_centroid(seg.mean(1))
        segm = seg.mean(1)
        peak, rms = np.abs(segm).max(), np.sqrt(np.mean(segm ** 2))
        f_, P = ss.welch(segm, SR, nperseg=8192)
        hi = P[f_ >= 2000].sum() / (P.sum() + 1e-20)
        out[name] = dict(lufs_whole=round(-0.691 + 10 * np.log10(ms_all + 1e-12), 1),
                         lufs_loud30=round(-0.691 + 10 * np.log10(ms_loud + 1e-12), 1),
                         crest_loud30_db=round(db(peak) - db(rms), 1), flatness_loud30=fl, centroid_loud30=cen,
                         share_above_2k_loud30_pct=round(100 * hi, 1), width_loud30_db=width(seg) if rms > 1e-5 else None)
        if bars_csv is not None:
            nb = int(len(x) / SR / bar)
            per_bar[name] = [round(db(np.sqrt(np.mean(x[int(i * bar * SR):int((i + 1) * bar * SR)] ** 2))), 1) for i in range(nb)]
        del x
    tot = sum(loud_ms.values())
    for k in out:
        out[k]["energy_share_loud30_pct"] = round(100 * loud_ms[k] / tot, 1)
    if bars_csv is not None:
        names = list(per_bar)
        with open(bars_csv, "w", encoding="utf-8") as fh:
            fh.write("bar,start_s," + ",".join(names) + "\n")
            for i in range(min(len(v) for v in per_bar.values())):
                fh.write(f"{i + 1},{round(i * bar, 2)}," + ",".join(str(per_bar[n][i]) for n in names) + "\n")
    return out


res = []
for no, label, mix, stems, bpm in TAKES:
    print("==", no, label, flush=True)
    x = load(mix)
    r, win = analyze_mix(x, bpm)
    del x
    r.update(track=no, label=label, mix=mix)
    if stems:
        bars = os.path.join(OUT, "bars_08.csv") if label.startswith("기다려") else None
        r["stems"] = analyze_stems(stems, win, bpm, bars)
    res.append(r)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done")
