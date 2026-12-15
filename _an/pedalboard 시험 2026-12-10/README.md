# pedalboard 이펙트·EQ 시험 (2026-12-10, Devin 외부 리뷰)

UI 화면 조작 없이 파이썬 코드로 오디오 스템에 EQ, 컴프레서, 디스토션, 코러스, 딜레이, 리버브 등을 직접 걸어 렌더링하는 시험.

- 도구: Spotify `pedalboard` 0.9.26 (C++ 오디오 엔진 기반 DSP 라이브러리)
- 원본 소스: `01 고물\레퍼런스 B (40298565)\프로젝트 맞춤 v2 (45마디 전환 살림)\B 4 기타 (+3, 98BPM, 1마디, v2).wav` 중 20초~38초(18초) 구간
- 다시 실행: `"C:\Program Files\Python313\python.exe" -X utf8 test.py`

## 생성된 파일 (`wav/`)
1. `0_original.wav`: 원본 기타 스템 (효과 없음)
2. `1_shoegaze_wall.wav`: 슈게이즈 기타 벽
   - Distortion (drive 18dB)
   - Chorus (rate 1.2Hz, depth 0.7, mix 50%)
   - LowpassFilter (6500Hz 커트)
   - Reverb (room size 0.85, wet 55%, wide stereo)
3. `2_lofi_telephone.wav`: 로파이 라디오 / 전화기 질감
   - HighpassFilter (450Hz) + LowpassFilter (3200Hz)
   - Distortion (10dB) + Bitcrush (10bit)
   - Small Room Reverb (wet 30%)
4. `3_clean_hifi_space.wav`: 정돈된 하이파이 어쿠스틱/공간계
   - HighpassFilter (90Hz 럼블 제거)
   - PeakFilter (450Hz -3.5dB 벙벙함 제거, 3800Hz +2.5dB 선명도 부스트)
   - Compressor (threshold -18dB, ratio 3:1, attack 25ms, release 120ms)
   - Delay (306ms 점8분음표 딜레이, mix 25%)
   - Subtle Plate Reverb (room 0.4, wet 20%)
5. `전부_비교_순서대로(원본_슈게이즈_로파이_클린공간계).wav`: 1초 무음을 두고 0~3번을 순서대로 이어붙인 파일

## 확인 결과 및 장단점
- **장점**: 화면을 보지 않고 수치(dB, Hz, ms)만으로 정확한 믹스/사운드 디자인 가능. 배치 처리로 10개 트랙 전체를 1초 만에 렌더링 가능.
- **연계**: 저장소의 톤 매칭 스크립트(`tone_match.py`)와 결합하면 "레퍼런스 주파수에 맞춰 EQ 밴드를 자동 계산하고 pedalboard로 걸어 렌더링"하는 완전 자동화 파이프라인도 구축 가능.
- **단점**: 가상악기(MIDI 노트 연주) 자체를 만드는 것은 아니고, 이미 렌더링된 오디오(기타/보컬/드럼 등 스템)에 이펙트 체인을 입히는 용도임.
