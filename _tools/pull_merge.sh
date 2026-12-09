#!/bin/bash
# 2026-12-09 원격 개편본(f8256d1)을 받고, 로컬에만 있던 기록을 새 구조에 붙인다
# Mac 터미널: bash "/Volumes/kwanhokim/Music/기계가 아닙니다/_tools/pull_merge.sh"
set -e
cd "$(dirname "$0")/.."
MERGE="_백업/2026-12-09 병합본"
[ -d "$MERGE" ] || { echo "병합본 폴더가 없습니다: $MERGE"; exit 1; }

echo "1) 로컬 변경을 stash에 보관 (되돌리려면: git stash list / git stash show -p)"
git stash push -m "pull 전 로컬 변경 (2026-12-09)" || true

echo "2) 원격 받기"
git pull --no-rebase

echo "3) 병합본 덮어쓰기 (로컬에만 있던 「고물 제작」 기록을 새 구조에 붙인 것)"
cp -R "$MERGE/." ./
cp "_백업/2026-12-09 병합본 스크립트/pull_merge.sh" _tools/pull_merge.sh 2>/dev/null || true

echo "4) 옛 위치에 남은 파일 옮기기 (지우지 않음)"
OLD="_백업/2026-12-09 pull 전 로컬 변경/옛 위치에 남은 파일"
mkdir -p "$OLD"
for f in "_작업실/고물 B 요소 이식 계획 (2026-12-08).md" "_작업실/고물 B 요소 이식 - 분석 프롬프트 (2026-12-08).md"; do
  [ -f "$f" ] && mv "$f" "$OLD/"
done
mvz(){ if [ -d "$1" ]; then mkdir -p "$2"; mv "$1"/* "$2"/ 2>/dev/null || true; fi; }
mvz "08 웃돈/원본 zip" "04 웃돈/원본 zip"
mvz "09 Green Christmas/원본 zip" "07 Green Christmas/원본 zip"
mvz "05 Interlude/레퍼런스/원본 zip" "06 Interlude/레퍼런스/원본 zip"
mvz "07 마지막 곡 (프렌치 아날로그)/High Flight (f8492fa5)/원본 zip" "09 High Flight/High Flight (f8492fa5)/원본 zip"

echo "5) 외부 AI 묶음 다시 만들기"
bash _tools/make_bundle.sh || true

echo
git status --short | head -30
echo
echo "옛 이름으로 남은 폴더 (안에 .DS_Store 같은 것만 있으면 Finder에서 지워도 됨):"
for d in "03 기계가 아닙니다 (v7 cover)" "04 Motorik" "05 Interlude" "06 기다려 줘서 감사합니다" "07 마지막 곡 (프렌치 아날로그)" "08 웃돈" "09 Green Christmas" "보류 - 오타" "_작업실/컨셉" "_작업실/가사" "_작업실/대화 기록"; do
  [ -e "$d" ] && echo "  $d"
done
echo
echo "확인했으면 올리기: bash _tools/github_push.sh"
