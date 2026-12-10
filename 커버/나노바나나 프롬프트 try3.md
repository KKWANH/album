# 나노바나나 프롬프트 try3 (라운드 3, 9개)
작성: 2026-12-10 Devin (외부 리뷰어) | 근거: `커버/try2 평가.md` | 결과 저장: `커버/try3/번호.jpg`

## 쓰는 법
- 코드 블록 하나를 통째로 복사해 붙여 넣는다. 한 번호당 3~4장
- A는 두 가지(A1 흐린 날 전선, A2 해 진 뒤)를 둘 다 뽑아 비교한다
- 3번 분실물은 새로 뽑지 않는다. `커버/try1/3.jpg`를 그대로 후보로 쓴다
- 이 라운드에서 9개 → 6개로 줄인다

## 한눈에
| # | 이름 | 이번에 바꾼 것 |
|---|---|---|
| A1 | 1비트 하늘: 흐린 날 전선 | 청춘 느낌을 빼려고 낮게 깔린 회색 구름 + 전선, 흑연 잉크 |
| A2 | 1비트 하늘: 해 진 뒤 | 가로등 주황이 아래에서 비친 저녁 구름, 갈색 잉크 |
| J | 지문이 된 같은 길 | 선을 손그림 대신 GPS 데이터처럼 (점과 꺾인 선) |
| B | 1비트 손바닥 | 유리창에 누른 손을 반대편에서 찍은 느낌 (직접 찍을 수 있게) |
| L | 열화상 빈 의자 | CG 광택을 빼고 실제 열화상 카메라 화면처럼 |
| 10 | 하드 컷 스펙트로그램 | try1 구성 유지 + 실제 인쇄 종이 질감 |
| 15 | 텍스처 없음 | 어지럽고 어두운 방, 트리 하나만 체크무늬 |
| 3 | 분실물 | try1 이미지 그대로 (뽑지 않음) |
| K | 끝까지 망가진 내 방 | 깨짐을 계단식 5단으로 정확히 설계 |
| I | 한 칸 틀린 그라디언트 | 띠를 가늘고 많게, 틀린 칸은 더 조용하게 |

---

### A1. 1비트 하늘: 흐린 날 전선
```
Square 1:1 album cover. No text, no logo.
A heavy overcast sky, low and flat, thick grey cloud cover with no blue at all, a few darker rain-heavy cloud masses. Three sagging overhead power lines cross the whole frame diagonally from upper left to lower right, with one small utility-pole insulator visible at the left edge. Mood: dim, uneasy, a weekday afternoon that never got bright.
The entire image is coarse 1-bit dithering in only two colours: graphite ink (#2A2C30) on a dull grey-white paper (#E4E1DA). Large visible dots like a cheap risograph print, slight paper grain.
Across the lower third runs one thin perfectly horizontal band (about 4% of the image height) where the dithering failed: inside it only, the same overcast sky and wires appear as a real, smooth, full-colour photograph (cold grey, slightly greenish), lining up exactly with the dithered image.
Avoid: blue sky, sunlight, sun rays, birds, cumulus clouds, text, glitch effects.
```

### A2. 1비트 하늘: 해 진 뒤
```
Square 1:1 album cover. No text, no logo.
The sky about twenty minutes after sunset over a dense residential area: low, lumpy clouds lit from below by orange sodium street lights, darker toward the top. At the very bottom edge, the faint silhouette of rooftops and one apartment-block water tank. Mood: dim, a little suspicious, the hour when people go home alone.
The entire image is coarse 1-bit dithering in only two colours: dark brown ink (#2B211C) on aged cream paper (#EADFC8). Large visible dots like a risograph print, slight paper grain.
Across the lower third runs one thin perfectly horizontal band (about 4% of the image height) where the dithering failed: inside it only, the same sky appears as a real, smooth, full-colour photograph — dirty orange and violet — lining up exactly with the dithered image.
Avoid: sunset postcard colours outside the band, sun disc, stars, moon, text, glitch effects.
```

### J. 지문이 된 같은 길
```
Square 1:1 album cover. No text, no labels.
A very faint, almost blank pale map (#ECE8DF) with all names removed. On top, dozens of real-looking GPS tracks of the same daily commute: each track is a thin dark green polyline (#2F4A3E) with slightly jagged straight segments and tiny recorded points at the corners, the typical look of GPS data, not hand drawing. Each day's track is very slightly rotated and scaled, and together they form the concentric whorl pattern of a human fingerprint, centred slightly above the middle and filling about 70% of the square. Lines darken where they overlap. One single thin orange polyline (#D9822B) breaks out of the whorl and runs off the lower-left edge.
High-key, minimal, technical printout feel.
Avoid: text, labels, pins, icons, compass, scale bar, smooth hand-drawn curves, a literal fingerprint scan.
```

### B. 1비트 손바닥
```
Square 1:1 album cover. No text.
A human hand pressed flat against a window pane, photographed from the other side of the glass in a dark room: the palm and fingertips flatten and whiten where they touch the glass, faint fog from breath and body heat around the fingers, a few smudges and dust specks on the glass, the background behind the hand falling into darkness. The hand fills about 65% of the square, slightly left of centre, fingers slightly spread.
The entire image is converted to coarse 1-bit dithering in only two colours: deep navy (#22305A) and warm cream (#F1EAD8). Large visible dots like a risograph print.
Avoid: any other colour, jewellery, a perfectly clean hand, scanner bed, text.
```

### L. 열화상 빈 의자
```
Square 1:1 album cover. No text, no numbers, no UI, no temperature scale, no crosshair.
A genuine-looking thermal camera image (low resolution, slightly soft, typical iron/ironbow false-colour palette) of a plain wooden chair in a small cold room. The walls, floor and chair frame are cold: deep purple to dark blue, flat and grainy, no glossy reflections. The empty seat and the backrest still hold the body heat of someone who has just stood up: a soft, blurred, body-shaped glow in red, orange and pale yellow, brightest where the thighs and lower back were. Two faint warm footprints on the floor in front, already fading into blue.
Chair centred slightly low, eye-level, lots of cold space above. Slight sensor noise.
Avoid: photorealistic wood texture, glossy CG lighting, people, interface elements, text.
```

### 10. 하드 컷 스펙트로그램
```
Square 1:1 album cover. No text, no axes, no labels.
A flat, straight-on scan of a large printed audio spectrogram on thick uncoated art paper. The left 62% is a dense, full wall of sound across all frequencies in warm off-white to grey ink (#E9E2D3 to #B8AFA0), with fine horizontal harmonic lines. At exactly 62% from the left the whole wall stops on one perfectly vertical edge. To the right, almost empty paper (#F5F2EC) with only a few thin grey horizontal traces near the bottom (#8F8A80), fading out. Logarithmic frequency axis, so low frequencies take more height.
Visible paper fibres, slight ink spread at the edges of the wall, very subtle uneven ink density like a real print.
Avoid: rainbow or heat-map colours, grids, numbers, axes, frames, gallery walls, text.
```

### 15. 텍스처 없음
```
Square 1:1 album cover. No text.
A cluttered, dim small Korean studio apartment at night, lit only by a desk lamp off-frame and the cold glow of a laptop screen: piles of clothes on a chair, cables, cups, a drying rack, an unmade bed, everything in murky warm-brown and grey shadows (#3A332C, #5A5048), slightly underexposed, hard to read. In the corner stands a small artificial Christmas tree whose texture failed to load: the whole tree is the flat, evenly lit magenta-and-black checkerboard (#FF00DC / #000000) that 3D software shows for a missing texture. It ignores the room's lighting completely — no shadows, no lamp colour on it — so it looks pasted in afterwards. It is the only clear, bright thing in the image.
Eye-level, handheld snapshot feel, tree at the right third.
Avoid: people, presents, snow, text, error messages, clean tidy room, cartoon style.
```

### K. 끝까지 망가진 내 방
```
Square 1:1 album cover. No text.
A plain small Korean studio-apartment bedroom in soft overcast window light: unmade bed, a desk with a closed laptop, a guitar against the wall, grey-white walls.
The image is divided into five horizontal bands of equal height, each destroyed by JPEG compression more than the one above, in clear steps:
band 1 (top): perfectly clean photograph;
band 2: fine 8-pixel compression blocks, slight colour smearing;
band 3: 16-pixel blocks, details gone, moss green and dusty magenta fringes;
band 4: 64-pixel blocks, objects only readable as colour masses;
band 5 (bottom): four huge flat colour blocks only.
The bands follow the same scene continuously, so the bed and guitar run through several stages of destruction. Fully committed, precise, like a scientific chart of decay.
Avoid: pixel-art style, RGB split, VHS lines, random glitch, text, logos, people.
```

### I. 한 칸 틀린 그라디언트
```
Square 1:1 album cover. No text.
A vertical gradient made of exactly 32 thin flat horizontal bands of equal height, stepping evenly from signal green (#3DFF8A) at the top to neutral grey (#8E8E8E) at the bottom, with crisp edges. The steps are perfectly regular except one: the 23rd band from the top is very slightly too green — only a little out of order, so it is noticed on the second look, not the first.
Pure flat colour, no texture, no noise.
Avoid: smooth gradients, noise, grain, objects, text, glow, borders, an obviously wrong bright band.
```
