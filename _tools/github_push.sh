#!/bin/bash
# Mac 터미널에서 실행: bash "/Volumes/kwanhokim/Music/기계가 아닙니다/_tools/github_push.sh"
# 이 폴더 전체를 KKWANH/album에 올린다. 음원(wav·mp3·m4a)은 Git LFS로, zip·.band는 제외
set -e
cd "$(dirname "$0")/.."
if ! git lfs version >/dev/null 2>&1; then
  echo "Git LFS가 없습니다. 먼저 실행하세요: brew install git-lfs"; exit 1
fi
bash _tools/make_bundle.sh >/dev/null 2>&1 || true
if [ ! -d .git ]; then
  git init -q
  git checkout -q -b main
fi
git lfs install --local >/dev/null
git config core.precomposeunicode true
git config core.quotepath false
git config http.postBuffer 524288000
git remote get-url origin >/dev/null 2>&1 || git remote add origin https://github.com/KKWANH/album.git
git add -A
git commit -q -m "작업실 갱신 $(date '+%Y-%m-%d %H:%M')" || echo "바뀐 것 없음"
if ! git push -u origin main; then
  echo "원격에 이미 파일이 있어 합친 뒤 다시 올립니다"
  git pull --no-rebase --allow-unrelated-histories -X ours origin main -m "원격과 합침"
  git push -u origin main
fi
echo "완료: https://github.com/KKWANH/album"
echo "LFS 사용량 확인: GitHub 설정 > Billing > Git LFS"
