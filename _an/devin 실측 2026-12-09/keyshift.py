import sys, numpy as np, librosa, subprocess, os
sys.stdout.reconfigure(encoding='utf-8')
R=r"C:\Projects\album"
def chroma(rel):
    raw=subprocess.run(["ffmpeg","-v","error","-i",os.path.join(R,rel),"-f","f32le","-ac","1","-ar","22050","-"],capture_output=True,check=True).stdout
    y=np.frombuffer(raw,np.float32)
    return librosa.feature.chroma_cqt(y=y,sr=22050).mean(1)
pairs=[("01 고물/고물 (스템 합친 레퍼런스).wav","01 고물/레퍼런스 B (40298565)/고물 B 남자 +3 (40298565)/고물 B 남자 +3 (40298565).m4a"),
("01 고물/고물 (스템 합친 레퍼런스).wav","01 고물/스템 1마디맞춤 (GarageBand용, 44.1k)/고물 (스템 합친 레퍼런스).wav"),
("02 초록 불/초록 불.m4a","02 초록 불/남자 G (da1705e8)/초록 불 B 남자 G (da1705e8)/초록 불 B 남자 G (da1705e8).m4a"),
("01 고물/스템 (98BPM)/3 Bass.wav","01 고물/레퍼런스 B (40298565)/고물 B 남자 +3 (40298565)/스템 (99BPM)/3 Bass.wav"),
("02 초록 불/스템 1마디맞춤 (GarageBand용)/3 Bass.wav","02 초록 불/남자 G (da1705e8)/초록 불 B 남자 G (da1705e8)/스템 (108BPM)/3 Bass.wav")]
for a,b in pairs:
    ca,cb=chroma(a),chroma(b)
    sc=[(np.corrcoef(np.roll(ca,k),cb)[0,1],k) for k in range(12)]
    sc.sort(reverse=True)
    print(os.path.basename(a),'->',os.path.basename(b),' best shift (semitones up):',[(k if k<=6 else k-12, round(r,3)) for r,k in sc[:3]])
