"""Tone profile / comparison for one synth, bass or keys part.
usage:
  python3 tone_match.py profile FILE [--start S --end S | --bpm B --bars A-B] [--json OUT]
  python3 tone_match.py compare MINE REF [--start S --end S | --bpm B --bars A-B] [--json OUT]
Bars are 1-based in 4/4. The same range is applied to both files.
Numbers are estimates; the ear decides. See `_작업실/스킬/톤 만들기.md`.
"""
import argparse, io, json, math, subprocess, sys
import numpy as np, soundfile as sf, scipy.signal as ss
from scipy.ndimage import uniform_filter1d, median_filter

EPS = 1e-12
BANDS = [(20, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 5000), (5000, 10000), (10000, 16000)]
STEREO_BANDS = [("저역 <250", 0, 250), ("중역 250-2k", 250, 2000), ("고역 >2k", 2000, 16000)]
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def db(x):
    return 10 * np.log10(np.maximum(x, EPS))


def band_name(lo, hi):
    f = lambda v: f"{v // 1000}k" if v >= 1000 else str(v)
    return f"{f(lo)}-{f(hi)} Hz"


def load(path):
    try:
        x, sr = sf.read(path, always_2d=True)
    except Exception:
        try:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "wav", "-"], capture_output=True, check=True).stdout
        except (FileNotFoundError, subprocess.CalledProcessError) as e:
            sys.exit(f"읽을 수 없음: {path} ({e}). wav로 바운스하거나 ffmpeg를 설치하세요")
        x, sr = sf.read(io.BytesIO(raw), always_2d=True)
    return x.astype(np.float64), sr


def select(x, sr, a):
    if a.bars:
        if not a.bpm:
            sys.exit("--bars에는 --bpm이 필요합니다")
        b0, b1 = (int(v) for v in a.bars.split("-"))
        bar = 4 * 60 / a.bpm
        s, e = (b0 - 1) * bar, b1 * bar
    else:
        s, e = a.start or 0.0, a.end
    seg = x[int(s * sr):int(e * sr) if e else None]
    if len(seg) < sr // 2:
        sys.exit("선택 구간이 0.5초보다 짧습니다")
    return seg


def yin(m, sr, fmin=30.0, fmax=1000.0, n=4096, hop=512, thr=0.15):
    w = n // 2
    tmin, tmax = int(sr / fmax), min(int(sr / fmin), w - 1)
    f0, ap, times = [], [], []
    for start in range(0, len(m) - n, hop):
        x = m[start:start + n]
        cs = np.concatenate([[0.0], np.cumsum(x * x)])
        e0 = cs[w]
        et = cs[np.arange(tmax + 1) + w] - cs[np.arange(tmax + 1)]
        nfft = 2 * n
        corr = np.fft.irfft(np.conj(np.fft.rfft(x[:w], nfft)) * np.fft.rfft(x, nfft), nfft)[:tmax + 1]
        d = np.maximum(e0 + et - 2 * corr, 0)
        cm = np.ones_like(d)
        c = np.cumsum(d[1:])
        cm[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(c, EPS)
        seg = cm[tmin:tmax + 1]
        below = np.nonzero(seg < thr)[0]
        if len(below):
            i = below[0]
            while i + 1 < len(seg) and seg[i + 1] < seg[i]:
                i += 1
        else:
            i = int(np.argmin(seg))
        tau = i + tmin
        if 1 <= tau < tmax:
            a_, b_, c_ = cm[tau - 1], cm[tau], cm[tau + 1]
            den = a_ - 2 * b_ + c_
            tau = tau + (0.5 * (a_ - c_) / den if abs(den) > EPS else 0)
        f0.append(sr / tau)
        ap.append(float(cm[int(round(tau))]))
        times.append((start + n / 2) / sr)
    return np.array(f0), np.array(ap), np.array(times)


def note_name(f):
    if not f or not np.isfinite(f):
        return "—"
    k = int(round(12 * math.log2(f / 440) + 69))
    return f"{NOTE_NAMES[k % 12]}{k // 12 - 1}"


def harmonics(m, sr, f0s, starts, n=4096):
    win = np.hanning(n)
    hs, inh = [], []
    for f0, st in zip(f0s, starts):
        x = m[st:st + n]
        if len(x) < n:
            continue
        spec = np.abs(np.fft.rfft(x * win)) ** 2
        freqs = np.fft.rfftfreq(n, 1 / sr)
        binw = sr / n
        amps, on = [], np.zeros_like(spec, bool)
        for k in range(1, 21):
            fk = k * f0
            if fk > min(16000, sr / 2 - binw):
                break
            tol = max(0.03 * fk, 1.5 * binw)
            sel = (freqs >= fk - tol) & (freqs <= fk + tol)
            on |= sel
            if k <= 8:
                amps.append(db(spec[sel].max()))
        if len(amps) < 8:
            amps += [np.nan] * (8 - len(amps))
        hs.append(np.array(amps) - amps[0])
        rng = (freqs >= 0.5 * f0) & (freqs <= min(20.5 * f0, 16000))
        inh.append(db(spec[rng & ~on].sum()) - db(spec[rng & on].sum()))
    if not hs:
        return None, None
    return np.nanmedian(np.array(hs), axis=0), float(np.median(inh))


TEMPLATES = {
    "사인": lambda k: -60.0,
    "톱니": lambda k: -20 * math.log10(k),
    "사각": lambda k: -20 * math.log10(k) if k % 2 else -60.0,
    "삼각": lambda k: -40 * math.log10(k) if k % 2 else -60.0,
}


def waveform_guess(h):
    meas = np.maximum(h[1:8], -60)
    ok = np.isfinite(meas)
    dist = {name: float(np.sqrt(np.mean((meas[ok] - np.array([t(k) for k in range(2, 9)])[ok]) ** 2))) for name, t in TEMPLATES.items()}
    return min(dist, key=dist.get), dist


def onsets(m, sr, n=2048, hop=512):
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(m, (n // 2, n // 2)), n)[::hop]
    S = np.abs(np.fft.rfft(frames * np.hanning(n), axis=1)).T
    Sn = S / (S.max() + EPS)
    Sn[Sn < 1e-3] = 0
    flux = np.maximum(np.diff(np.log1p(1000 * Sn), axis=1), 0).sum(0)
    flux = np.concatenate([[0.0], flux])
    flux /= flux.max() + EPS
    med = median_filter(flux, size=31, mode="nearest")
    frms = np.sqrt(np.mean(frames ** 2, axis=1))
    peaks, _ = ss.find_peaks(flux, distance=max(1, int(math.ceil(0.05 * sr / hop))))
    rise = lambda p: 20 * np.log10((frms[p:p + 4].max() + EPS) / (frms[max(p - 4, 0):p + 1].min() + EPS))
    keep = [p for p in peaks if flux[p] > med[p] + 0.03 and 20 * np.log10(frms[min(p + 2, len(frms) - 1)] + EPS) > -50 and rise(p) >= 1.5]
    return np.array(keep) * hop / sr, S, frms


def centroid(x, sr, nfft=4096):
    if len(x) < 64:
        return np.nan
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)), max(nfft, len(x)))) ** 2
    f = np.fft.rfftfreq(max(nfft, len(x)), 1 / sr)
    return float((f * spec).sum() / (spec.sum() + EPS))


def profile(x, sr):
    r = {}
    m = x.mean(1)
    rms = float(np.sqrt(np.mean(m ** 2)))
    r["rms_db"] = 20 * math.log10(rms + EPS)
    r["peak_db"] = 20 * math.log10(np.abs(x).max() + EPS)
    r["crest_db"] = r["peak_db"] - r["rms_db"]
    mn = m / (rms + EPS)

    f, P = ss.welch(mn, sr, nperseg=8192)
    tot = P[(f >= 20) & (f < 16000)].sum()
    r["bands_db"] = [float(db(P[(f >= lo) & (f < hi)].sum() / tot)) for lo, hi in BANDS]

    on_t, S, frms = onsets(m, sr)
    freqs = np.fft.rfftfreq(2048, 1 / sr)
    act = 20 * np.log10(frms + EPS) > -50
    Sp = S[:, act] ** 2
    if Sp.shape[1]:
        cen = (freqs[:, None] * Sp).sum(0) / (Sp.sum(0) + EPS)
        cum = np.cumsum(Sp, axis=0) / (Sp.sum(0) + EPS)
        roll = freqs[np.argmax(cum >= 0.85, axis=0)]
        bsel = (freqs >= 50) & (freqs <= 16000)
        Pb = Sp[bsel] + EPS
        flat = np.exp(np.mean(np.log(Pb), axis=0)) / np.mean(Pb, axis=0)
        r["centroid_hz"], r["rolloff_hz"], r["flatness_db"] = float(np.median(cen)), float(np.median(roll)), float(db(np.median(flat)))
    else:
        r["centroid_hz"] = r["rolloff_hz"] = r["flatness_db"] = float("nan")
    r["onsets"] = int(len(on_t))

    f0, ap, ft = yin(m, sr)
    fr_rms = np.array([np.sqrt(np.mean(m[max(int(t * sr) - 2048, 0):int(t * sr) + 2048] ** 2)) for t in ft]) if len(ft) else np.array([])
    active = 20 * np.log10(fr_rms + EPS) > -50 if len(ft) else np.array([], bool)
    voiced = active & (ap < 0.15)
    r["voiced_frac"] = float(voiced.sum() / max(active.sum(), 1))
    r["aperiodicity"] = float(np.median(ap[active])) if active.any() else 1.0
    r["low_conf"] = bool(r["voiced_frac"] < 0.4 or r["aperiodicity"] > 0.3)
    f0med = float(np.median(f0[voiced])) if voiced.any() else float("nan")
    r["f0_hz"], r["note"] = f0med, note_name(f0med)

    if voiced.any():
        idx = np.nonzero(voiced)[0]
        idx = idx[np.linspace(0, len(idx) - 1, min(len(idx), 200)).astype(int)]
        h, inh = harmonics(m, sr, f0[idx], (ft[idx] * sr - 2048).astype(int))
    else:
        h, inh = None, None
    if h is not None:
        r["harmonics_db"] = [float(v) for v in h]
        r["waveform"], _ = waveform_guess(h)
        odd = sum(10 ** (h[k - 1] / 10) for k in (3, 5, 7) if np.isfinite(h[k - 1]))
        even = sum(10 ** (h[k - 1] / 10) for k in (2, 4, 6, 8) if np.isfinite(h[k - 1]))
        r["odd_even_db"] = float(db(odd) - db(even))
        r["inharmonic_db"] = inh
        if np.nanmax(h[1:4]) > 3:
            r["waveform"], r["low_conf"] = "판정 불가 (기음이 약하거나 화음)", True
    else:
        r["harmonics_db"], r["waveform"], r["odd_even_db"], r["inharmonic_db"] = None, "—", float("nan"), float("nan")

    win_s = min(max(1 / f0med if np.isfinite(f0med) else 0.01, 0.003), 0.04)
    env = np.sqrt(np.maximum(uniform_filter1d(m ** 2, max(1, int(win_s * sr))), 0))
    hop = max(1, int(0.001 * sr))
    env = env[::hop]
    esr = sr / hop
    att, dec, dec_lb, sus, early_late, tails = [], [], 0, [], [], []
    peaks = []
    for t in on_t:
        i0 = int(max(t - 0.03, 0) * esr)
        i1 = int(min(t + 0.1, len(env) / esr) * esr)
        if i1 <= i0:
            continue
        peaks.append(i0 + int(np.argmax(env[i0:i1])))
    peaks = sorted(set(peaks))
    for j, p in enumerate(peaks):
        nxt = peaks[j + 1] if j + 1 < len(peaks) else len(env)
        prv = peaks[j - 1] if j else 0
        lo = max(prv, p - int(0.2 * esr))
        if p - lo < 2:
            continue
        pk = env[p]
        base = env[lo:p].min()
        thr10, thr90 = base + 0.1 * (pk - base), base + 0.9 * (pk - base)
        pre = env[lo:p + 1]
        b10 = np.nonzero(pre < thr10)[0]
        b90 = np.nonzero(pre < thr90)[0]
        if len(b10) and len(b90):
            att.append((b90[-1] - b10[-1]) / esr)
            t_on = (lo + b10[-1]) / esr
        else:
            t_on = p / esr
        post = env[p:nxt]
        below = np.nonzero(post < pk * 10 ** (-12 / 20))[0]
        if len(below):
            dec.append(below[0] / esr)
        else:
            dec.append(len(post) / esr)
            dec_lb += 1
        L = nxt - p
        if L > 10:
            sus.append(20 * np.log10(np.median(env[p + int(0.4 * L):p + int(0.6 * L) + 1]) / (pk + EPS) + EPS))
        if L / esr >= 0.12:
            tails.append(20 * np.log10(np.median(env[p + int(0.75 * L):nxt]) / (pk + EPS) + EPS))
        s0 = int(t_on * sr)
        if (nxt - p) / esr >= 0.3:
            ce, cl = centroid(m[s0:s0 + int(0.03 * sr)], sr), centroid(m[s0 + int(0.15 * sr):s0 + int(0.3 * sr)], sr)
            if np.isfinite(ce) and np.isfinite(cl) and cl > 0:
                early_late.append(ce / cl)
    med = lambda v: float(np.median(v)) if len(v) else float("nan")
    r["attack_ms"] = med(att) * 1000
    r["decay_ms"] = med(dec) * 1000
    r["decay_lower_bound_frac"] = dec_lb / max(len(dec), 1)
    r["sustain_db"] = med(sus)
    r["filter_env_ratio"] = med(early_late)
    r["tail_db"] = med(tails)
    r["notes_measured"] = len(att)

    ioi = np.diff(on_t)
    note_rate = 1 / np.median(ioi) if len(ioi) else 0.0
    eh = max(1, int(0.01 * sr))
    e2 = np.sqrt(np.maximum(uniform_filter1d(m ** 2, eh)[::eh], 0))
    er = sr / eh
    r["am_hz"], r["am_depth_db"], r["am_rhythmic"] = float("nan"), 0.0, False
    if len(e2) > er * 1.5:
        d = e2 - uniform_filter1d(e2, int(er * 2))
        spec = np.abs(np.fft.rfft(d * np.hanning(len(d))))
        fq = np.fft.rfftfreq(len(d), 1 / er)
        sel = (fq >= 0.5) & (fq <= 12)
        if sel.any():
            k = np.nonzero(sel)[0][np.argmax(spec[sel])]
            mi = min(2 * spec[k] / (np.hanning(len(d)).sum()) / (e2.mean() + EPS), 0.99)
            r["am_hz"] = float(fq[k])
            r["am_depth_db"] = float(20 * np.log10((1 + mi) / (1 - mi)))
            r["am_rhythmic"] = bool(note_rate and any(abs(fq[k] - h * note_rate) < 0.05 * h * note_rate for h in (0.25, 0.5, 1, 2, 3, 4)))
    r["env_low_conf"] = bool(r["notes_measured"] < 4 or (r["am_rhythmic"] and r["am_hz"] > 1.5 * note_rate))

    r["vib_hz"], r["vib_cents"] = float("nan"), 0.0
    if voiced.any() and len(ft) > 1:
        fhop = ft[1] - ft[0]
        runs, cur = [], []
        for i, v in enumerate(voiced):
            if v:
                cur.append(i)
            elif cur:
                runs.append(cur); cur = []
        if cur:
            runs.append(cur)
        best = None
        for run in runs:
            if len(run) * fhop < 0.3:
                continue
            c = 1200 * np.log2(f0[run] / np.median(f0[run]))
            c = ss.detrend(c)
            spec = np.abs(np.fft.rfft(c * np.hanning(len(c)), 256))
            fq = np.fft.rfftfreq(256, fhop)
            sel = (fq >= 3) & (fq <= 9)
            if not sel.any():
                continue
            k = np.nonzero(sel)[0][np.argmax(spec[sel])]
            depth = 2 * spec[k] / np.hanning(len(c)).sum()
            if best is None or depth > best[1]:
                best = (float(fq[k]), float(depth))
        rates = [h * note_rate for h in (0.5, 1, 2, 3, 4) if note_rate] + ([r["am_hz"]] if r["am_rhythmic"] else [])
        if best and not any(abs(best[0] - q) < 0.08 * q for q in rates):
            r["vib_hz"], r["vib_cents"] = best

    r["stereo"] = None
    if x.shape[1] >= 2:
        L, R = x[:, 0], x[:, 1]
        mid, side = (L + R) / 2, (L - R) / 2
        fm, Pm = ss.welch(mid, sr, nperseg=8192)
        _, Ps = ss.welch(side, sr, nperseg=8192)
        r["stereo"] = {
            "side_mid_db": [float(max(db(Ps[(fm >= lo) & (fm < hi)].sum()) - db(Pm[(fm >= lo) & (fm < hi)].sum()), -60)) for _, lo, hi in STEREO_BANDS],
            "corr": float(np.corrcoef(L, R)[0, 1]) if L.std() > EPS and R.std() > EPS else 1.0,
        }
    return r


def fmt(v, unit="", nd=1):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "—"
    return f"{v:.{nd}f}{unit}"


def profile_rows(r):
    envc = " (확신 낮음)" if r["env_low_conf"] else ""
    rows = [("RMS", fmt(r["rms_db"], " dBFS")), ("피크", fmt(r["peak_db"], " dBFS")), ("크레스트", fmt(r["crest_db"], " dB"))]
    rows += [(f"대역 {band_name(lo, hi)}", fmt(v, " dB")) for (lo, hi), v in zip(BANDS, r["bands_db"])]
    rows += [("밝기 (센트로이드)", fmt(r["centroid_hz"], " Hz", 0)), ("롤오프 85%", fmt(r["rolloff_hz"], " Hz", 0)),
             ("음 머리/몸통 밝기 비 (필터 엔벨로프)", fmt(r["filter_env_ratio"], "", 2)),
             ("검출 음 수", str(r["onsets"]) + (" (음이 붙어 있어 일부만 잡힘)" if r["env_low_conf"] else "")),
             ("Attack (10→90%)", fmt(r["attack_ms"], " ms") + envc),
             ("Decay (피크→−12 dB)", fmt(r["decay_ms"], " ms") + (" (다음 음까지 안 떨어짐 포함)" if r["decay_lower_bound_frac"] > 0.3 else "") + envc),
             ("Sustain (음 중간, 피크 대비)", fmt(r["sustain_db"], " dB") + envc)]
    conf = " (확신 낮음)" if r["low_conf"] else ""
    rows += [("음높이 (중앙값)", f"{r['note']} {fmt(r['f0_hz'], ' Hz')}{conf}"), ("단음 비율", fmt(r["voiced_frac"] * 100, "%", 0)),
             ("파형 성격", r["waveform"] + conf)]
    if r["harmonics_db"]:
        rows.append(("배음 h2..h8 (기음 대비)", " ".join(fmt(v, "", 0) for v in r["harmonics_db"][1:]) + " dB" + conf))
    rows += [("홀수/짝수 배음 비", fmt(r["odd_even_db"], " dB") + conf), ("배음 사이 잡음 비", fmt(r["inharmonic_db"], " dB") + conf),
             ("평탄도 (잡음스러움)", fmt(r["flatness_db"], " dB"))]
    if r["stereo"]:
        rows += [(f"스테레오 사이드/미드 {n}", fmt(v, " dB")) for (n, _, _), v in zip(STEREO_BANDS, r["stereo"]["side_mid_db"])]
        rows.append(("좌우 상관", fmt(r["stereo"]["corr"], "", 2)))
    am = f"{fmt(r['am_hz'], ' Hz')} / {fmt(r['am_depth_db'], ' dB')}" + (" (음 반복 리듬, 트레몰로 아님)" if r["am_rhythmic"] else "")
    rows += [("음량 흔들림 (트레몰로)", am), ("비브라토", f"{fmt(r['vib_hz'], ' Hz')} / ±{fmt(r['vib_cents'], ' cent', 0)}" + conf),
             ("꼬리 (음 사이 끝 25%, 대략)", fmt(r["tail_db"], " dB") + envc)]
    return rows


def has_trem(r):
    return np.isfinite(r["am_hz"]) and r["am_depth_db"] > 1.5 and not r["am_rhythmic"]


def has_vib(r):
    return np.isfinite(r["vib_hz"]) and r["vib_cents"] > 10 and not r["low_conf"]


def compare_rows(a, b):
    rows = []
    ok = "맞음"
    lc = " (확신 낮음)" if a["low_conf"] or b["low_conf"] else ""

    d = b["rms_db"] - a["rms_db"]
    rows.append(("RMS", fmt(a["rms_db"], " dBFS"), fmt(b["rms_db"], " dBFS"), f"{d:+.1f} dB", f"볼륨/게인 {d:+.1f} dB (먼저)" if abs(d) > 1 else ok))
    for (lo, hi), va, vb in zip(BANDS, a["bands_db"], b["bands_db"]):
        d = vb - va
        rows.append((f"대역 {band_name(lo, hi)}", fmt(va, " dB"), fmt(vb, " dB"), f"{d:+.1f} dB", f"EQ {band_name(lo, hi)} {d:+.1f} dB" if abs(d) > 3 else ok))

    ratio = b["centroid_hz"] / a["centroid_hz"] if a["centroid_hz"] else float("nan")
    act = "필터 컷오프 올림 (또는 더 밝은 파형)" if ratio > 1.15 else "필터 컷오프 내림" if ratio < 0.87 else ok
    rows.append(("밝기 (센트로이드)", fmt(a["centroid_hz"], " Hz", 0), fmt(b["centroid_hz"], " Hz", 0), f"×{fmt(ratio, '', 2)}", act))
    fa, fb = a["filter_env_ratio"], b["filter_env_ratio"]
    if np.isfinite(fa) and np.isfinite(fb):
        act = "필터 Env Amount 올림, Decay 짧게 (음 머리 플럭)" if fb > fa * 1.2 else "필터 Env Amount 내림 (음 머리 덜 밝게)" if fb < fa / 1.2 else ok
    else:
        act = "음 길이 부족, 귀로"
    rows.append(("음 머리/몸통 밝기 비", fmt(fa, "", 2), fmt(fb, "", 2), "", act))

    few = a["notes_measured"] < 4 or b["notes_measured"] < 4
    ec = " (확신 낮음)" if a["env_low_conf"] or b["env_low_conf"] else ""
    for key, name, knob in (("attack_ms", "Attack", "Attack"), ("decay_ms", "Decay", "Decay")):
        va, vb = a[key], b[key]
        if few or not (np.isfinite(va) and np.isfinite(vb)):
            rows.append((name, fmt(va, " ms"), fmt(vb, " ms"), "", "음 수 부족, 귀로"))
            continue
        r_ = vb / va if va > 0 else float("inf")
        act = ok
        if abs(vb - va) > 3 and r_ > 1.5:
            act = f"{knob} 늘림"
        elif abs(vb - va) > 3 and r_ < 0.67:
            act = f"{knob} 줄임"
        rows.append((name, fmt(va, " ms"), fmt(vb, " ms"), f"×{fmt(r_, '', 2)}{ec}", act))
    d = b["sustain_db"] - a["sustain_db"]
    act = "음 수 부족, 귀로" if few else (f"Sustain {'올림' if d > 0 else '내림'} ({d:+.1f} dB)" if abs(d) > 3 else ok)
    rows.append(("Sustain", fmt(a["sustain_db"], " dB"), fmt(b["sustain_db"], " dB"), fmt(d, " dB") + ec, act))

    act = ok if a["waveform"] == b["waveform"] else f"파형: {b['waveform']}에 가깝게"
    rows.append(("파형 성격", a["waveform"], b["waveform"], lc.strip(), act))
    if a["harmonics_db"] and b["harmonics_db"]:
        d = b["harmonics_db"][1] - a["harmonics_db"][1]
        act = f"옥타브 위 오실레이터/서브 오실레이터 양 조절 (2배음 {d:+.1f} dB)" if abs(d) > 6 else ok
        rows.append(("2배음 (기음 대비)", fmt(a["harmonics_db"][1], " dB"), fmt(b["harmonics_db"][1], " dB"), f"{d:+.1f} dB{lc}", act))

    dfl = b["flatness_db"] - a["flatness_db"]
    dih = b["inharmonic_db"] - a["inharmonic_db"] if np.isfinite(a["inharmonic_db"]) and np.isfinite(b["inharmonic_db"]) else 0.0
    dn = dih if np.isfinite(a["inharmonic_db"]) and np.isfinite(b["inharmonic_db"]) and not lc else dfl
    act = "드라이브/노이즈 조금" if dn > 3 else "드라이브 줄임" if dn < -3 else ok
    rows.append(("잡음·드라이브 (평탄도 / 배음 사이)", f"{fmt(a['flatness_db'])} / {fmt(a['inharmonic_db'])}", f"{fmt(b['flatness_db'])} / {fmt(b['inharmonic_db'])}", f"{dfl:+.1f} / {dih:+.1f} dB{lc}", act))

    if a["stereo"] or b["stereo"]:
        sa = a["stereo"]["side_mid_db"] if a["stereo"] else [-60.0] * 3
        sb = b["stereo"]["side_mid_db"] if b["stereo"] else [-60.0] * 3
        acts = []
        if sb[1] - sa[1] > 3 or sb[2] - sa[2] > 3:
            acts.append("코러스·유니즌 디튠·스테레오 폭 늘림")
        elif sa[1] - sb[1] > 3 or sa[2] - sb[2] > 3:
            acts.append("스테레오 폭 줄임")
        if sa[0] > -15:
            acts.append("저역은 모노로")
        rows.append(("스테레오 사이드/미드 (저/중/고)", " / ".join(fmt(v) for v in sa), " / ".join(fmt(v) for v in sb),
                     " / ".join(f"{y - x:+.1f}" for x, y in zip(sa, sb)) + " dB", ", ".join(acts) or ok))

    ta, tb = has_trem(a), has_trem(b)
    act = ok if ta == tb else (f"LFO 트레몰로 추가, rate {b['am_hz']:.1f} Hz" if tb else "트레몰로 제거")
    rows.append(("트레몰로", fmt(a["am_hz"], " Hz") if ta else "없음", fmt(b["am_hz"], " Hz") if tb else "없음", "", act))
    va, vb = has_vib(a), has_vib(b)
    act = ok if va == vb else (f"LFO 비브라토 추가, rate {b['vib_hz']:.1f} Hz, ±{b['vib_cents']:.0f} cent" if vb else "비브라토 제거")
    rows.append(("비브라토", fmt(a["vib_hz"], " Hz") if va else "없음", fmt(b["vib_hz"], " Hz") if vb else "없음", lc.strip(), act))

    d = b["tail_db"] - a["tail_db"]
    act = ok if not np.isfinite(d) or abs(d) <= 4 else ("Release/리버브/딜레이 늘림 (대략)" if d > 0 else "Release/리버브/딜레이 줄임 (대략)")
    rows.append(("꼬리 (대략)", fmt(a["tail_db"], " dB"), fmt(b["tail_db"], " dB"), fmt(d, " dB") + ec, act))
    return rows


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def jsonable(o):
    if isinstance(o, dict):
        return {k: jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="톤 측정·비교")
    p.add_argument("mode", choices=["profile", "compare"])
    p.add_argument("files", nargs="+")
    p.add_argument("--start", type=float)
    p.add_argument("--end", type=float)
    p.add_argument("--bpm", type=float)
    p.add_argument("--bars")
    p.add_argument("--json")
    a = p.parse_args(argv)
    need = 1 if a.mode == "profile" else 2
    if len(a.files) != need:
        p.error(f"{a.mode}에는 파일 {need}개가 필요합니다")
    profs = []
    for f in a.files:
        x, sr = load(f)
        profs.append(profile(select(x, sr, a), sr))
    if a.mode == "profile":
        print(table(["항목", "값"], profile_rows(profs[0])))
        result = profs[0]
    else:
        rows = compare_rows(*profs)
        print(table(["항목", "내 소리", "레퍼런스", "차이", "손볼 방향"], rows))
        todo = [r for r in rows if r[4] != "맞음"]
        print(f"\n손볼 곳 {len(todo)}개. 맨 위 하나만 고치고 다시 바운스해서 비교하세요.")
        result = {"mine": profs[0], "ref": profs[1], "rows": rows}
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(jsonable(result), fh, ensure_ascii=False, indent=1)
    return result


if __name__ == "__main__":
    main()
