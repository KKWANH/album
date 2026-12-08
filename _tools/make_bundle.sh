#!/bin/bash
# _작업실 핵심 파일을 「외부 AI용 묶음.md」 한 파일로 합친다
cd "$(dirname "$0")/../_작업실" || exit 1
OUT="외부 AI용 묶음.md"
{
  echo "# 「기계가 아닙니다」 외부 AI용 묶음"
  echo "생성: $(date '+%Y-%m-%d %H:%M') — 직접 고치지 말 것 (원본 파일을 고친 뒤 다시 생성)"
  for f in "README - 여기부터 읽기.md" "00 현재 상태.md" "01 결정 기록.md" "02 메시지함.md" "곡별 제작 계획 (2026-12-08).md" "컨셉/앨범 컨셉 (현재).md" 가사/*.md; do
    [ -f "$f" ] || continue
    echo; echo "---"; echo "<!-- 파일: $f -->"; echo; cat "$f"
  done
} > "$OUT"
echo "made $OUT ($(wc -c < "$OUT") bytes)"
