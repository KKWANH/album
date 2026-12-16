# 『Data Roaming』 Suno 프롬프트 v3
작성: 2026-12-10 Devin (외부 리뷰어) | 고침: 2026-12-10 (레퍼런스 곡명 복사 제거, 확정 가사 복원) / 2026-12-10 (청춘펑크·J-pop·한국 인디 밴드) / 2026-12-10 (밴드 + 신스: 리듬은 기타, 리드는 신스. 「기계가 아닙니다」 추가) / 2026-12-10 (초록 불·고물 느리고 단순하게, 기계 음성 삭제, High Flight 연주곡 엔딩)

- 빠르게 쪼개는 J-pop 리듬(팜뮤트 연타, 잦은 필인, 애니 오프닝식 질주)은 쓰지 않는다. 연주하기 쉬운 단순한 리듬으로
- 앨범 메시지·트랙 구성은 `방향 토론 5 (가사 연구, 거리와 냄새, 아날로그).md`에서 상의 중

- 사운드 기준 (느낌만): 검정치마, 설(SURL), 쏜애플, 기쿠하시, 이츠(it's). Suno는 아티스트 이름을 막으므로 Style에는 이름을 쓰지 않는다
- 공통 편성: 리듬 기타 2대 + 베이스 + 드럼이 바닥. 리드 멜로디·훅·솔로 자리는 신스가 맡는다 (사용자가 리듬 기타는 치고 솔로는 안 치므로). 패드는 아껴 쓴다. 드럼 머신·EDM 비트는 쓰지 않는다
- 신스 기본 소리: 아날로그 모노 리드(살짝 디튠, 짧은 글라이드), 가끔 밝은 폴리 신스 코드

- 레퍼런스는 느낌만 가져온다. 레퍼런스 곡명·가사·제목 구조는 쓰지 않는다
- 가사는 `_작업실/정보/가사/`의 확정본을 그대로 쓴다. 이 문서의 신곡 가사 2개(「기내 모드」, 「남의 고양이」)는 제안이다
- 트랙 번호: 「기계가 아닙니다」를 7번에 넣은 10곡 배치는 Devin 제안이다
- Exclude 칸은 비운다. 피하고 싶은 소리는 Style 안에서 원하는 소리를 구체적으로 써서 막는다
- 보컬: 낮은 남자 목소리

## Suno 설정 (확인 안 됨)
6.1 Pro와 Wild의 차이, 기이함·스타일 영향 슬라이더 효과는 공식 문서로 확인하지 못했다. 앞선 답의 "Pro 추천, 기이함 18%, 스타일 영향 80%"는 근거 없는 추정이었다.
한 번 비교해서 정한다:
1. 01 「기내 모드」 프롬프트로 Pro 2개, Wild 2개를 뽑는다. 슬라이더는 기본값
2. 리듬 기타가 단단하고 신스 리드가 또렷하며 보컬이 반쯤 묻히는 쪽을 고른다
3. 고른 모델에서 기이함만 낮게/높게 한 번씩 더 뽑아 비교한다

---

## 01. 기내 모드 (제안 제목)
1:50 / 168 BPM / A Major. 짧고 빠른 청춘펑크 오프닝. 착륙해서 휴대폰을 아직 안 켠 상태.

### Style
```text
short fast youth punk opener with synths, korean indie band meets j-pop guitar rock, two crunchy rhythm guitars driving steady eighth notes, bright detuned analog synth lead playing a riff repeated like a chant, busy eighth-note bass, tight energetic live drums with snare on every backbeat and open hi-hats on the hook, deadpan low male vocal that stays calm while the band rushes, garage room sound, ends abruptly on the last downbeat, 168 BPM
```

### Lyrics
```text
[Intro - synth riff over muted rhythm guitar, then full band]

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

[Synth break - riff, drums double-time]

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

[Outro - synth riff once more, abrupt stop]
```

---

## 02. 고물
3:37 / 98 BPM / 원키 (E 중심). 기존 버전 보존. Suno 재생성은 스케치 비교용으로만.

### Style
```text
slow spacious slowcore ballad, warm clean semi-hollow electric guitar arpeggios with spring reverb, unusual tension chords that resolve late, sparse soft brushed drums in a relaxed half-time feel, no fills, never speeds up, round bass with long notes, faint pad underneath, deep low male vocal sung an octave down, almost spoken, intimate and unbothered, light tape hiss, guitars swell on the chorus without getting loud, 98 BPM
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
108 BPM / E Major. 느긋한 미드템포 인디록. 리듬은 단순한 기타 스트럼, 리드 리프는 신스. 남자 보코더 훅을 살릴지는 열린 질문.

### Style
```text
laid-back mid-tempo korean indie rock with a warm melody, simple open-chord rhythm guitar strummed in plain eighths, second guitar holding long chords, one catchy analog synth lead riff played slowly, round simple bass on root notes, relaxed steady drums with very few fills, nothing chopped or rushed, easy to play live, low male lead vocal, short japanese hook sung with a held last vowel, english post-chorus line sung softly, 108 BPM
```

### Lyrics (확정본 그대로)
```text
[Intro - synth lead riff over rhythm guitars]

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
instrumental krautrock band piece, steady motorik 8-beat drums with closed hi-hats and a dry snare, pulsing 16th-note synth bass on one note, simple cold analog synth sequence, clean rhythm guitar chords added one layer at a time, later a quiet string pad and short brass swells, cool and composed, never aggressive, no drops, no club sound, mid-volume all the way, 132 BPM
```

### Lyrics
```text
[Instrumental]
[Intro - synth bass pulse and synth sequence]
[Drums enter]
[Clean guitar layer]
[Strings layer]
[Brass swells, peak stays controlled]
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
6/8 korean indie rock ballad that builds, warm organ and clean rhythm guitar intro, soft drums in 6/8, low unbothered male vocal, a soft synth line doubling the vocal melody in the chorus, quiet third verse, rough distorted bridge, final chorus is the loudest with big open guitars and a wide synth pad underneath, long melodic guitar solo outro, 70 BPM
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

## 07. 기계가 아닙니다
기존 곡 (채택 데모 v7 cover 39d9e9d6). 앨범에 넣을지 상의 중 (사용자: 톤·가사 느낌이 앨범과 안 맞음, 2026-12-10). 기계 음성 "다시 시도"는 뺐다.

### Style
```text
korean indie rock with synths, steady driving rhythm guitars in eighth notes, tight bass and live drums, cold analog synth lead playing the main hook, low deadpan male lead vocal, final chorus opens into a wide wall of fuzzy guitars with the synth lead on top, outro calm and quiet
```

### Lyrics (확정본, 미정 부분 제외)
```text
[Intro - synth hook over rhythm guitars]

[Verse 1]
서명이 매번 조금씩 달라
어제 건 내 거 맞나
손톱이 또 자랐네
안 시켰는데

[Chorus]
나는 기계가 아닙니다
[instrumental fill]

[Verse 2]
내 목소리는 3초면 된대
나는 20년 걸렸는데

[Chorus]
나는 기계가 아닙니다
[instrumental fill]

[Final Chorus - wall of guitars, synth lead on top]
나는 기계가 아닙니다
나는 기계가 아닙니다

[Outro - quiet]
아 다행이다
아 다행이다
```

---

## 08. 남의 고양이 (제안 제목)
2:30 / 132 BPM / C Major. 가볍게 튀는 한국 인디 기타팝. 빌린 방 창틀에 오는 아랫집 고양이.

### Style
```text
light bouncy korean indie pop with a j-pop melody, two clean rhythm guitars strumming bright chords, sweet warm analog synth lead line answering the vocal, walking melodic bass, loose live drums with a skipping hi-hat, low gentle male vocal sung casually, a little sloppy and warm, garage band sound, short and unhurried, 132 BPM
```

### Lyrics
```text
[Intro - synth lead line over strummed guitars]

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

[Synth solo - short, lazy]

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

[Outro - synth melody fades over guitars]
```

---

## 09. 대교
3:30 / 105 BPM. 연주곡. 기타 벽 위로 신스 멜로디가 올라간다. 앨범의 가장 큰 소리.

### Style
```text
instrumental korean indie rock that builds from quiet to huge, clean guitar arpeggio intro, steady mid-tempo drums growing into crashing cymbals, distorted rhythm guitars forming a wall, soaring analog synth lead carrying the main melody on top, bass climbing underneath, big and emotional but not harsh, ends on ringing guitar feedback and a held synth note, 105 BPM
```

### Lyrics
```text
[Instrumental]
[Intro - clean guitar arpeggio]
[Build - guitars stack, synth melody enters]
[Peak - wall of guitars, synth lead on top]
[Decay - feedback fades]
```

---

## 10. High Flight
가사 없는 가벼운 엔딩곡. 영화 끝 크레딧처럼. 옛날 영화·TV 음성 클립을 멀리서 들리게 깔아도 된다 (퍼블릭 도메인이나 허가받은 것만). 실제 클립은 직접 넣고, Suno에는 자리만 만든다.

### Style
```text
instrumental closing song like old movie end credits, light and a little witty, acoustic and clean electric rhythm guitars, warm soft synth melody, brushed drums, warm bass, a little tape wobble, gaps where faint muffled voices from an old film or tv broadcast can sit, ends with distant old tv sound and a long test-tone beep
```

### Lyrics
```text
[Instrumental]
[Main theme]
[Break - space for old film voice clip]
[Theme repeats softer]
[Music thins out]
[Distant old TV sound]
[Test tone beep]
[End]
```
