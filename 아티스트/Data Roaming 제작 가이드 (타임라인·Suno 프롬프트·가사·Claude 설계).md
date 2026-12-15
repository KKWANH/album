# 『Data Roaming』 제작 가이드 (타임라인·Suno 프롬프트·가사·Claude 설계)
작성: 2026-12-10 Devin (외부 리뷰어) | 확정본

이 문서는 『Data Roaming』 9곡 전 트랙의 **타임라인별 사운드 전개**, **Suno 프롬프트(스케치용)**, **완성 가사**, **Claude용 REAPER 트랙 설계**를 총망라한 마스터 문서다.

---

## 01. Data Roaming (Intro)
- **장소**: 이미 걷는 중 | **장르**: 로파이 앰비언트 → 인디트로니카 (105 BPM, C Major / A minor)
- **러닝타임**: 약 1분 30초 | **가사**: 없음 (혼잣말 한 줄)

### 타임라인
- `0:00~0:08`: [Ambience & Action] 이어폰 플러그 꽂는 소리(딸깍). 돌길 발소리 리듬(1/4박자) 루프 시작.
- `0:08~0:30`: [First Motif Intro] 건조한 아날로그 패드 위에 리듬 기타와 신스가 **첫 모티프(8마디 멜로디)**를 연주. (B3 폭발 회귀 재료)
- `0:30~1:15`: [Groove In] 808 림샷과 타이트한 하이햇, 따뜻한 서브베이스 진입.
- `1:15~1:30`: [Transition] 로우패스 필터로 먹먹해지며 02번 골목(고물)으로 연결.

### Suno Prompt
```text
Style: lo-fi indietronica, minimal electronic pulse, ambient tape warmth, analog synth motif, walking footsteps rhythm, melodic, atmospheric, no vocals, instrumental intro, 105 BPM

[Intro - Field Recording, Earphone Plug Click, Footsteps Loop]
[Theme - Warm Analog Synth Lead, Clean Electric Guitar Motif]
[Groove - Minimal Electronic Beat, Sub Bassline]
[Outro - Lowpass Filter Fade, Seamless Transition]
```

### Claude용 REAPER 트랙 구성
1. `FX_Foley`: 이어폰 잭 클릭 + 돌길 발소리 (Low cut 100Hz, High cut 5kHz)
2. `Synth_Lead`: 첫 모티프 (Vital Junost 패치, 딜레이 3/16)
3. `Gtr_Rhythm`: 클린 톤 (스프링 리버브 + 아날로그 코러스)
4. `Bass_Sub`: 부드러운 사인파 서브베이스
5. `Beat_LoFi`: 808 림샷 + 클로즈드 하이햇

---

## 02. 고물 (Antique)
- **장소**: 어두운 골목길 | **장르**: 몽환적 베드룸 슈게이즈 (98 BPM, 원키 E 중심)
- **러닝타임**: 약 3분 30초 | **가사**: 보통

### 타임라인
- `0:00~0:20`: [Intro] 335 기타 아르페지오 (특이한 텐션 코드: Emaj7 - G#m/D# - C#m9 - Aadd9). 스프링 리버브.
- `0:20~0:55`: [Verse 1] 어쿠스틱 브러시 드럼과 P-Bass 진입. 보컬 한 옥타브 낮게 읊조림.
- `0:55~1:30`: [Verse 2] 신스 스트링이 얇게 깔리며 골목의 버려진 사물 묘사.
- `1:30~2:15`: [Chorus] 코러스 기타가 두터워지며 슈게이즈 기운 형성. 보컬 더블링.
- `2:15~2:50`: [Bridge] 변칙적 코드 전개와 적당한 불협화음의 긴장.
- `2:50~3:30`: [Outro] 기타 피드백 노이즈가 살짝 감돌며 페이드아웃.

### Suno Prompt & 가사
```text
Style: bedroom shoegaze, slowcore, dreamy indie rock, melancholic warm clean guitar, deep male low octave vocals, unique chord progression, subtle dissonance, nostalgic tape, 98 BPM

[Intro - Clean 335 Electric Guitar Arpeggio, Subtle Spring Reverb]

[Verse 1 - Low Muffled Male Vocals, Brush Drums]
비에 젖은 합판 모서리
테이프로 감아둔 서랍장
누가 쓰다 버렸을까
여기 서서 몇 날 며칠째

[Verse 2]
가로등은 깜빡거리고
페인트 벗겨진 철제 의자
주인 없는 골목길에
나란히 벽에 기대어

[Chorus - Warm Shoegaze Guitars, Doubled Low Vocals]
녹이 슨 나사 하나
덜컹거리는 다리
아직 쓸 만한데
아무도 안 가져가네

[Bridge - Dissonant Guitar Chords, Floating Synth]
먼지 쌓인 유리판 위로
빗방울만 굴러가고

[Outro - Fading Guitar Feedback, Slow Brush Drums]
```

### Claude용 REAPER 트랙 구성
1. `Gtr_335Main`: 335 아르페지오 (앰프 클린 + 코러스 + 스프링 리버브)
2. `Gtr_Atmosphere`: 불협화음 텐션 코드 배킹
3. `Drums_Brush`: SSD5 어쿠스틱 브러시 킷
4. `Bass_Vintage`: P-Bass 핑거 톤 (로우엔드 단단하게)
5. `Vocal_Lead`: 저음 옥타브 (슬랩백 딜레이, 컴프레서 3:1)

---

## 03. 광장 (The Square)
- **장소**: 큰길 / 광장 | **장르**: 쿨 누재즈 / 애시드 재즈 그루브 (118 BPM, F minor)
- **러닝타임**: 약 3분 | **가사**: 절제 (40단어 이하)

### 타임라인
- `0:00~0:15`: [Intro] 탄력 있는 펑크 드럼 비트 + 옥타브 베이스라인 그루브.
- `0:15~0:30`: [Hook X Theme] 브라스/신스 리프(훅 X) 등장. (B3 폭발 회귀 재료)
- `0:30~1:10`: [Verse 1] 리드미컬하게 건조한 관찰을 읊조리는 보컬.
- `1:10~1:40`: [Chorus] 훅 X 테마와 보컬이 맞물리며 그루브 폭발.
- `1:40~2:20`: [Verse 2] 광장을 스쳐 지나가는 사람들.
- `2:20~2:50`: [Chorus] 신스 솔로와 브라스의 교차.
- `2:50~3:05`: [Outro] 베이스 리프와 하이햇만 남고 스르륵 페이드.

### Suno Prompt & 가사
```text
Style: acid jazz, nu-jazz, cool funk groove, tight energetic bassline, catchy brass synth hook, nonchalant male vocals, urban midnight atmosphere, driving drums, 118 BPM

[Intro - Tight Funk Drum Beat, Octave Bassline Groove]
[Instrumental Hook - Catchy Brass Synth Riff]

[Verse 1 - Nonchalant Rhythmic Male Vocals]
신호등이 세 번 바뀌고
트램 바퀴는 쇠를 긁네
다들 어디로 뛰어가는지
외투 깃을 바짝 올리고

[Chorus - Driving Acid Jazz Groove, Vocal Double]
광장 한가운데 서서
가방끈만 고쳐 맨다
불빛은 번쩍거리는데
발걸음은 반대로 가네

[Instrumental Break - Synth & Brass Riff]

[Verse 2]
시계탑은 열두 시 반
흩어지는 그림자들
물어보는 사람도 없고
바쁜 척 길을 건너네

[Chorus]
광장 한가운데 서서
가방끈만 고쳐 맨다
불빛은 번쩍거리는데
발걸음은 반대로 가네

[Outro - Fading Bassline, Hi-hat Ticks]
```

### Claude용 REAPER 트랙 구성
1. `Drums_Funk`: 킥, 어쿠스틱 스네어 림샷, 16비트 고스트 하이햇
2. `Bass_Funk`: Ample Bass 슬랩/옥타브 워킹
3. `Keys_Rhodes`: Wurlitzer/Rhodes 컴핑 (팬 오토메이션)
4. `Synth_HookX`: 브라스 에뮬레이션 신스 리프 (사이드체인 컴프)
5. `Gtr_Chank`: 훵키 일렉기타 뮤트 쨉쨉이

---

## 04. Späti
- **장소**: 유흥가 / 클럽 골목 | **장르**: 크라우트록(모토릭) + 테크노 텍스처 (130 BPM, D minor)
- **러닝타임**: 약 2분 40초 | **가사**: 없음 (eSpeak 나레이션 조각만)

### 타임라인
- `0:00~0:20`: [Motorik Pulse] 멈추지 않는 8비트 드라이브 킥과 모토릭 하이햇. D단조 신스 펄스.
- `0:20~0:50`: [Neon Flash] eSpeak 음성 ("Open late", "Geöffnet", "Bar") 16비트 게이트/핑퐁 딜레이 점멸.
- `0:50~1:30`: [Club Wall Bleed] 클럽 벽 너머의 묵직한 서브 킥이 먹먹하게 커짐.
- `1:30~2:10`: [Nightmare Peak] 사이렌 같은 신스 노이즈, "No photos", "Eingang", "Späti" 교차.
- `2:10~2:40`: [Escape] 클럽을 벗어나며 모토릭 걸음걸이 비트만 남고 정돈.

### Suno Prompt
```text
Style: krautrock, motorik beat, driving electronic synth pulse, dark nightlife techno texture, sub bass kick bleed, distorted voice fragments, hypnotic, tense, instrumental, 130 BPM

[Intro - 8-beat Motorik Drums, Hypnotic Synth Bass Pulse]
[Build - Strobe Gate Synth FX, Voice Echoes: "Open Late", "Geöffnet"]
[Section - Heavy Muffled Club Sub-Bass Bleed, Gritty Neon Arp]
[Peak - Glitch Synth Swells, Panning Voices: "No Photos", "Eingang", "Späti"]
[Outro - Fading Club Noise, Steady Footstep Motorik Beat]
```

### Claude용 REAPER 트랙 구성
1. `Drums_Motorik`: 직선적 8비트 크라우트록 드럼
2. `Bass_ClubBleed`: 120Hz 로우패스 걸린 묵직한 서브 킥
3. `Synth_Pulse`: 모노 아날로그 신스 아르페지오 (Surge XT)
4. `FX_SpatiVoice`: `_an/espeak 시험 2026-12-10/wav/` 오디오 클립 배치
5. `Gtr_Drone`: E-Bow 지속음 피드백 드론

---

## 05. Terrasse
- **장소**: 술집 바깥 테이블 (A면 끝) | **장르**: 슬로우 네오소울 / 드림팝 발라드 (76 BPM, Eb Major)
- **러닝타임**: 약 3분 20초 | **가사**: 보통

### 타임라인
- `0:00~0:25`: [Intro] 느린 템포(76 BPM)의 나른한 Rhodes 건반 코드.
- `0:25~1:15`: [Verse 1] 느린 림샷 드럼과 베이스. 야외 테이블 묘사.
- `1:15~2:05`: [Verse 2] 미지근한 맥주잔, 유리창 너머 실내와의 완벽한 단절.
- `2:05~2:45`: [Chorus] 드림팝 공간계가 확장되며 감정이 은은하게 차오름.
- `2:45~3:20`: [Outro] Rhodes 아르페지오 페이드아웃 후 카세트 데크 '딸깍' 정지음.

### Suno Prompt & 가사
```text
Style: slow neo-soul, atmospheric dreampop ballad, warm rhodes piano, mellow clean guitar, late night outdoor cafe, melancholic soft male vocals, plate reverb, vinyl hiss, 76 BPM

[Intro - Mellow Rhodes Chords, Subtle Vinyl Crackle]

[Verse 1 - Intimate Soft Low Vocals, Slow Rimshot Beat]
철제 의자 끄는 소리
노란 가로등 불빛 아래
주문한 건 벌써 식었고
잔 밑에 물방울만 맺히네

[Verse 2]
유리창 너머 저 안에는
웃고 떠드는 사람들
벽 하나를 사이에 두고
바람만 테이블을 스치네

[Chorus - Atmospheric Dreampop Swell, Gentle Guitars]
아무도 묻지 않고
아무도 쳐다보지 않는
가장 좋은 자리에 앉아
혼자 밤을 비워내네

[Outro - Rhodes Solo, Cassette Tape Stop Click]
```

### Claude용 REAPER 트랙 구성
1. `Keys_Rhodes`: 트레몰로 + 코러스 걸린 Rhodes
2. `Gtr_Clean`: 소프트 픽킹, 플레이트 리버브
3. `Drums_Slow`: 어쿠스틱 림샷, 브러시 스네어
4. `Bass_Upright`: 부드러운 업라이트/더블베이스 질감
5. `Vocal_Intimate`: 근접 마이킹, 따뜻한 튜브 새추레이션

---

## 06. 시끄러운데 (Crowded)
- **장소**: 번화가 인파 속 (Side B 시작) | **장르**: 인디록 / 드림팝 (112 BPM, G Major)
- **러닝타임**: 약 3분 10초 | **가사**: 보통

### 타임라인
- `0:00~0:20`: [Intro] 인디록 리듬 기타 스트럼 + 드럼 그루브 (112 BPM).
- `0:20~0:55`: [Verse 1] 북적거리는 밤거리. 보컬은 무심하게 진행.
- `0:55~1:35`: [Chorus 1] 밴드가 점차 커지며 핵심 문장 등장.
- `1:35~2:10`: [Verse 2] 쏟아지는 대화와 언어들 속의 먹먹함.
- `2:10~2:50`: [Chorus 2 & Build] 퍼즈 기타가 배킹으로 깔리며 사운드 볼륨 극대화.
- `2:50~3:10`: [Outro] 절정에서 쾅 멈추고 긴 기타 리버브 잔향만 남음.

### Suno Prompt & 가사
```text
Style: indie rock, dreampop, building shoegaze guitars, dynamic emotional contrast, steady midtempo drums, nonchalant yet aching male vocals, wall of sound, 112 BPM

[Intro - Chunky Indie Guitar Riff, Steady Midtempo Drums]

[Verse 1 - Calm Low Male Vocals]
어깨를 스치는 외투들
다 다른 말로 떠드는데
웃음소리는 겹쳐지고
골목 끝까지 가득 차 있네

[Chorus - Guitars Swell into Dreampop Wall]
이렇게 시끄러운데
하나도 안 울려
귀를 막지 않아도
아무 소리도 안 들려

[Verse 2]
가게 문이 열릴 때마다
쏟아지는 노래 소리
다들 흥얼거리는데
나만 입을 다문 채로

[Chorus - Bigger Fuzz Guitars, Doubled Vocals]
이렇게 시끄러운데
하나도 안 울려
귀를 막지 않아도
아무 소리도 안 들려

[Outro - Heavy Guitar Reverb Decay, Sudden Cut]
```

### Claude용 REAPER 트랙 구성
1. `Gtr_Rhythm`: 텔레캐스터 오버드라이브 코드 스트럼
2. `Gtr_ShoegazeWall`: 코러스 2에서 폭발하는 트윈 퍼즈 기타
3. `Drums_Rock`: 단단한 어쿠스틱 록 킷
4. `Bass_Drive`: 튜브 드라이브 걸린 베이스
5. `Vocal_Main`: 지르지 않고 밴드 안에 묻히는 믹스

---

## 07. 운하 (Canal)
- **장소**: 강가 / 운하 산책로 | **장르**: 다크 앰비언트 / 일렉트로닉 드론 (자유 박, C 중심)
- **러닝타임**: 약 2분 | **가사**: 없음 (무가사)

### 타임라인
- `0:00~0:30`: [Water & Distant Echo] 운하 돌벽에 부딪히는 물소리, 멀리 들리는 트램 소음.
- `0:30~1:15`: [Dark Drone Emerges] 묵직한 서브 신스 드론(C1~G1)이 서서히 볼륨을 올림.
- `1:15~1:50`: [Tension Rise] 필터 컷오프가 열리며 신스 하모닉스가 날카로워짐 (08번 폭발 예고).
- `1:50~2:05`: [Bridge Transition] 심장 박동 펄스가 빨라지다가 08번으로 직결 폭발.

### Suno Prompt
```text
Style: dark ambient, modular synth drone, water foley, deep sub bass swell, tense cinematic buildup, atmospheric transition, no beats, instrumental, seamless, dark night canal

[Intro - Gentle Canal Water Splashing, Cold Night Foley]
[Movement - Low Analog Synth Drone Swell, Filtering Up]
[Climax Build - Resonant Harmonic Sine Waves, Ominous Pulse]
[Transition - Rising Noise Sweep, Seamless Cut to Next Track]
```

### Claude용 REAPER 트랙 구성
1. `FX_Water`: 운하 물소리 현장음
2. `Synth_SubDrone`: Moog 톱니파 + 필터 컷오프 오토메이션
3. `Synth_Texture`: 쉬머 리버브 걸린 유리질 패드
4. `FX_Riser`: 화이트 노이즈 스위프

---

## 08. 다리 위 (Over the Bridge)
- **장소**: 강을 건너는 높은 다리 위 (앨범의 최정점) | **장르**: 슈게이즈 / 포스트록 폭발 (105 BPM, C Major ↔ A minor)
- **러닝타임**: 약 4분 | **가사**: **완전 무가사 (인스트루먼트)**

### 타임라인
- `0:00~0:40`: [Explosion] 07번의 긴장이 터지며 전 트랙 최대 볼륨 폭발. 거대한 드럼 + 3중 퍼즈 기타 벽.
- `0:40~1:40`: [Return of A1 Motif] **A1 첫 모티프가 거대한 신스 아르페지오와 리드 기타로 장엄하게 회귀.**
- `1:40~2:30`: [Return of A3 Hook X] **A3(광장)의 훅 X가 느리고 무거운 헤비 슈게이즈 리프로 변형되어 강타.**
- `2:30~3:30`: [Peak Cataclysm] 신스의 고주파 공진과 기타 피드백이 비명처럼 상승. 소리의 거대한 질량.
- `3:30~4:00`: [Exhaustion] 폭풍 소음이 썰물처럼 빠져나가며 피드백만 남고 09번으로 디졸브.

### Suno Prompt
```text
Style: epic shoegaze, post-rock crescendo, monumental wall of sound, roaring fuzz guitars, screaming analog synths, heavy emotional drums, triumphant yet tragic, no vocals, instrumental masterpiece, 105 BPM

[Massive Explosion - Huge Fuzz Guitar Wall, Crashing Drums]
[Theme 1 - Monumental Synths Playing A1 Motif in Full Glory]
[Theme 2 - Heavy Slowed-Down Transformation of A3 Hook Riff]
[Peak - Screaming Feedback, Cascading Cymbals, Cosmic Overdrive]
[Fall - Distant Reverb Tail, Dying Guitar Drone]
```

### Claude용 REAPER 트랙 구성
1. `Gtr_FuzzWall_L/R`: 빅머프 계열 퍼즈 기타 더블링
2. `Gtr_LeadFeedback`: 상승하는 피드백 리드 기타
3. `Synth_MassiveLead`: A1 모티프를 연주하는 슈퍼쏘우 리드
4. `Synth_Arp`: 16비트 아르페지에이터 신스
5. `Drums_Heavy`: 거대한 룸마이크 리버브 걸린 존 본햄 스타일 드럼

---

## 09. 첫차 (First Tram)
- **장소**: 안개 낀 푸르스름한 새벽 5시 | **장르**: 어쿠스틱 드림팝 / 챔버 팝 (82 BPM, C Major)
- **러닝타임**: 약 3분 | **가사**: 보통

### 타임라인
- `0:00~0:20`: [Aftermath] 08번 소음이 걷히고, 맑은 어쿠스틱 기타 스트럼과 업라이트 피아노.
- `0:20~1:05`: [Verse 1] 새벽 5시의 푸른 공기. 툭툭 던지는 보컬.
- `1:05~1:50`: [Verse 2] 4% 남은 배터리, 짙은 안개, 문 여는 카페.
- `1:50~2:30`: [Chorus / Outro] 자조적인 미소와 함께 마무리.
- `2:30~2:45`: [Action] **이어폰을 귀에서 툭 빼는 소리.**
- `2:45~3:00`: [Real City Ambience] 음악이 멈추고 도시의 새벽 현장음(첫 트램 소리)만 5초간 홀로 울리다 정적으로 앨범 끝.

### Suno Prompt & 가사
```text
Style: intimate acoustic dreampop, chamber pop, gentle acoustic guitar, upright piano, witty melancholy male vocals, dawn atmosphere, realistic field recording, 82 BPM

[Intro - Gentle Acoustic Guitar Strum, Warm Upright Piano]

[Verse 1 - Witty Calm Male Vocals]
하늘이 푸르스름하게 밝아오고
가로등은 하나씩 꺼지네
배터리는 겨우 사 퍼센트
화면엔 알림 하나 없네

[Verse 2]
안개 낀 길모퉁이를 도니
첫 트램이 덜컹거리며 오고
갈 곳은 여전히 없지만
따뜻한 커피나 한 잔 사야지

[Chorus / Outro - Soft Strings, Peaceful Acceptance]
데이터 로밍은 켜져 있고
여전히 낯선 도시지만
걸을 만큼 걸었으니
이제 슬슬 들어가 볼까

[Action - Earphone Unplug Click, Music Stops]
[Field Recording - Morning Tram Rail Sound in Mist, Silence]
```

### Claude용 REAPER 트랙 구성
1. `Gtr_Acoustic`: 마틴 스타일 어쿠스틱 기타 스트럼
2. `Keys_UprightPiano`: 펠트 업라이트 피아노 (페달 소리 포함)
3. `Vocal_Soft`: 속삭이지 않고 편안하게 읊조리는 톤
4. `FX_EarphoneUnplug`: 이어폰 뽑는 Foley
5. `FX_MorningCity`: 새벽 첫 트램 지나가는 현장음
EOF
