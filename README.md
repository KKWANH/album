# 기계가 아닙니다 (album)

김관호의 앨범 작업 폴더. 신스가 섞인 슈게이즈/드림팝, 기계적인 것을 아날로그 음악으로 다룬다.
음원(wav·mp3·m4a)은 Git LFS로 올라가 있다. GarageBand 프로젝트(.band)와 Suno zip 원본은 없다.

- 텍스트만 받기: `GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/KKWANH/album.git`
- 필요한 음원만 받기: `git lfs pull --include="06 웃돈/**"`
- **음원 듣기 (Suno 없이)**: `음원 플레이어.html` 더블클릭 → 브라우저에서 곡별 테이크·스템 재생, 스템 동시 재생·음소거, 앨범 순서 재생. 음원을 추가하면 `_tools/플레이어 다시 만들기.bat` (Mac: `python3 _tools/make_player.py`)

## 읽는 순서
1. `AGENTS.md` — 모든 AI와 사람이 따르는 규칙 (Claude Code는 `CLAUDE.md`가 이 파일을 불러옴)
2. `_작업실/정보/제안서.md` (컨셉·트랙리스트), `정보/가사.md`, `정보/Suno 프롬프트.md` — 항상 최신인 파일 하나씩. 진행은 `정보/곡 상태.md`, `정보/열린 질문.md`
3. `_작업실/기록/결정 기록.md` — 사용자가 확정한 것 (추가만)
4. 한 파일로 보려면 `_작업실/외부 AI/묶음.md`

## 폴더
| 폴더 | 내용 |
|---|---|
| `01 고물/` … `08 High Flight/` | 곡별 음원·스템·MIDI. 번호 = 트랙 번호 |
| `GarageBand/` | GarageBand에서 쓰는 MIDI·wav (프로젝트 파일은 Mac에만) |
| `보관/지난 문서/아티스트/` | 지난 제안·토론·이름 후보 문서 (읽기용) |
| `커버/` | 앨범 커버: `커버 후보 15.md`, `라운드.md`(5라운드 진행표), 라운드별 프롬프트·시안(`tryN/`)·평가, `사진 후보와 촬영 방법 (1차).md` |
| `보관/` | 이전 판, 제외곡, 보류곡 |
| `_작업실/` | 원본 기록: `정보/`, `기록/`, `피드백/`, `받은 자료/`, `외부 AI/` |
| `_an/` | 분석용 원자료·스크립트 |
| `_tools/` | `make_bundle.sh`(외부 AI 묶음), `make_player.py`(음원 플레이어), `review.py`, `github_push.sh` |
