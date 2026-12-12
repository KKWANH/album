import subprocess, wave, os
from pathlib import Path

ESPEAK = r"C:\Users\kwanhki\AppData\Local\espeak-ng-portable\eSpeak NG\espeak-ng.exe"
os.environ["ESPEAK_DATA_PATH"] = str(Path(ESPEAK).parent)
OUT = Path(__file__).parent / "wav"
OUT.mkdir(exist_ok=True)

WORDS = [
    ("open_late", "en", "Open late"),
    ("bar", "en", "Bar"),
    ("geoeffnet", "de", "Geöffnet bis vier"),
    ("spaeti", "de", "Späti"),
    ("ouvert", "fr", "Ouvert"),
    ("friterie", "fr", "Friterie"),
    ("nachtwinkel", "nl", "Nachtwinkel"),
    ("open_tot_zes", "nl", "Open tot zes"),
    ("no_photos", "en", "No photos"),
    ("eingang", "de", "Eingang"),
]

STYLES = {
    "1_plain": [],
    "2_flat": ["-p", "0", "-s", "120"],
    "3_klatt": ["+klatt"],
    "4_klatt3_flat": ["+klatt3", "-p", "10", "-s", "110"],
}


def say(text, voice, extra, path, ssml=False):
    args = [ESPEAK, "--stdout", "--stdin", "-b", "1"]
    if extra and extra[0].startswith("+"):
        voice, extra = voice + extra[0], extra[1:]
    args += ["-v", voice, *extra]
    if ssml:
        args.append("-m")
    path.write_bytes(subprocess.run(args, input=text.encode("utf-8"), capture_output=True, check=True).stdout)


def concat(paths, dest, gap=0.3):
    with wave.open(str(paths[0])) as w:
        params = w.getparams()
    silence = b"\x00" * int(params.framerate * gap) * params.sampwidth * params.nchannels
    with wave.open(str(dest), "wb") as out:
        out.setparams(params)
        for p in paths:
            with wave.open(str(p)) as w:
                out.writeframes(w.readframes(w.getnframes()))
            out.writeframes(silence)


for style, extra in STYLES.items():
    files = []
    for name, voice, text in WORDS:
        p = OUT / f"{style}_{name}.wav"
        say(text, voice, extra, p)
        files.append(p)
    concat(files, OUT / f"전부 이어서_{style}.wav")

notes = [("Dai", 74), ("sy", 71), ("Dai", 67), ("sy", 62), ("give", 64), ("me", 66), ("your", 67), ("an", 64), ("swer", 67), ("do", 62)]
ssml = "<speak>" + " ".join(
    f'<prosody pitch="{int(440 * 2 ** ((m - 69) / 12))}Hz" rate="slow">{s}</prosody>' for s, m in notes
) + "</speak>"
say(ssml, "en+klatt3", ["-p", "50"], OUT / "5_daisy_bell_시도.wav", ssml=True)
print(subprocess.run([ESPEAK, "--version"], capture_output=True, text=True).stdout)
print(len(os.listdir(OUT)), "files")
