#!/bin/bash
# _작업실의 현재 정보와 기록, 피드백을 「외부 AI/묶음.md」 한 파일로 합친다
cd "$(dirname "$0")/../_작업실" || exit 1
export LC_ALL=C
OUT="외부 AI/묶음.md"
{
  echo "# 「기계가 아닙니다」 외부 AI용 묶음"
  echo "생성: $(date '+%Y-%m-%d %H:%M') — 직접 고치지 말 것 (원본 파일을 고친 뒤 다시 생성)"
  for f in \
    "../AGENTS.md" \
    "README - 여기부터 읽기.md" \
    "정보/트랙리스트.md" \
    "정보/곡 상태.md" \
    "정보/곡 사이 연결.md" \
    "정보/컨셉.md" \
    "정보/열린 질문.md" \
    "정보/Suno 클립.md" \
    정보/가사/*.md \
    "기록/결정 기록.md" \
    "기록/메시지함.md" \
    "피드백/목록.md" \
    "../커버/커버 후보 15.md"; do
    [ -f "$f" ] || continue
    echo; echo "---"; echo "<!-- 파일: $f -->"; echo; cat "$f"
  done
} > "$OUT"
