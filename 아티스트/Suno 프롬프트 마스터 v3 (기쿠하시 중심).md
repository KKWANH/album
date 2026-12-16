# 『Data Roaming』 Suno 프롬프트 v3
작성: 2026-12-10 Devin (외부 리뷰어) | 고침: 2026-12-10 (레퍼런스 곡명 복사 제거, 확정 가사 복원) / 2026-12-10 (사운드 방향: 가벼운 청춘펑크·J-pop 기타록·한국 인디 밴드. 베드룸 팝·전자 줄임)

- 사운드 기준 (느낌만): 검정치마, 설(SURL), 쏜애플, 기쿠하시. Suno는 아티스트 이름을 막으므로 Style에는 이름을 쓰지 않는다
- 공통 편성: 기타 2대 + 베이스 + 드럼. 건반은 필요할 때 한 대. 신스·보코더·패드는 기본으로 안 쓴다

- 레퍼런스는 느낌만 가져온다. 레퍼런스 곡명·가사·제목 구조는 쓰지 않는다
- 가사는 `_작업실/정보/가사/`의 확정본을 그대로 쓴다. 이 문서의 신곡 가사 2개(「기내 모드」, 「남의 고양이」)는 제안이다
- Exclude 칸은 비운다. 피하고 싶은 소리는 Style 안에서 원하는 소리를 구체적으로 써서 막는다
- 보컬: 낮은 남자 목소리. 여자 목소리는 기계·AI 음성일 때만

## Suno 설정 (확인 안 됨)
6.1 Pro와 Wild의 차이, 기이함·스타일 영향 슬라이더 효과는 공식 문서로 확인하지 못했다. 앞선 답의 "Pro 추천, 기이함 18%, 스타일 영향 80%"는 근거 없는 추정이었다.
한 번 비교해서 정한다:
1. 01 「기내 모드」 프롬프트로 Pro 2개, Wild 2개를 뽑는다. 슬라이더는 기본값
2. 기타가 앞에 있고 보컬이 반쯤 묻히는 쪽을 고른다
3. 고른 모델에서 기이함만 낮게/높게 한 번씩 더 뽑아 비교한다

---

## 01. 기내 모드 (제안 제목)
1:50 / 168 BPM / A Major. 짧고 빠른 청춘펑크 오프닝. 착륙해서 휴대폰을 아직 안 켠 상태.

### Style
```text
short fast youth punk opener, korean indie band meets j-pop guitar rock, bright slightly crunchy electric guitar riff repeated like a chant, second guitar strumming open chords, busy eighth-note bass, tight energetic live drums with snare on every backbeat and open hi-hats on the hook, deadpan low male vocal that stays calm while the band rushes, garage room sound, no synths, no keyboards, ends abruptly on the last downbeat, 168 BPM
```

### Lyrics
```text
[Intro - guitar riff alone, then full band]

[Verse 1]
바퀴가 땅에 닿고
누가 먼저 박수를 쳤어
창문 덮개를 올렸다 내렸다
밖은 아직 비 온대

[Hook]
아직 기내 모드
아직 기내 모드
문 열리는 소리
남의 나라 냄새

[Guitar break - riff, drums double-time]

[Verse 2]
내 거랑 똑같은 가방이
벨트 위를 두 바퀴째 돌아
아무도 안 가져가길래
그냥 보고 있었어

[Hook]
아직 기내 모드
아직 기내 모드
문 열리는 소리
남의 나라 냄새

[Outro - riff once more, abrupt stop]
```

---

## 02. 고물
3:37 / 98 BPM / 원키 (E 중심). 기존 버전 보존. Suno 재생성은 스케치 비교용으로만.

### Style
```text
bedroom shoegaze slowcore ballad, warm clean semi-hollow electric guitar arpeggios with spring reverb, unusual tension chords that resolve late, soft brushed drums, round bass, faint pad underneath, deep low male vocal sung an octave down, almost spoken, intimate and unbothered, light tape hiss, guitars swell on the chorus without getting loud, 98 BPM
```

### Lyrics (확정본 그대로)
```text
[Intro - clean guitar arpeggio]

[Verse]
나를 닮은 고물아
코드 뽑아도 웃던 놈아
새것들 사이에 세워 두면
넌 제일 먼저 꺼졌지

[Chorus]
쓸모로 사랑하면
다 버려지는 거야
쓸모가 없어서
난 너를 오래 썼어

[Interlude - guitar swell]

[Verse]
나를 닮은 고물아
코드 뽑아도 웃던 놈아
새것들 사이에 세워 두면
넌 제일 먼저 꺼졌지

[Chorus]
쓸모로 사랑하면
다 버려지는 거야
쓸모가 없어서
난 너를 오래 썼어

[End - guitar rings out]
```

---

## 03. 초록 불
108 BPM / E Major. 앨범에서 J-pop 쪽으로 가장 멀리 가는 곡 (대비 1번). 전자 소리는 빼고 기타로. 남자 보코더 훅을 살릴지는 열린 질문.

### Style
```text
bright j-pop guitar rock like a 2000s anime opening played by a small band, tight palm-muted electric guitars with a catchy single-note lead riff, clean arpeggio guitar answering it, busy melodic bass, punchy live drums with crash accents and driving eighth-note hi-hats, low male lead vocal, short japanese hook sung with a held last vowel, english post-chorus chant, no synths, no vocoder, 108 BPM
```

### Lyrics (확정본 그대로)
```text
[Intro - lead guitar riff]

[Hook]
ねえ 呼んでみて、なまえ なまえ(え—)
ねえ 間違えて、もっと もっと

[Instrumental]

[Verse 1]
충전 중인 건 누구였나
불 꺼진 방에 깜빡이는 거
대답 없는 건 누구였나
천천히 숨 쉬는 초록 불

[Post-Chorus]
say it wrong, say it wrong

[Hook]
ねえ 呼んでみて、なまえ なまえ(え—)
ねえ 間違えて、もっと もっと
ねえ 呼んでみて、なまえ なまえ(え—)
ねえ 間違えて、もっと もっと

[Instrumental 2]

[Verse 2]
충전 중인 건 누구였나
불 꺼진 방에 깜빡이는 거
대답 없는 건 누구였나
천천히 숨 쉬는 초록 불

[Post-Chorus]
say it wrong, say it wrong

[Break]
[Build]

[Final Hook]
ねえ 呼んでみて、なまえ なまえ(え—)
ねえ 間違えて、もっと もっと

[End]
```

---

## 04. mOTORIK
3:52 / 132 BPM / G minor. 연주곡. 선글라스 낀 베를리너: 차분하게 하나씩 쌓는다. 클럽 소리 아님.

### Style
```text
instrumental krautrock band piece, steady motorik 8-beat drums with closed hi-hats and a dry snare, pulsing 16th-note bass on one note, muted guitar pulse doubling the bass, clean rhythm guitar chords added one layer at a time, a single quiet organ line later, cool and composed, never aggressive, no drops, no club sound, mid-volume all the way, 132 BPM
```

### Lyrics
```text
[Instrumental]
[Intro - bass pulse and muted guitar]
[Drums enter]
[Clean guitar layer]
[Organ layer]
[Peak stays controlled]
[Layers drop out one by one]
[End on bass pulse]
```

---

## 05. Interlude (피아노)
1:30 / 자유 박. 직접 친 피아노를 손보는 곡이라 Suno는 분위기 참고용만.

### Style
```text
solo felt upright piano, slow rubato, quiet room, audible pedal and hammer noise, simple melancholic melody over open chords, close mic, no other instruments
```

### Lyrics
```text
[Instrumental]
[Solo piano]
[Fade into silence]
```

---

## 06. 웃돈
6/8 / 70 BPM / D Major. 조용한 벌스에서 마지막 후렴의 기타 벽까지.

### Style
```text
6/8 korean indie rock ballad that builds, warm organ and clean electric guitar intro, soft drums in 6/8, low unbothered male vocal, quiet third verse, rough distorted bridge, final chorus is the loudest with big open guitars, long melodic guitar solo outro, 70 BPM
```

### Lyrics (확정본 그대로)
```text
[Intro - organ and clean guitar]

[Verse 1]
웃돈 주고 너를 만났어
제일 좋은 자리였대
신발 끈을 두 번 맸어
안 풀렸는데

[Verse 2]
다들 소리를 지르더라
옆에서 누가 울더라
나도 따라 입을 벌렸어
타이밍은 맞았어

[Chorus]
이렇게 시끄러운데
하나도 안 울려
어쩌지
어쩌지

[Verse 3 - quiet]
아직 어리대
그 말 들을 때마다
글씨 날아간 영수증 같아

[Bridge - rough, noisy]
더럽고 역겹고 시끄러운
그런 하루를 보내자
니가 말한 적 없던 그 거짓말에
내 몸은 얼얼해졌어

[Final Chorus - loudest]
이렇게 시끄러운데
하나도 안 울려
어쩌지
어쩌지

[Outro - long guitar solo]
```

---

## 07. 남의 고양이 (제안 제목)
2:30 / 132 BPM / C Major. 가볍게 튀는 한국 인디 기타팝. 빌린 방 창틀에 오는 아랫집 고양이.

### Style
```text
light bouncy korean indie guitar pop with a j-pop melody, sweet clean electric guitar lead line, second guitar strumming bright chords, walking melodic bass, loose live drums with a skipping hi-hat, low gentle male vocal sung casually, a little sloppy and warm, garage band sound, no synths, short and unhurried, 132 BPM
```

### Lyrics
```text
[Intro - guitar lead line and strummed chords]

[Verse 1]
빌린 방 창틀에
아랫집 고양이가 와
이름을 몰라서
아무렇게나 불렀어

[Verse 2]
우유는 주면 안 된대
찾아보고 알았어
빵 껍질을 내밀었더니
냄새만 맡고 가

[Chorus]
또 오면 문 열어 둘게
안 오면 그냥 닫고
꼬리 끝만
커튼 사이로

[Guitar solo - short, lazy]

[Verse 3 - quieter]
가방 싸는 날 아침에
창틀에 털이 몇 가닥
떼어 내려다
말았어

[Chorus]
또 오면 문 열어 둘게
안 오면 그냥 닫고
꼬리 끝만
커튼 사이로

[Outro - guitar melody fades]
```

---

## 08. 대교
3:30 / 105 BPM. 연주곡. 밴드가 점점 커지는 기타록. 앨범의 가장 큰 소리.

### Style
```text
instrumental korean indie rock that builds from quiet to huge, clean guitar arpeggio intro, steady mid-tempo drums growing into crashing cymbals, two distorted guitars trading a clear melody, bass climbing underneath, big and emotional but not harsh, no synths, ends on ringing guitar feedback, 105 BPM
```

### Lyrics
```text
[Instrumental]
[Intro - clean guitar arpeggio]
[Build - guitars stack]
[Peak - warm wall of guitars]
[Decay - feedback fades]
```

---

## 09. High Flight
연주곡 + 끝에 옆방 TV처럼 묻힌 낭독과 화면조정 비프음. 낭독은 본인 또는 낮은 목소리 지인이 녹음한다 (Suno 목소리 안 씀).

### Style
```text
instrumental, simple late-night indie band piece, clean electric guitar melody and acoustic guitar strumming, brushed drums, warm bass, a little tape wobble, calm and slightly witty, ends with distant muffled old tv sound and a long test-tone beep
```

### Lyrics
```text
[Instrumental]
[Main theme]
[Theme repeats softer]
[Music thins out]
[Distant old TV sound]
[Test tone beep]
[End]
```
