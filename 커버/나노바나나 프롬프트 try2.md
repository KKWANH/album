# 나노바나나 프롬프트 try2 (12개)
작성: 2026-12-10 Devin (외부 리뷰어) | 근거: `커버/try1 평가.md` | 결과 저장: `커버/try2/번호.jpg`

## 쓰는 법
- 코드 블록 하나를 통째로 복사해 붙여 넣는다. 한 번호당 3~4장 뽑는다
- 글자가 생기면 "Remove all text" 한 줄로 다시 요청한다
- 결과를 `커버/try2/`에 번호로 저장하고 점수를 주면 다음 판을 만든다
- 이번 판의 공통 규칙: 모든 후보에 **진짜와 기계 처리가 부딪히는 지점**이 하나씩 있다 (아래 각 후보의 "부딪히는 곳")

## 한눈에
| # | 이름 | 뿌리 (try1 점수) | 부딪히는 곳 | 실제로 만들 때 |
|---|---|---|---|---|
| A | 1비트 하늘의 틈 | 14 (9.3) | 점으로 된 하늘에 진짜 하늘이 비치는 가로 틈 하나 | 직접 찍은 하늘 + 디더링 |
| B | 1비트 손바닥 | 14 (9.3) | 스캐너 유리에 눌린 손, 지문·땀 자국이 두 색 점으로만 | 평판 스캐너 + 디더링 |
| C | 정렬 실패 평균 (1비트) | 12 + 14 | 셀카 100장이 정렬에 실패해 눈이 여러 개 겹친 유령 얼굴을 점으로 | 내 셀카 + 평균 + 디더링 |
| D | 잘린 직물 스펙트로그램 | 10 (8.5) | 짜 놓은 소리의 벽이 하드 컷 자리에서 가위로 잘려 실이 늘어짐 | 자수·직조 또는 출력물을 잘라 실 붙이기 |
| E | 갤러리의 스펙트로그램 | 10 (8.5) | 빈 흰 갤러리 벽에 거대한 출력물, 사람 없음 | 대형 출력 → 흰 벽에 걸고 촬영 |
| F | 텍스처 없는 사람 | 15 (8.5) | 진짜 방에 서 있는 사람의 몸과 옷이 체크무늬, 손만 진짜 피부 | 체크무늬 원단 옷 |
| G | 고물만 진짜 | 15 (8.5) | 방 전체가 텍스처 없는 회색 3D 점토, 낡은 카세트 하나만 사진처럼 진짜 | 3D 또는 합성 |
| H | 부품 정리함의 분실물 | 3 (8) | 장갑·신발·이름표가 나사 칸막이 정리함에 부품처럼 분류 | 공구 정리함 + 펠트 |
| I | 한 칸 틀린 그라디언트 | 11 (7.5) | 완벽한 계단 하나만 순서가 틀림 | 직접 그림 |
| J | 지문이 된 같은 길 | 13 (7.5) | 한 달 출퇴근 경로가 겹쳐 지문 모양 | 위치 기록 + 그림 |
| K | 끝까지 망가진 내 방 | 9 (6) | 내 방 사진이 아래로 갈수록 무너져 맨 아래는 색 덩어리 4개 | 내 방 사진 + 반복 저장 |
| L | 열화상 빈 의자 | 새로 | 차가운 방, 방금 누가 앉았다 간 의자에 몸 모양 열 | 열화상 카메라 (대여·폰 모듈) |

**토론자 예상 (제안)**: 정규 커버 후보 A·D·F, 시리즈로 묶기 A·B·C (같은 남색·미색 1비트), 싱글용 G·I·L.

---

### A. 1비트 하늘의 틈
```
Square 1:1 album cover. No text, no logo, no border.
A cloudy sky with no horizon, rendered entirely in coarse 1-bit dithering using only two colours: deep navy (#22305A) and warm cream (#F1EAD8). The dots are large and clearly visible, like a risograph or newspaper print; the brightest cloud mass sits near the upper-right third.
Across the lower third runs one thin, perfectly horizontal band (about 4% of the image height) where the dithering has failed: inside this band only, the same sky appears as a real, smooth, full-colour photograph — soft blue-grey with real cloud detail — as if seen through a crack in the print. The clouds line up exactly across the edges of the band.
Calm, mid-key, printed-paper texture.
Avoid: any third colour outside the band, glitch effects, RGB split, text, birds, planes, sun disc.
```

### B. 1비트 손바닥
```
Square 1:1 album cover. No text.
A flatbed scan of a human hand pressed flat against scanner glass, palm facing the viewer, fingers slightly spread, filling about 70% of the square, slightly off-centre to the left. Where the skin touches the glass it is flattened and pale; fingerprints, palm lines, a faint smear of sweat and a little dust on the glass are visible. The background beyond the glass falls into deep darkness with the scanner's light gradient.
The entire image is converted to coarse 1-bit dithering in only two colours: deep navy (#22305A) and warm cream (#F1EAD8). Large visible dots, like a risograph print.
Avoid: any other colour, a perfect clean hand, jewellery, text, scanner UI.
```

### C. 정렬 실패 평균 (1비트)
```
Square 1:1 album cover. No text.
A ghostly "average face" made from one hundred selfies of the same young man that were NOT aligned: the faces drift slightly in position, angle and scale, so the result shows many overlapping semi-transparent eyes, noses and mouths in a soft cloud, with three or four sets of eyes visible and the outline of the head dissolving into fog. It should read as one person and many people at the same time — unsettling but quiet, not horror.
The whole image is rendered in coarse 1-bit dithering with only two colours: deep navy (#22305A) and warm cream (#F1EAD8). Centered, face filling about 60% of the square.
Avoid: a clean single sharp face, beauty retouching, horror makeup, extra limbs, text, any third colour.
```

### D. 잘린 직물 스펙트로그램
```
Square 1:1 album cover. No text, no labels.
A photograph of a large hand-woven or embroidered textile hanging flat on a white wall, seen straight on. The textile depicts an audio spectrogram woven in threads: on the left 62% a dense wall of sound in off-white, beige and warm grey threads (#E9E2D3 to #B8AFA0), with horizontal harmonic lines visible as thread rows. At 62% from the left, the textile has been cut straight down with scissors: loose threads hang down and curl from the cut edge. To the right of the cut there is only the bare white wall, with a few long single grey threads (#8F8A80) still stretching across near the bottom, like a fading note.
Soft, even gallery daylight, faint shadow of the fabric on the wall, visible weave texture.
Avoid: rainbow colours, numbers, axes, text, frames, people.
```

### E. 갤러리의 스펙트로그램
```
Square 1:1 album cover. No text.
An installation photograph in an empty contemporary art gallery: white walls, pale grey polished concrete floor, soft diffused skylight. On the far wall hangs one enormous print, about 3 metres wide, of an audio spectrogram in warm off-white and grey tones: a dense wall of sound that stops abruptly on a single vertical line, with almost empty paper to the right. A single low wooden bench in front of it, empty. No people anywhere. One-point perspective, camera at standing eye level, the print slightly above centre.
Quiet, bright, museum-like.
Avoid: people, visitors, labels, wall text, frames with glass reflections, rainbow colours.
```

### F. 텍스처 없는 사람
```
Square 1:1 album cover. No text.
A photorealistic, softly lit, quiet living room in warm beige (#D8C7AE), morning light from a window on the left. A person stands still in the middle of the room, facing the camera, arms relaxed. Their whole body, hair and clothes are covered in the flat magenta-and-black checkerboard (#FF00DC / #000000) that 3D software shows for a missing texture, as if the person failed to load — except their two hands, which are real, natural human skin. The checker pattern wraps the body's form like fabric, with real folds and shadows. The face is turned slightly down, features hidden by the pattern.
Person placed slightly right of centre, full body, eye-level camera.
Avoid: robots, cyborg parts, glitch effects, text, error messages, cartoon style.
```

### G. 고물만 진짜
```
Square 1:1 album cover. No text.
A small living room rendered as an untextured 3D clay model: every surface — walls, sofa, floor, window frame, lamp — is the same flat, matte light grey (#BDBDBA) with soft ambient-occlusion shadows, like an unfinished 3D scene. On a low table in the centre sits one old object, a worn 1990s portable cassette player with scratched silver plastic and a slightly yellowed label window, rendered with full photographic realism and real colour. It is the only real, coloured thing in the image.
Eye-level camera, object at the centre-lower third, lots of grey empty space.
Avoid: any other colour, text, logos, brand names, people, extra props.
```

### H. 부품 정리함의 분실물
```
Square 1:1 album cover, still-life photograph, no text.
Shot straight down into a large industrial parts organiser tray with a grid of grey plastic compartments. Most small compartments hold sorted hardware: screws, nuts, washers, springs, each type in its own cell. Three larger cells in the lower half hold, as if sorted the same way: one worn mustard knitted glove (#B08A3E), one faded white canvas sneaker (#E6E1D6), and one small blank name tag with a thin red border (#B23A2E).
Soft overcast window light from the left, gentle shadows inside each compartment, bright mid-key.
Avoid: labels, writing on the name tag or tray, brand logos, people, dramatic shadows.
```

### I. 한 칸 틀린 그라디언트
```
Square 1:1 album cover. No text.
A vertical gradient divided into exactly 14 flat horizontal bands of equal height, stepping evenly from signal green (#3DFF8A) at the top to neutral grey (#8E8E8E) at the bottom, with crisp edges between bands. The steps are perfectly regular, except one: the 11th band from the top is out of order — it is noticeably greener than the band above it, as if one step had been put back in the wrong place.
Pure flat colour, no texture, no noise.
Avoid: smooth gradients, noise, grain, objects, text, glow, borders.
```

### J. 지문이 된 같은 길
```
Square 1:1 album cover. No text, no labels.
On a very faint, almost blank pale map (#ECE8DF) with all names removed, a month of GPS commute tracks is drawn as thin dark green lines (#2F4A3E). The tracks repeat the same loop with small daily variations, and together they form the concentric whorl pattern of a human fingerprint, centred slightly above the middle and filling about 70% of the square. The lines darken where they overlap. One single thin orange line (#D9822B) breaks out of the whorl and runs off the lower-left edge.
High-key, minimal, printed-map feel.
Avoid: any text, labels, map pins, icons, compass, scale bar, satellite imagery, a literal fingerprint scan.
```

### K. 끝까지 망가진 내 방
```
Square 1:1 album cover. No text.
A plain small Korean studio-apartment bedroom in soft window light: unmade bed, a desk with a laptop closed, a guitar leaning on the wall, grey-white walls. The image is destroyed by extreme repeated JPEG compression in a smooth progression from top to bottom: the top fifth is almost intact; lower down, compression blocks grow larger and larger, colours smear into moss green, dusty magenta and grey, details vanish; the bottom fifth is only four huge flat blocks of colour.
Fully committed destruction, not subtle. Mid-key.
Avoid: pixel-art style, glitch RGB split, VHS lines, text, readable logos, people.
```

### L. 열화상 빈 의자
```
Square 1:1 album cover. No text, no UI, no temperature scale.
A thermal-camera image of a simple wooden chair in an empty room. The room is cold, rendered in deep blues and violets. The chair is empty, but its seat and backrest still glow with the warm residual heat of a person who has just left: a soft body-shaped heat print in orange, yellow and white on the seat and the back. On the floor in front of the chair, two faint warm footprints are fading.
Chair centred slightly low, eye-level, lots of cold space above.
Avoid: people, thermal camera interface, numbers, crosshairs, text.
```
