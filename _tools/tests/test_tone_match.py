"""Synthetic checks for tone_match.py. Run: python3 _tools/tests/test_tone_match.py"""
import os, sys, tempfile
import numpy as np, soundfile as sf

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tone_match as tm

SR = 44100


def notes(wave="saw", f0=110.0, attack=0.005, dur=2.0, every=0.5, note_len=0.45, cutoff=None):
    t = np.arange(int(SR * every)) / SR
    kmax = int((SR / 2 - 500) // f0)
    if wave == "sine":
        tone = np.sin(2 * np.pi * f0 * t)
    else:
        tone = np.zeros_like(t)
        for k in range(1, kmax + 1):
            if wave == "square" and k % 2 == 0:
                continue
            amp = 1 / k
            if cutoff:
                amp /= np.sqrt(1 + (k * f0 / cutoff) ** 4)
            tone += amp * np.sin(2 * np.pi * k * f0 * t)
    env = np.clip(t / attack, 0, 1) * np.where(t < note_len, 1.0, np.exp(-(t - note_len) / 0.005))
    one = tone * env
    x = np.tile(one, int(round(dur / every)))
    x = 0.3 * x / np.abs(x).max()
    return np.stack([x, x], 1)


def prof(x):
    return tm.profile(x, SR)


def rows(a, b):
    return {r[0]: r for r in tm.compare_rows(prof(a), prof(b))}


def test_waveforms():
    for wave, name in (("saw", "톱니"), ("square", "사각"), ("sine", "사인")):
        p = prof(notes(wave))
        assert p["waveform"] == name, (wave, p["waveform"], p["harmonics_db"])
        assert p["note"] == "A2", p["note"]


def test_attack():
    slow, fast = prof(notes(attack=0.05)), prof(notes(attack=0.005))
    assert 0.7 * 40 <= slow["attack_ms"] <= 1.3 * 40, slow["attack_ms"]
    assert fast["attack_ms"] < 15, fast["attack_ms"]
    r = rows(notes(attack=0.005), notes(attack=0.05))
    assert r["Attack"][4] == "Attack 늘림", r["Attack"]


def test_cutoff():
    r = rows(notes(cutoff=800), notes(cutoff=4000))
    assert r["밝기 (센트로이드)"][4].startswith("필터 컷오프 올림"), r["밝기 (센트로이드)"]


def test_identical():
    x = notes()
    bad = [r for r in tm.compare_rows(prof(x), prof(x)) if r[4] != "맞음"]
    assert not bad, bad


def test_stereo():
    mono = notes()
    from scipy.signal import butter, sosfilt
    hp = sosfilt(butter(4, 300, "hp", fs=SR, output="sos"), mono[:, 0])
    wide = mono.copy()
    d = int(0.012 * SR)
    wide[d:, 1] = mono[d:, 1] - hp[d:] + hp[:-d]
    r = rows(mono, wide)
    act = r["스테레오 사이드/미드 (저/중/고)"][4]
    assert "폭 늘림" in act, r["스테레오 사이드/미드 (저/중/고)"]
    assert "저역은 모노로" not in act, act


def test_level():
    x = notes()
    r = rows(x * 10 ** (-6 / 20), x)
    d = float(r["RMS"][3].split()[0])
    assert abs(d - 6) <= 0.5, r["RMS"]
    assert r["RMS"][4].startswith("볼륨/게인 +6"), r["RMS"]


def test_cli_wav_roundtrip():
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        sf.write(a, notes(cutoff=800), SR)
        sf.write(b, notes(cutoff=4000), SR)
        res = tm.main(["compare", a, b, "--bpm", "120", "--bars", "1-1", "--json", os.path.join(d, "o.json")])
        assert os.path.exists(os.path.join(d, "o.json")) and res["rows"]


if __name__ == "__main__":
    failed = 0
    for name, fn in sorted((k, v) for k, v in globals().items() if k.startswith("test_")):
        try:
            fn()
            print("PASS", name)
        except AssertionError as e:
            failed += 1
            print("FAIL", name, e)
    sys.exit(1 if failed else 0)
