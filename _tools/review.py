"""Self-review: bounce vs reference + MIDI part checks.
usage: python3 review.py MIX.wav REF.wav BPM SECTIONS_JSON [MIDI_DIR]
SECTIONS_JSON: '[["intro",1,10],["verse",11,18],...]'
Prints a pass/fail rubric so problems are found before the user hears them.
"""
import sys, json, glob, numpy as np, soundfile as sf, scipy.signal as ss
mix, ref, bpm, secs = sys.argv[1], sys.argv[2], float(sys.argv[3]), json.loads(sys.argv[4])
mdir = sys.argv[5] if len(sys.argv) > 5 else None
BAR = 60 / bpm * 4
BANDS = [("sub", 20, 60), ("body", 60, 250), ("lowmid", 250, 500), ("mid", 500, 2000), ("presence", 2000, 6000), ("air", 6000, 16000)]
a, sr = sf.read(mix); b, _ = sf.read(ref)
def feats(x, s, e):
    seg = x[int((s - 1) * BAR * sr):int(e * BAR * sr)]
    m = seg.mean(1); sd = (seg[:, 0] - seg[:, 1]) / 2
    f, P = ss.welch(m, sr, nperseg=8192); t = P.sum()
    bands = {n: 10 * np.log10(P[(f >= lo) & (f < hi)].sum() / t + 1e-12) for n, lo, hi in BANDS}
    S = np.abs(ss.stft(m, sr, nperseg=1024, noverlap=512)[2]); fl = np.maximum(np.diff(S, axis=1), 0).sum(0)
    dens = len(ss.find_peaks(fl / (fl.mean() + 1e-9), height=1.5, distance=4)[0]) / (len(seg) / sr)
    return dict(rms=20 * np.log10(np.sqrt((m ** 2).mean()) + 1e-9), width=20 * np.log10(np.sqrt((sd ** 2).mean()) / np.sqrt((m ** 2).mean()) + 1e-9),
                cen=(f * P).sum() / t, dens=dens, **bands)
issues = []
print(f"{'section':10} {'rms':>11} {'width':>11} {'centroid':>11} {'onset/s':>9} | band diff (mix-ref) dB: " + " ".join(n for n, _, _ in BANDS))
rmsA, rmsB = [], []
for n, s, e in secs:
    A, B = feats(a, s, e), feats(b, s, e); rmsA.append(A["rms"]); rmsB.append(B["rms"])
    d = {k: A[k] - B[k] for k, _, _ in BANDS}
    print(f"{n:10} {A['rms']:5.1f}/{B['rms']:5.1f} {A['width']:5.1f}/{B['width']:5.1f} {A['cen']:5.0f}/{B['cen']:5.0f} {A['dens']:4.1f}/{B['dens']:4.1f} | " + " ".join(f"{d[k]:+5.1f}" for k, _, _ in BANDS))
    for k, v in d.items():
        if abs(v) > 3: issues.append(f"[{n}] {k} {v:+.1f} dB vs reference")
    if A["width"] < B["width"] - 3: issues.append(f"[{n}] narrower than reference by {B['width']-A['width']:.1f} dB")
    if A["dens"] > B["dens"] * 1.35: issues.append(f"[{n}] too many small hits ({A['dens']:.1f}/s vs {B['dens']:.1f}/s): busy, not full")
    if A["cen"] < B["cen"] * 0.75: issues.append(f"[{n}] darker than reference (centroid {A['cen']:.0f} vs {B['cen']:.0f} Hz)")
ca, cb = np.ptp(rmsA), np.ptp(rmsB)
print(f"section contrast (loudest-quietest): mix {ca:.1f} dB, ref {cb:.1f} dB")
if ca < cb - 2: issues.append("sections too similar in level: weak energy curve")
if mdir:
    import mido
    for fn in sorted(glob.glob(mdir + "/*.mid")):
        m = mido.MidiFile(fn); tpb = m.ticks_per_beat; t = 0; on = []
        for msg in mido.merge_tracks(m.tracks):
            t += msg.time
            if msg.type == "note_on" and msg.velocity > 1: on.append((t, msg.note, msg.velocity))
        if not on: continue
        bars = {}
        for t, n, v in on: bars.setdefault(t // (4 * tpb), set()).add((round((t % (4 * tpb)) / (tpb / 4)), n))
        keys = sorted(bars); rep = sum(1 for i in range(1, len(keys)) if bars[keys[i]] == bars[keys[i - 1]]) / max(1, len(keys) - 1)
        vel = np.std([v for _, _, v in on])
        grid = np.zeros(16)
        for t, n, v in on: grid[round((t % (4 * tpb)) / (tpb / 4)) % 16] += 1
        grid /= grid.sum(); onbeat = grid[[0, 4, 8, 12]].sum(); offs = grid[[2, 6, 10, 14]].sum()
        name = fn.split("/")[-1][:40]
        print(f"MIDI {name:40} repeat {rep:4.0%}  vel-sd {vel:4.1f}  on-beat {onbeat:4.0%}  off-8th {offs:4.0%}")
        if rep > 0.6: issues.append(f"{name}: {rep:.0%} of bars identical to the previous bar")
        if vel < 6: issues.append(f"{name}: velocities nearly flat (sd {vel:.1f})")
        if onbeat + offs > 0.85 and offs > 0.3: issues.append(f"{name}: all hits on 8th grid with heavy off-8ths -> 'oom-pah' (쿵짝) feel")
print("\nISSUES" if issues else "\nno rubric failures")
for i in issues: print(" -", i)
