# eSpeak NG 시험 (2026-12-10, Devin 외부 리뷰)
유흥가 자리(A4, 지금은 mOTORIK 후보)의 나레이션 조각을 옛날식 음성 합성기로 시험한 것. **제안 단계.** 쓸지는 사용자가 듣고 정한다.

- 도구: eSpeak NG 1.52.0 (규칙 기반 포먼트 합성, 신경망 아님). 라이선스 GPL-3.0
- 설치: 공식 MSI를 관리자 권한 없이 풀어서 씀 (`msiexec /a espeak-ng.msi /qn TARGETDIR=...` → `C:\Users\kwanhki\AppData\Local\espeak-ng-portable\eSpeak NG\`). 이렇게 풀면 `ESPEAK_DATA_PATH`를 지정해야 하고, 한글 경로에는 직접 쓰지 못해서 `--stdout`으로 받는다
- 다시 만들기: `"C:\Program Files\Python313\python.exe" -X utf8 make.py`

## 파일 (`wav/`)
| 앞머리 | 소리 |
|---|---|
| `1_plain_*` | 기본 목소리 |
| `2_flat_*` | 음높이 바닥(`-p 0`), 느리게(`-s 120`) |
| `3_klatt_*` | Klatt 포먼트 변형. 60~80년대 컴퓨터 말소리에 가장 가까움 |
| `4_klatt3_flat_*` | Klatt 3 + 낮고 느리게 |
| `5_daisy_bell_시도.wav` | SSML로 음절마다 음높이를 지정해 「Daisy Bell」 첫 줄을 부르게 한 시도. eSpeak는 노래 기능이 없어서 박자와 음 길이는 맞지 않는다 |
| `6_번쩍임_게이트+핑퐁딜레이.wav` | `4` 전체에 켜졌다 꺼지는 게이트와 좌우 딜레이를 대충 건 것. 방향 확인용 |
| `전부 이어서_*` | 단어 10개를 0.3초 간격으로 이은 것 |

단어: Open late, Bar, No photos (영어) / Geöffnet bis vier, Späti, Eingang (독일어) / Ouvert, Friterie (프랑스어) / Nachtwinkel, Open tot zes (네덜란드어)

1961년 벨 연구소가 IBM 7094로 부르게 한 「Daisy Bell」도 기계 학습이 아니라 계산으로 만든 합성 음성이다. 노래까지 원하면 eSpeak 말고 노래 합성기(예: 음 높이와 길이를 악보로 받는 포먼트 합성)를 따로 찾아봐야 한다.
