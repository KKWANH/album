import numpy as np
from pathlib import Path
from pedalboard import (
    Pedalboard, Chorus, Reverb, Delay, Distortion, Bitcrush,
    HighpassFilter, LowpassFilter, PeakFilter, Compressor, Gain
)
from pedalboard.io import AudioFile

SRC = r"C:\Projects\album\01 고물\레퍼런스 B (40298565)\프로젝트 맞춤 v2 (45마디 전환 살림)\B 4 기타 (+3, 98BPM, 1마디, v2).wav"
OUT_DIR = Path(__file__).parent / "wav"
OUT_DIR.mkdir(exist_ok=True)

with AudioFile(SRC) as f:
    sr = f.samplerate
    start_sec = 20.0
    dur_sec = 18.0
    f.seek(int(start_sec * sr))
    audio = f.read(int(dur_sec * sr))

chains = {
    "0_original": Pedalboard([]),
    "1_shoegaze_wall": Pedalboard([
        Distortion(drive_db=18.0),
        Chorus(rate_hz=1.2, depth=0.7, mix=0.5),
        LowpassFilter(cutoff_frequency_hz=6500),
        Reverb(room_size=0.85, damping=0.4, wet_level=0.55, dry_level=0.6, width=1.0),
        Gain(gain_db=-3.0),
    ]),
    "2_lofi_telephone": Pedalboard([
        HighpassFilter(cutoff_frequency_hz=450),
        LowpassFilter(cutoff_frequency_hz=3200),
        Distortion(drive_db=10.0),
        Bitcrush(bit_depth=10),
        Reverb(room_size=0.25, wet_level=0.3, dry_level=0.7),
        Gain(gain_db=-2.0),
    ]),
    "3_clean_hifi_space": Pedalboard([
        HighpassFilter(cutoff_frequency_hz=90),
        PeakFilter(cutoff_frequency_hz=450, gain_db=-3.5, q=1.2), # boxy 제거
        PeakFilter(cutoff_frequency_hz=3800, gain_db=2.5, q=0.9), # 선명도
        Compressor(threshold_db=-18, ratio=3.0, attack_ms=25, release_ms=120),
        Delay(delay_seconds=0.306, feedback=0.25, mix=0.25), # 98BPM 1/8d
        Reverb(room_size=0.4, damping=0.6, wet_level=0.2, dry_level=0.8),
    ]),
}

processed_clips = []
for name, board in chains.items():
    out_audio = board(audio, sr)
    out_path = OUT_DIR / f"{name}.wav"
    with AudioFile(str(out_path), "w", sr, out_audio.shape[0]) as f:
        f.write(out_audio)
    print(f"Generated {out_path.name}")
    processed_clips.append(out_audio)

# 이어붙인 파일 만들기 (사이에 1초 무음)
silence = np.zeros((audio.shape[0], int(sr * 1.0)), dtype=np.float32)
all_pieces = []
for clip in processed_clips:
    all_pieces.append(clip)
    all_pieces.append(silence)

combined = np.concatenate(all_pieces[:-1], axis=1)
comb_path = OUT_DIR / "전부_비교_순서대로(원본_슈게이즈_로파이_클린공간계).wav"
with AudioFile(str(comb_path), "w", sr, combined.shape[0]) as f:
    f.write(combined)
print(f"Generated {comb_path.name}")
