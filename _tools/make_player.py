#!/usr/bin/env python3
"""Build a self-contained file:// audio player for the album repository."""

from __future__ import annotations

import html
import json
import os
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "음원 플레이어.html"
AUDIO_EXTENSIONS = {".m4a", ".wav", ".mp3", ".aif", ".aiff", ".flac"}
SONG_FOLDER = re.compile(r"^\d\d ")
REPRESENTATIVE_HEADER = "대표 음원"
TRACKLIST = ROOT / "_작업실" / "정보" / "트랙리스트.md"


def is_audio(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS


def is_stem_directory(path: Path) -> bool:
    return path.is_dir() and path.name.startswith("스템")


def relative_path(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def file_href(path: Path) -> str:
    return "/".join(quote(part, safe="") for part in relative_path(path).split("/"))


def sorted_children(directory: Path) -> list[Path]:
    return sorted(directory.iterdir(), key=lambda path: path.name.casefold())


def section_specs() -> list[tuple[str, Path]]:
    songs = [
        path
        for path in ROOT.iterdir()
        if path.is_dir() and SONG_FOLDER.match(path.name)
    ]
    songs.sort(key=lambda path: (int(path.name[:2]), path.name.casefold()))
    sections = [(path.name, path) for path in songs]
    archive = ROOT / "보관"
    if archive.is_dir():
        sections.append(("보관", archive))
    garageband = ROOT / "GarageBand"
    if garageband.is_dir():
        sections.append(("GarageBand 작업 파일", garageband))
    return sections


def walk_take_directories(section_root: Path) -> list[tuple[Path, list[Path], list[Path]]]:
    groups = []
    pending = [section_root]
    while pending:
        directory = pending.pop()
        try:
            children = sorted_children(directory)
        except OSError:
            continue
        stem_directories = [path for path in children if is_stem_directory(path)]
        main_files = [path for path in children if is_audio(path)]
        regular_directories = [
            path
            for path in children
            if path.is_dir()
            and not is_stem_directory(path)
            and path.name not in {".git", "__pycache__"}
        ]
        if main_files or stem_directories:
            groups.append((directory, main_files, stem_directories))
        pending.extend(reversed(regular_directories))
    groups.sort(key=lambda item: item[0].as_posix().casefold())
    return groups


def files_in_stem_directory(directory: Path) -> list[Path]:
    files = []
    for current, directories, names in os.walk(directory):
        directories[:] = sorted(
            name for name in directories if name not in {".git", "__pycache__"}
        )
        for name in sorted(names, key=str.casefold):
            path = Path(current) / name
            if is_audio(path):
                files.append(path)
    return sorted(files, key=lambda path: relative_path(path).casefold())


def build_inventory() -> tuple[list[dict], list[dict], list[str]]:
    sections = []
    audio_items = []
    warnings = []
    for section_title, section_root in section_specs():
        takes = []
        for directory, main_files, stem_directories in walk_take_directories(section_root):
            stem_groups = []
            for stem_directory in stem_directories:
                stems = files_in_stem_directory(stem_directory)
                if not stems:
                    continue
                stem_groups.append(
                    {
                        "name": stem_directory.name,
                        "files": [
                            {
                                "name": path.name,
                                "path": relative_path(path),
                                "href": file_href(path),
                            }
                            for path in stems
                        ],
                    }
                )
            main_items = [
                {
                    "name": path.name,
                    "path": relative_path(path),
                    "href": file_href(path),
                }
                for path in main_files
            ]
            if not main_items and not stem_groups:
                continue
            directory_label = (
                section_title
                if directory == section_root
                else directory.relative_to(section_root).as_posix()
            )
            takes.append(
                {
                    "title": directory_label,
                    "main": main_items,
                    "stem_groups": stem_groups,
                }
            )
            audio_items.extend(main_items)
            for group in stem_groups:
                audio_items.extend(group["files"])
        sections.append(
            {
                "title": section_title,
                "root": section_root,
                "takes": takes,
            }
        )
    return sections, audio_items, warnings


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def representative_files(sections: list[dict]) -> tuple[list[dict], list[str]]:
    warnings = []
    reps: list[dict] = []
    if not TRACKLIST.is_file():
        warnings.append("트랙리스트 파일을 찾지 못해 곡 폴더별 첫 메인 음원을 사용한다.")
        return fallback_representatives(sections), warnings

    try:
        lines = TRACKLIST.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        warnings.append(f"트랙리스트를 읽지 못해 첫 메인 음원으로 대체한다: {error}")
        return fallback_representatives(sections), warnings

    header_index = None
    representative_index = None
    for index, line in enumerate(lines):
        if "|" not in line:
            continue
        cells = table_cells(line)
        if REPRESENTATIVE_HEADER in cells:
            header_index = index
            representative_index = cells.index(REPRESENTATIVE_HEADER)
            title_index = cells.index("제목") if "제목" in cells else 1
            break
    if header_index is None or representative_index is None:
        warnings.append("트랙리스트에 '대표 음원' 열이 없어 곡 폴더별 첫 메인 음원을 사용한다.")
        return fallback_representatives(sections), warnings

    for line in lines[header_index + 1 :]:
        if "|" not in line:
            if reps:
                break
            continue
        cells = table_cells(line)
        if not cells or all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells):
            continue
        if representative_index >= len(cells):
            warnings.append(f"대표 음원 칸이 없는 트랙 행을 건너뛰었다: {line}")
            continue
        match = re.search(r"`([^`]+)`", cells[representative_index])
        if not match:
            warnings.append(f"대표 음원 경로가 코드 표기가 아닌 트랙 행을 건너뛰었다: {line}")
            continue
        relative = match.group(1).strip().replace("\\", "/").lstrip("./")
        candidate = (ROOT / Path(relative)).resolve()
        try:
            candidate.relative_to(ROOT.resolve())
        except ValueError:
            warnings.append(f"저장소 바깥 경로라 대표 음원에서 제외했다: {relative}")
            continue
        if not is_audio(candidate):
            warnings.append(f"대표 음원을 찾지 못해 제외했다: {relative}")
            continue
        number = cells[0].strip() if cells else ""
        title = re.sub(r"[*_`]", "", cells[title_index]).strip() if len(cells) > title_index else candidate.stem
        reps.append(
            {
                "number": number,
                "title": title or candidate.stem,
                "path": relative_path(candidate),
                "href": file_href(candidate),
            }
        )

    if not reps:
        warnings.append("유효한 대표 음원이 없어 곡 폴더별 첫 메인 음원을 사용한다.")
        return fallback_representatives(sections), warnings

    represented_songs = {
        Path(item["path"]).parts[0]
        for item in reps
        if SONG_FOLDER.match(Path(item["path"]).parts[0])
    }
    missing_songs = [
        section
        for section in sections
        if SONG_FOLDER.match(section["title"])
        and section["title"] not in represented_songs
        and f"`{section['title']}/`" not in "\n".join(lines)
    ]
    if missing_songs:
        fallback = fallback_representatives(missing_songs)
        reps.extend(fallback)
        warnings.append(
            "대표 음원이 없는 곡은 첫 메인 음원으로 보충했다: "
            + ", ".join(section["title"] for section in missing_songs)
        )
    return reps, warnings


def fallback_representatives(sections: list[dict]) -> list[dict]:
    reps = []
    for section in sections:
        if not SONG_FOLDER.match(section["title"]):
            continue
        for take in section["takes"]:
            if take["main"]:
                item = take["main"][0]
                number_match = re.match(r"^(\d\d)\s+(.*)$", section["title"])
                reps.append(
                    {
                        "number": str(int(number_match.group(1))) if number_match else "",
                        "title": number_match.group(2) if number_match else section["title"],
                        "path": item["path"],
                        "href": item["href"],
                    }
                )
                break
    return reps


def render_main_players(items: list[dict], take_title: str) -> str:
    rendered = []
    for item in items:
        name = html.escape(item["name"])
        path = html.escape(item["path"])
        href = html.escape(item["href"], quote=True)
        disc_title = html.escape(re.sub(r"^\d{2}\s+", "", take_title), quote=True)
        rendered.append(
            '<div class="library-mix">'
            f'<div class="mix-heading"><span>{name}</span>'
            f'<button type="button" class="load-single" data-src="{href}" data-disc-title="{disc_title}">턴테이블에 올리기</button></div>'
            f'<audio controls preload="none" src="{href}"></audio>'
            f'<p class="file-path">{path}</p>'
            "</div>"
        )
    return "\n".join(rendered)


def render_stem_mixer(group: dict, group_number: int) -> str:
    title = html.escape(group["name"])
    rows = []
    for index, item in enumerate(group["files"]):
        name = html.escape(item["name"])
        path = html.escape(item["path"])
        href = html.escape(item["href"], quote=True)
        rows.append(
            f'<div class="stem-row" data-stem-row="{index}">'
            f'<audio preload="none" src="{href}"></audio>'
            f'<span class="stem-name">{name}</span>'
            '<label class="toggle"><input type="checkbox" class="mute"> 음소거</label>'
            '<button type="button" class="solo" aria-pressed="false">솔로</button>'
            '<label class="volume">음량 <input type="range" class="stem-volume" min="0" max="1" step="0.01" value="1"></label>'
            f'<span class="file-path">{path}</span>'
            "</div>"
        )
    return (
        f'<details class="stem-panel" data-mixer="mixer-{group_number}">'
        f"<summary>{title} ({len(group['files'])}개 트랙)</summary>"
        f'<div class="mixer" id="mixer-{group_number}">'
        '<div class="mixer-controls">'
        '<button type="button" class="play-all">재생</button>'
        '<button type="button" class="pause-all">일시정지</button>'
        '<button type="button" class="stop-all">정지</button>'
        '<label class="shared-seek-label">위치 <input type="range" class="shared-seek" min="0" max="0" step="0.01" value="0"></label>'
        '<span class="mixer-time">0:00</span>'
        "</div>"
        + "\n".join(rows)
        + "</div></details>"
    )


def render_sections(sections: list[dict]) -> tuple[str, int]:
    rendered_sections = []
    mixer_number = 0
    item_count = 0
    for section in sections:
        title = re.sub(r"^\d{2}\s+", "", section["title"])
        title = html.escape(title)
        rendered_takes = []
        for take in section["takes"]:
            take_label = re.sub(r"^\d{2}\s+", "", take["title"])
            take_title = html.escape(take_label)
            take_items = [*take["main"]]
            stem_count = sum(len(group["files"]) for group in take["stem_groups"])
            item_count += len(take_items) + stem_count
            content = []
            if take_items:
                content.append(render_main_players(take_items, take["title"]))
            elif take["stem_groups"]:
                content.append('<p class="file-path">믹스 파일 없이 스템만 보관한 폴더다.</p>')
            for group in take["stem_groups"]:
                mixer_number += 1
                content.append(render_stem_mixer(group, mixer_number))
            rendered_takes.append(
                '<div class="library-take">'
                f'<h3 class="take-heading">{take_title}</h3>'
                + "\n".join(content)
                + "</div>"
            )
        if rendered_takes:
            rendered_sections.append(
                f'<details class="library-section"><summary class="section-heading">{title}</summary>'
                '<div class="library-takes">'
                + "\n".join(rendered_takes)
                + "</div></details>"
            )
    return "\n".join(rendered_sections), item_count


def render_sleeve_tracks(reps: list[dict]) -> tuple[str, str]:
    rows = []
    media = []
    for index, item in enumerate(reps):
        number = html.escape(str(item.get("number", "")).lstrip("0") or "1")
        title = html.escape(item["title"])
        href = html.escape(item["href"], quote=True)
        label = f"{number} {item['title']}".strip()
        rows.append(
            f'<li class="sleeve-entry" data-track-row="{index}">'
            f'<button type="button" class="sleeve-track" data-track-index="{index}" '
            f'aria-label="{html.escape(label, quote=True)}">'
            f'<span class="sleeve-number">{number}</span>'
            f'<span class="sleeve-title-text">{title}</span>'
            '<span class="sleeve-duration" data-duration>--:--</span>'
            "</button></li>"
        )
        media.append(
            f'<audio class="lp-metadata-track" data-track-index="{index}" '
            f'preload="metadata" src="{href}"></audio>'
        )
    return "\n".join(rows), "\n".join(media)


def safe_json(value: object) -> str:
    return (
        json.dumps(value, ensure_ascii=False)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


class SourceParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.sources: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name == "src" and value:
                self.sources.append(value)


def validate_sources(html_text: str) -> list[str]:
    parser = SourceParser()
    parser.feed(html_text)
    missing = []
    for href in parser.sources:
        candidate = (ROOT / unquote(href)).resolve()
        try:
            candidate.relative_to(ROOT.resolve())
        except ValueError:
            missing.append(f"{href}: outside repository")
            continue
        if not candidate.is_file():
            missing.append(href)
    return missing


def render_page(sections: list[dict], items_html: str, warnings: list[str]) -> str:
    reps, rep_warnings = representative_files(sections)
    warnings.extend(rep_warnings)
    warning_html = ""
    if warnings:
        warning_html = (
            '<aside class="warning"><strong>확인 안내</strong><ul>'
            + "".join(f"<li>{html.escape(warning)}</li>" for warning in warnings)
            + "</ul></aside>"
        )
    track_rows, _ = render_sleeve_tracks(reps)
    html_page = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#b9bdb3">
<title>기계가 아닙니다</title>
<style>
:root {
  color-scheme: light;
  --room: #b9bdb3;
  --room-soft: #d9dad5;
  --wood: #8d9089;
  --wood-light: #d9dad5;
  --metal: #d9dad5;
  --paper: #b9bdb3;
  --paper-ink: #23261f;
  --paper-rule: #8d9089;
  --green: #2f5d4a;
  --signal: #45d16e;
  --muted: #666b63;
  --serif: "AppleMyungjo", "Batang", "Nanum Myeongjo", serif;
  --machine: "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  --time: "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  font-family: var(--machine);
  background: var(--room);
  color: var(--paper-ink);
}
* { box-sizing: border-box; }
html, body { width: 100%; max-width: 100%; overflow-x: hidden; }
html { scroll-behavior: smooth; }
body {
  min-width: 320px;
  margin: 0;
  background:
    radial-gradient(ellipse at 20% 0%, #30251a 0, transparent 38rem),
    linear-gradient(155deg, #16140f 0%, #100f0d 60%, #17150f 100%);
  color: #e5decf;
}
button, input { font: inherit; }
button { color: inherit; }
button:focus-visible, a:focus-visible, input:focus-visible, [tabindex]:focus-visible {
  outline: 2px solid var(--green);
  outline-offset: 3px;
}
.room-shell { width: 100%; min-width: 0; max-width: 1600px; margin: 0 auto; padding: 26px clamp(16px, 3vw, 48px) 70px; }
.room-header {
  min-width: 0;
  padding-bottom: 20px;
  border-bottom: 1px solid #aaa18c33;
}
.eyebrow, .section-count, .take-count, .sleeve-kicker, .library-kicker {
  font-family: var(--machine);
  text-transform: uppercase;
  letter-spacing: .16em;
  font-size: .65rem;
}
.eyebrow { margin: 0 0 5px; color: #b4a892; }
.room-title h1 { margin: 0; font: 500 clamp(2rem, 4vw, 3.5rem)/1.02 var(--serif); letter-spacing: -.045em; color: #f0e7d5; }
.room-title p:last-child { margin: 8px 0 0; color: #aaa292; font: .93rem/1.5 var(--serif); }
.room-title, .machine-column, .sleeve, .library { min-width: 0; max-width: 100%; }
.hero-grid {
  width: 100%;
  min-width: 0;
  display: grid;
  grid-template-columns: minmax(0, 1.22fr) minmax(340px, .78fr);
  gap: clamp(22px, 3vw, 48px);
  align-items: start;
  padding: 28px 0 46px;
}
.machine-column { min-width: 0; }
.machine-label { display: flex; justify-content: space-between; color: #8e8879; margin: 0 0 10px; }
.plinth {
  position: relative;
  width: 100%;
  max-width: 100%;
  aspect-ratio: 900 / 570;
  overflow: hidden;
  border: 1px solid #ac7c4b88;
  border-radius: 7px;
  background:
    linear-gradient(102deg, transparent 0 12%, #d59b4b0c 13% 14%, transparent 15% 39%, #1c0c060d 40% 42%, transparent 43%),
    repeating-linear-gradient(3deg, #ffffff08 0 1px, transparent 1px 9px, #12090411 10px 12px, transparent 13px 26px),
    linear-gradient(125deg, #624125 0%, #7a5030 31%, #4c2d1b 68%, #372316 100%);
  box-shadow: 0 22px 55px #0009, inset 0 1px #ffffff21, inset 0 -5px 16px #170d0877;
}
.plinth::before {
  content: "";
  position: absolute;
  inset: 8px;
  border: 1px solid #e2b77923;
  border-radius: 4px;
  pointer-events: none;
}
.plinth::after {
  content: "";
  position: absolute;
  inset: 0;
  opacity: .18;
  pointer-events: none;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.72' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.38'/%3E%3C/svg%3E");
  mix-blend-mode: soft-light;
}
.record-stage { position: absolute; inset: 0; }
.platter {
  position: absolute;
  z-index: 2;
  left: 3.8%;
  top: 7.8%;
  width: 53.4%;
  aspect-ratio: 1;
  border-radius: 50%;
  background:
    radial-gradient(circle, #090b0a 0 45%, #292b29 46% 47%, #a8aaa4 48% 49%, #555751 50% 51%, #1b1d1b 52% 100%);
  box-shadow: 0 9px 18px #120d0ab8, inset 0 2px 4px #fff4;
}
.platter-metal {
  position: absolute;
  inset: 0;
  border: 2px solid #aeb2ad;
  border-radius: 50%;
  background: repeating-conic-gradient(from 0deg, #bec1bb 0deg .3deg, #747771 .6deg 1.2deg);
  box-shadow: inset 0 0 0 4px #343632, 0 0 0 1px #080909;
}
.vinyl-disc {
  position: absolute;
  z-index: 3;
  inset: 2.4%;
  overflow: hidden;
  border: 1px solid #424440;
  border-radius: 50%;
  background:
    repeating-radial-gradient(circle at 50% 50%, #ffffff19 0 1px, #0b0c0b 1.6px 3.1px, #242522 3.5px 4px),
    radial-gradient(circle at 50% 50%, #252723 0%, #10110f 55%, #070807 100%);
  box-shadow: inset 0 0 17px #000, 0 0 1px #fff6;
  transform: rotate(0deg);
  touch-action: none;
  cursor: grab;
  user-select: none;
}
.vinyl-disc.is-dragging { cursor: grabbing; }
.vinyl-disc::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: radial-gradient(circle, transparent 0 18%, #0004 19% 20%, transparent 21% 70%, #0007 92%, #d5d4ca26 99%);
  pointer-events: none;
}
.record-sheen {
  position: absolute;
  inset: 0;
  z-index: 0;
  border-radius: 50%;
  background: conic-gradient(from 27deg, transparent 0 18%, #f5e9d20a 22%, #ffffff18 27%, transparent 35% 60%, #d0d0c508 72%, transparent 81%);
  mix-blend-mode: screen;
  transform: none;
  -webkit-mask-image: radial-gradient(circle, transparent 0 23%, #000 30%);
  mask-image: radial-gradient(circle, transparent 0 23%, #000 30%);
  pointer-events: none;
}
.record-overlay { position: absolute; z-index: 4; inset: 2.4%; border-radius: 50%; pointer-events: none; }
.record-track-rings, .record-pins { position: absolute; inset: 0; pointer-events: none; }
.record-track-rings { z-index: 1; }
.record-pins { z-index: 2; }
.track-pin { pointer-events: auto; }
.track-ring {
  position: absolute;
  left: 50%;
  top: 50%;
  width: var(--diameter);
  aspect-ratio: 1;
  border: 1px solid #d2d2c20e;
  border-radius: 50%;
  transform: translate(-50%, -50%);
  pointer-events: none;
}
.track-ring.is-highlight { border-color: #3dff8a99; box-shadow: 0 0 7px #3dff8a33; }
.track-pin {
  position: absolute;
  z-index: 5;
  left: var(--pin-x);
  top: var(--pin-y);
  width: 9px;
  height: 9px;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: transparent;
  transform: translate(-50%, -50%);
  cursor: pointer;
  overflow: visible;
}
.track-pin::before { content: ""; position: absolute; left: 50%; top: 50%; width: 28px; height: 28px; border-radius: 50%; background: transparent; transform: translate(-50%, -50%); pointer-events: auto; }
.track-pin::after { content: ""; position: absolute; width: 9px; height: 9px; left: 50%; top: 50%; border: 1px solid #d8dfd1; border-radius: 50%; background: #9aa18e; box-shadow: 0 0 4px #d2d3c644; transform: translate(-50%, -50%); pointer-events: none; }
.track-pin.is-current::after, .track-pin.is-highlight::after { border-color: var(--green); background: var(--green); box-shadow: 0 0 0 4px #3dff8a24, 0 0 12px #3dff8a; }
.track-pin:focus-visible::before { outline: 2px solid var(--green); outline-offset: 3px; }
.record-label {
  position: absolute;
  z-index: 4;
  left: 50%;
  top: 50%;
  width: 37%;
  aspect-ratio: 1;
  height: auto;
  min-height: 0;
  flex: none;
  container-type: inline-size;
  border-radius: 50%;
  transform: translate(-50%, -50%);
  display: grid;
  grid-template-rows: minmax(3px, 1fr) auto auto 9px auto minmax(3px, 1fr);
  row-gap: 2px;
  align-items: center;
  justify-items: center;
  color: #22241c;
  text-align: center;
  padding: 4% 2%;
  background:
    radial-gradient(circle at 68% 29%, #ffffff59 0 1px, transparent 2px),
    linear-gradient(142deg, #eee4c9, #c8bd99 74%, #a9a281);
  box-shadow: 0 0 0 1px #151612, inset 0 0 0 1px #fff8;
  pointer-events: none;
}
.record-label::before { content: ""; position: absolute; inset: 6%; border: 1px solid #1d211b6a; border-radius: 50%; }
.label-side { grid-row: 2; align-self: end; color: #56624d; font: 600 clamp(5px, 5.6cqw, 8px)/1 var(--machine); letter-spacing: 0; white-space: nowrap; }
.label-title { grid-row: 3; width: 100%; max-width: 100%; color: #22241c; font: 600 clamp(5px, 8.2cqw, 12px)/1 var(--serif); letter-spacing: -.025em; white-space: nowrap; overflow: hidden; }
.label-year { grid-row: 5; align-self: start; color: #4f5747; font: clamp(5px, 4.5cqw, 7px)/1 var(--time); letter-spacing: 0; }
.spindle { position: relative; z-index: 2; grid-row: 4; width: 8px; height: 8px; border-radius: 50%; background: #e0dfd3; box-shadow: 0 0 0 2px #22251f; }
.tonearm-svg { position: absolute; z-index: 6; inset: 0; width: 100%; height: 100%; overflow: visible; pointer-events: none; }
.arm-assembly, .stylus-group { transition: transform 240ms cubic-bezier(0.23, 1, 0.32, 1); }
.tonearm-svg.arm-direct .arm-assembly, .tonearm-svg.arm-direct .stylus-group, .tonearm-svg.arm-direct .arm-weight { transition: none; }
.arm-shadow { stroke: #160f0b; stroke-width: 18; stroke-linecap: round; opacity: .48; }
.arm-line { stroke: url(#armMetal); stroke-width: 9; stroke-linecap: round; filter: drop-shadow(0 2px 2px #0009); }
.arm-fine { stroke: #e1dfd3; stroke-width: 1.3; stroke-linecap: round; opacity: .75; }
.arm-pivot { fill: #b8b9b1; stroke: #24231f; stroke-width: 5; }
.arm-weight { fill: #454640; stroke: #c0c1b7; stroke-width: 3; }
.stylus-head { fill: #b8b9b1; stroke: #1a1916; stroke-width: 2; }
.stylus-head.lifted { fill: #777970; opacity: .68; }
.stylus-hit { fill: transparent; stroke: transparent; stroke-width: 3; pointer-events: all; cursor: grab; }
.stylus-hit:focus { stroke: var(--green); }
.arm-hitline { stroke: transparent; stroke-width: 28; pointer-events: stroke; cursor: grab; }
.control-deck { position: absolute; z-index: 7; right: 3.4%; bottom: 5%; width: 37%; display: grid; gap: 9px; }
.display-window {
  min-width: 0;
  min-height: 76px;
  padding: 10px 12px;
  border: 1px solid #bcb7a080;
  background: linear-gradient(145deg, #171a15, #090b09);
  box-shadow: inset 0 0 18px #000, 0 1px #fff2;
  color: #d7e2d3;
}
.display-top { display: flex; justify-content: space-between; gap: 8px; align-items: baseline; color: #afbbab; font: .62rem var(--machine); letter-spacing: .11em; text-transform: uppercase; }
.display-track { display: block; margin: 5px 0 2px; color: #eff3df; font: .95rem/1.2 var(--machine); overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.display-time { color: var(--green); font: .85rem var(--time); letter-spacing: .04em; }
.plinth-controls { display: grid; grid-template-columns: 1fr 1fr auto; align-items: center; gap: 7px; }
.machine-button {
  min-height: 34px;
  border: 1px solid #d6c2a052;
  border-radius: 2px;
  color: #e5d6bc;
  background: linear-gradient(#51412f, #30251b);
  font: .61rem var(--machine);
  letter-spacing: .1em;
  text-transform: uppercase;
  box-shadow: inset 0 1px #fff2, 0 2px 3px #0008;
  cursor: pointer;
}
.machine-button.primary { color: #172016; background: linear-gradient(#d3c8a9, #8e856e); font-weight: 700; }
.speed-button { min-width: 58px; }
.power-cluster { display: flex; align-items: center; gap: 7px; color: #d0c4ad; font: .57rem var(--machine); letter-spacing: .09em; }
.power-led { width: 8px; height: 8px; border-radius: 50%; background: #344237; box-shadow: inset 0 0 0 1px #89928166; }
.power-led.is-on { background: var(--signal); box-shadow: 0 0 0 4px #45d16e24; }
.power-led.is-standby { background: var(--signal); box-shadow: 0 0 0 3px #45d16e20; }
.volume-row { display: flex; align-items: center; justify-content: space-between; color: #cbb99d; font: .6rem var(--machine); letter-spacing: .12em; text-transform: uppercase; }
.volume-knob {
  width: 43px;
  height: 43px;
  display: grid;
  place-items: center;
  border: 1px solid #d4c3a777;
  border-radius: 50%;
  background:
    radial-gradient(circle at 34% 28%, #8a867b 0 2%, transparent 3%),
    repeating-conic-gradient(from 4deg, #c7bda6 0deg 1deg, transparent 1deg 12deg),
    radial-gradient(circle, #615d52 0 46%, #25231e 48% 68%, #9a9384 70% 73%, #2b2821 76%);
  box-shadow: 0 3px 5px #000a, inset 0 1px #fff5;
  cursor: ns-resize;
  touch-action: none;
  user-select: none;
}
.volume-knob::after { content: ""; width: 2px; height: 12px; margin-top: -16px; background: var(--green); box-shadow: 0 0 5px var(--green); transform: rotate(var(--knob-angle, -42deg)); transform-origin: 50% 19px; }
.return-album { display: none; width: 100%; }
.single-mode .return-album { display: block; }
.single-mode .vinyl-disc { left: 15%; top: 15%; width: 70%; height: 70%; }
.single-mode .record-label { width: 49%; }
.single-mode .spindle { width: 11px; height: 11px; }
.single-mode .label-title { width: 94%; font-size: clamp(5px, .75vw, 9px); line-height: 1.08; white-space: normal; overflow-wrap: anywhere; }
.single-mode .record-overlay { inset: 15%; }
.single-mode .record-track-rings, .single-mode .record-pins { display: none; }
.single-mode .label-side { color: #31513b; }
.gesture-note { margin: 9px 0 0; color: #777166; font: .69rem var(--machine); letter-spacing: .08em; }
.sleeve {
  position: relative;
  overflow: hidden;
  padding: clamp(19px, 2.4vw, 34px);
  color: var(--paper-ink);
  background:
    linear-gradient(122deg, #f4ecd7, #e9dfc7 48%, #d9cfb6);
  box-shadow: 2px 17px 40px #0007, inset 0 0 0 1px #fff8;
}
.sleeve::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: .095;
  pointer-events: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='grain'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.76' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23grain)' opacity='.44'/%3E%3C/svg%3E");
  mix-blend-mode: multiply;
}
.sleeve > * { position: relative; z-index: 1; }
.sleeve-head { display: flex; justify-content: space-between; gap: 12px; border-bottom: 1px solid #6c6658; padding-bottom: 11px; color: #585448; }
.sleeve-kicker { font-size: .61rem; }
.sleeve-mark { font: .62rem var(--time); }
.sleeve-title { display: flex; align-items: end; justify-content: space-between; gap: 12px; margin: 17px 0 12px; }
.sleeve-title h2 { margin: 0; color: #28271f; font: 500 clamp(1.55rem, 2.6vw, 2.4rem)/1 var(--serif); letter-spacing: -.05em; }
.sleeve-title-text { font: 600 .96rem/1.15 var(--serif); }
.sleeve-title span { color: #625d50; font: .64rem var(--machine); letter-spacing: .13em; }
.sleeve-list { list-style: none; margin: 0; padding: 0; border-top: 1px solid #797363; }
.sleeve-entry { border-bottom: 1px solid #8c847452; }
.sleeve-track {
  width: 100%;
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr) auto;
  gap: 4px 9px;
  align-items: baseline;
  padding: 9px 2px 8px;
  text-align: left;
  color: #2a2922;
  background: transparent;
  border: 0;
  cursor: pointer;
}
.sleeve-track.is-current, .sleeve-track.is-highlight { background: #2f5d4a18; }
.sleeve-number { color: #53694f; font: .75rem var(--time); }
.sleeve-title-text { font: 600 .96rem/1.15 var(--serif); }
.sleeve-duration { color: #5f5c50; font: .72rem var(--time); }
.sleeve-footer { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 9px; margin-top: 16px; padding-top: 12px; border-top: 1px solid #6c6658; }
.sleeve-play {
  border: 1px solid #354231;
  padding: 9px 14px;
  color: #e9f0df;
  background: #273629;
  font: .65rem var(--machine);
  letter-spacing: .12em;
  text-transform: uppercase;
  cursor: pointer;
}
.key-hint { color: #716b5e; font: .6rem var(--time); }
.warning {
  margin: 0 0 22px;
  padding: 11px 15px;
  color: #e9d7ad;
  border-left: 2px solid #d6a34e;
  background: #49371d66;
  font-size: .83rem;
}
.warning ul { margin: 5px 0 0; padding-left: 1.25rem; }
.library { margin-top: 30px; }
.library-header { display: flex; align-items: end; justify-content: space-between; gap: 18px; border-bottom: 1px solid #82796666; padding-bottom: 12px; }
.library-header h2 { margin: 0; font: 500 clamp(1.7rem, 3vw, 2.6rem)/1 var(--serif); color: #e7deca; }
.library-kicker { color: #918876; }
.library-intro { margin: 10px 0 24px; color: #948d7f; font: .82rem/1.5 var(--serif); }
.library-section { margin: 31px 0 0; }
.section-heading { display: flex; align-items: baseline; gap: 14px; border-top: 1px solid #a99e873d; padding-top: 12px; }
.section-heading h2 { margin: 0; color: #e6decc; font: 500 1.45rem var(--serif); }
.section-count, .take-count { color: #8c8577; font-size: .58rem; }
.library-take { padding: 16px 0 19px; border-bottom: 1px solid #a99e8729; }
.take-heading { display: flex; justify-content: space-between; align-items: baseline; gap: 14px; margin-bottom: 10px; }
.take-kicker { color: #c5b89f; font: .7rem var(--machine); letter-spacing: .1em; }
.library-mix { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 6px 14px; align-items: center; margin: 12px 0 18px; }
.mix-heading { display: flex; justify-content: space-between; gap: 12px; align-items: center; grid-column: 1 / -1; color: #d6cbb6; font: .86rem var(--serif); }
.library-mix audio { display: block; grid-column: 1 / -1; width: min(100%, 620px); height: 34px; margin: 0; }
.library-mix audio { display: block; width: 100%; max-width: 620px; height: 34px; margin: 0; }
.file-path { grid-column: 1 / -1; margin: 2px 0 0; color: #858072; font: .63rem/1.45 var(--time); overflow-wrap: anywhere; }
.load-single {
  padding: 5px 8px;
  border: 1px solid #8f866f6b;
  background: transparent;
  color: #cbc0a9;
  font: .58rem var(--machine);
  letter-spacing: .06em;
  cursor: pointer;
}
.stem-panel { margin: 10px 0 0; border-top: 1px solid #a99e873d; border-bottom: 1px solid #a99e873d; }
.stem-panel summary { padding: 9px 2px; color: #d3c7b0; font: .66rem var(--machine); letter-spacing: .08em; text-transform: uppercase; cursor: pointer; }
.mixer-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; padding: 8px 0; }
.mixer-controls button { border: 1px solid #7b725e; padding: 5px 8px; color: #d8cdb7; background: #25221c; font: .59rem var(--machine); cursor: pointer; }
.shared-seek-label { flex: 1 1 230px; color: #a8a08f; font-size: .62rem; }
.shared-seek { width: 100%; vertical-align: middle; accent-color: var(--green); }
.mixer-time { color: var(--green); font: .65rem var(--time); }
.mixer-note { margin: 1px 0 8px; color: #817b6f; font: .65rem var(--machine); }
.stem-row { display: grid; grid-template-columns: minmax(140px, 1fr) auto auto minmax(120px, 180px); align-items: center; gap: 7px 12px; padding: 8px 0; border-top: 1px solid #a99e871e; }
.stem-row audio { display: none; }
.stem-name { color: #d3cab8; font-size: .76rem; overflow-wrap: anywhere; }
.toggle, .volume { color: #a89f8d; font-size: .63rem; white-space: nowrap; }
.volume input { width: 90px; vertical-align: middle; accent-color: var(--green); }
.stem-row .file-path { grid-column: 1 / -1; margin-top: -5px; }
.solo[aria-pressed="true"] { color: var(--green); border-color: var(--green); }
button { -webkit-tap-highlight-color: transparent; }
button:focus-visible, input:focus-visible, [tabindex]:focus-visible {
  outline: 2px solid var(--green);
  outline-offset: 3px;
}
.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0; }
.lp-media { position: fixed; width: 1px; height: 1px; opacity: 0; overflow: hidden; pointer-events: none; left: -10px; top: -10px; }
#selftest { white-space: pre-wrap; margin: 20px; padding: 12px; background: #050505; color: #3dff8a; font: 13px var(--time); }
@media (max-width: 1000px) {
  .hero-grid { grid-template-columns: minmax(0, 1fr); }
  .sleeve { max-width: none; }
}
@media (max-width: 700px) {
  .room-shell { padding: 15px 12px 48px; }
  .room-header { padding-bottom: 14px; }
  .room-title h1 { font-size: 2.3rem; }
  .hero-grid { gap: 19px; padding-top: 19px; }
  .plinth { display: flex; flex-direction: column; gap: 9px; aspect-ratio: auto; overflow: visible; padding: 0; border: 0; border-radius: 0; background: transparent; box-shadow: none; }
  .plinth::before, .plinth::after { display: none; }
  .record-stage {
    position: relative;
    inset: auto;
    width: 100%;
    aspect-ratio: 1;
    overflow: hidden;
    border: 1px solid #ac7c4b88;
    border-radius: 5px;
    background:
      repeating-linear-gradient(3deg, #ffffff08 0 1px, transparent 1px 9px, #12090411 10px 12px, transparent 13px 26px),
      linear-gradient(125deg, #624125 0%, #7a5030 31%, #4c2d1b 68%, #372316 100%);
    box-shadow: 0 13px 28px #0008, inset 0 1px #ffffff21;
  }
  .record-stage::before { content: ""; position: absolute; z-index: 8; inset: 6px; border: 1px solid #e2b77923; border-radius: 3px; pointer-events: none; }
  .record-stage::after {
    content: "";
    position: absolute;
    z-index: 9;
    inset: 0;
    opacity: .12;
    pointer-events: none;
    background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.72' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.38'/%3E%3C/svg%3E");
    mix-blend-mode: soft-light;
  }
  .platter { left: 7%; top: 7%; width: 86%; }
  .tonearm-svg { position: absolute; inset: 0; width: 100%; height: 100%; }
  .control-deck {
    position: relative;
    right: auto;
    bottom: auto;
    width: 100%;
    display: grid;
    grid-template-columns: minmax(0, 1.15fr) minmax(0, .9fr);
    gap: 7px;
    padding: 9px;
    border: 1px solid #8a68467a;
    border-radius: 4px;
    background: linear-gradient(130deg, #382719, #211912);
  }
  .display-window { grid-column: 2; grid-row: 1 / 3; min-height: 0; padding: 8px; display: flex; flex-direction: column; justify-content: center; }
  .display-top { flex-direction: column; align-items: flex-start; gap: 3px; font-size: .52rem; }
  .display-track { font-size: clamp(.62rem, 2.1vw, .82rem); white-space: normal; overflow-wrap: anywhere; }
  .display-time { font-size: clamp(.62rem, 2.3vw, .82rem); white-space: nowrap; }
  .plinth-controls { grid-column: 1; grid-row: 1; grid-template-columns: 1fr 1fr; gap: 5px; }
  .power-cluster { grid-column: 1 / -1; }
  .volume-row { grid-column: 1; grid-row: 2; }
  .return-album { grid-column: 1 / -1; }
  .plinth-controls { grid-template-columns: 1fr 1fr; gap: 5px; }
  .machine-button { min-height: 28px; padding: 3px; font-size: .51rem; }
  .speed-button { min-width: 0; }
  .power-cluster { gap: 5px; font-size: .47rem; }
  .volume-knob { width: 34px; height: 34px; }
  .volume-knob::after { height: 9px; margin-top: -12px; transform-origin: 50% 15px; }
  .sleeve { padding: 16px 14px; }
  .sleeve-track { grid-template-columns: 24px minmax(0,1fr) auto; padding: 8px 1px 7px; }
  .sleeve-title-text { font-size: .89rem; }
  .stem-row { grid-template-columns: 1fr auto; }
  .stem-row .volume { grid-column: 1 / -1; }
  .stem-row .file-path { grid-column: 1 / -1; }
  .gesture-note { display: none; }
}
@media (max-width: 520px) {
  .room-shell { max-width: 420px; margin-left: 0; margin-right: 0; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
}
</style>
<style id="deck-style">
:root {
  color-scheme: light;
  --wall: #b9bdb3;
  --aluminium: #d9dad5;
  --aluminium-shade: #8d9089;
  --vinyl: #141513;
  --label: #2f5d4a;
  --ink: #23261f;
  --signal: #45d16e;
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --serif: "AppleMyungjo", "Batang", "Nanum Myeongjo", serif;
  --sans: "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  font-family: var(--sans);
  font-variant-numeric: tabular-nums;
  color: var(--ink);
  background: var(--wall);
}
* { box-sizing: border-box; }
html, body { width: 100%; max-width: 100%; margin: 0; overflow-x: hidden; background: var(--wall); color: var(--ink); }
html { scroll-behavior: auto; }
body { min-width: 320px; font: 1rem/1.45 var(--sans); }
button, input { font: inherit; }
button { color: inherit; -webkit-tap-highlight-color: transparent; }
button:focus-visible, input:focus-visible, [tabindex]:focus-visible { outline: 2px solid var(--label); outline-offset: 3px; }
.room-shell { width: 100%; min-width: 0; max-width: 1500px; margin: 0 auto; padding: clamp(18px, 3vw, 42px); }
.room-header { min-width: 0; margin-bottom: clamp(22px, 3vw, 40px); padding: 0; border: 0; }
.room-title h1 { margin: 0; color: var(--ink); font: 500 clamp(2.2rem, 4.5vw, 4rem)/1.04 var(--serif); letter-spacing: -.025em; font-optical-sizing: auto; }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(250px, .85fr); gap: clamp(24px, 4vw, 60px); align-items: start; padding: 0 0 clamp(36px, 6vw, 76px); }
.machine-column, .sleeve, .library { min-width: 0; max-width: 100%; }
.plinth {
  position: relative;
  width: 100%;
  aspect-ratio: 900 / 570;
  overflow: hidden;
  border: 1px solid var(--aluminium-shade);
  border-radius: 9px;
  background:
    repeating-linear-gradient(90deg, rgba(35, 38, 31, .035) 0 1px, transparent 1px 3px),
    linear-gradient(135deg, var(--aluminium), var(--aluminium-shade));
  box-shadow: 0 8px 16px rgba(35, 38, 31, .14), inset 0 1px rgba(217, 218, 213, .8);
}
.plinth::before { inset: 7px; border-color: rgba(35, 38, 31, .16); border-radius: 5px; }
.plinth::after { display: none; }
.record-stage { position: absolute; inset: 0; }
.record-stage::before, .record-stage::after { display: none; }
.platter {
  background: radial-gradient(circle, var(--vinyl) 0 45%, var(--aluminium-shade) 46% 47%, var(--aluminium) 48% 49%, var(--aluminium-shade) 50% 51%, var(--ink) 52% 100%);
  box-shadow: 0 5px 12px rgba(35, 38, 31, .22), inset 0 1px 3px rgba(217, 218, 213, .6);
}
.platter-metal {
  border-color: var(--aluminium);
  background: repeating-conic-gradient(from 0deg, var(--aluminium) 0deg .3deg, var(--aluminium-shade) .6deg 1.2deg);
  box-shadow: inset 0 0 0 4px var(--aluminium-shade), 0 0 0 1px var(--ink);
}
.vinyl-disc {
  position: absolute;
  z-index: 3;
  inset: 2.4%;
  overflow: hidden;
  border-color: var(--aluminium-shade);
  background:
    repeating-radial-gradient(circle at 50% 50%, rgba(217, 218, 213, .11) 0 1px, var(--vinyl) 1.6px 3.1px, rgba(141, 144, 137, .2) 3.5px 4px),
    radial-gradient(circle at 50% 50%, var(--ink) 0%, var(--vinyl) 70%);
  box-shadow: inset 0 0 12px rgba(20, 21, 19, .75);
  transform: rotate(0deg);
  touch-action: none;
  cursor: grab;
  user-select: none;
}
.vinyl-disc::before { content: ""; position: absolute; inset: 0; border-radius: 50%; background: radial-gradient(circle, transparent 0 18%, rgba(20, 21, 19, .16) 19% 20%, transparent 21% 70%, rgba(20, 21, 19, .48) 92%, rgba(217, 218, 213, .16) 99%); pointer-events: none; }
.record-overlay { position: absolute; z-index: 4; inset: 2.4%; border-radius: 50%; pointer-events: none; }
.record-sheen { position: absolute; inset: 0; z-index: 0; border-radius: 50%; background: conic-gradient(from 27deg, transparent 0 18%, rgba(217, 218, 213, .035) 22%, rgba(217, 218, 213, .12) 27%, transparent 35% 60%, rgba(141, 144, 137, .04) 72%, transparent 81%); -webkit-mask-image: radial-gradient(circle, transparent 0 23%, #000 30%); mask-image: radial-gradient(circle, transparent 0 23%, #000 30%); pointer-events: none; }
.record-track-rings, .record-pins { position: absolute; inset: 0; pointer-events: none; }
.record-track-rings { z-index: 1; }
.record-pins { z-index: 2; }
.track-ring { position: absolute; left: 50%; top: 50%; width: var(--diameter); aspect-ratio: 1; border: 1px solid rgba(217, 218, 213, .09); border-radius: 50%; transform: translate(-50%, -50%); pointer-events: none; }
.track-ring { border-color: rgba(217, 218, 213, .09); }
.track-ring.is-current, .track-ring.is-highlight { border-color: rgba(47, 93, 74, .55); box-shadow: none; }
.track-pin { position: absolute; z-index: 3; left: var(--pin-x); top: var(--pin-y); display: block; width: 9px; height: 9px; padding: 0; border: 0; border-radius: 50%; background: transparent; transform: translate(-50%, -50%); cursor: pointer; overflow: visible; pointer-events: auto; }
.track-pin::before { content: ""; position: absolute; left: 50%; top: 50%; width: 28px; height: 28px; border-radius: 50%; background: transparent; transform: translate(-50%, -50%); pointer-events: auto; }
.track-pin::after { content: attr(data-num); position: absolute; left: 50%; top: 50%; display: grid; place-items: center; width: 14px; height: 14px; box-sizing: border-box; border: 1px solid var(--aluminium-shade); border-radius: 50%; background: var(--aluminium-shade); color: var(--ink); font: 600 8px/1 var(--sans); font-variant-numeric: tabular-nums; transform: translate(-50%, -50%); pointer-events: none; }
.track-pin.is-current::after { border-color: var(--signal); background: var(--signal); color: var(--ink); }
.track-pin.is-highlight:not(.is-current)::after { color: var(--aluminium); }
.track-pin.is-highlight:not(.is-current)::after { border-color: var(--label); background: var(--label); }
.track-pin.is-current, .track-pin.is-highlight, .track-pin.is-current::after, .track-pin.is-highlight::after { box-shadow: none; }
.track-pin:focus-visible::before { outline: 2px solid var(--label); outline-offset: 3px; }
.record-label { color: var(--aluminium); background: var(--label); box-shadow: inset 0 0 0 1px rgba(217, 218, 213, .32); }
.record-label::before { border-color: rgba(217, 218, 213, .28); }
.label-side, .label-year { color: rgba(217, 218, 213, .82); }
.label-side, .label-year { letter-spacing: 0; font-family: var(--sans); }
.single-mode .label-side { color: var(--aluminium); }
.label-title { color: var(--aluminium); letter-spacing: -.025em; }
.spindle { background: var(--aluminium); box-shadow: 0 0 0 2px var(--ink); }
.tonearm-svg { position: absolute; z-index: 6; inset: 0; width: 100%; height: 100%; overflow: visible; pointer-events: none; }
.arm-assembly { position: absolute; left: 0; top: 0; width: 1px; height: 1px; background: transparent; transform-origin: 0 0; transition: transform 240ms var(--ease-out); }
.arm-assembly::before { content: ""; position: absolute; left: 0; top: -4px; width: 100%; height: 9px; border-radius: 5px; background: linear-gradient(180deg, var(--aluminium), var(--aluminium-shade) 52%, var(--aluminium)); box-shadow: 0 1px 2px rgba(35, 38, 31, .2); }
.arm-assembly::after { content: ""; position: absolute; left: 0; top: 0; width: 100%; height: 1px; background: rgba(217, 218, 213, .75); }
.arm-hitline { position: absolute; left: 0; top: -14px; width: 100%; height: 28px; border: 0; padding: 0; background: transparent; cursor: grab; pointer-events: auto; touch-action: none; }
.arm-weight, .arm-pivot { position: absolute; left: 0; top: 0; border-radius: 50%; transform-origin: 0 0; }
.arm-weight { width: 34px; height: 34px; border: 3px solid var(--aluminium); background: var(--aluminium-shade); box-shadow: inset 0 0 0 2px rgba(35, 38, 31, .15); transition: transform 240ms var(--ease-out); }
.arm-pivot { width: 30px; height: 30px; border: 4px solid var(--ink); background: var(--aluminium-shade); }
.stylus-group { position: absolute; left: 0; top: 0; width: 1px; height: 1px; transform-origin: 0 0; transition: transform 240ms var(--ease-out); pointer-events: none; }
.stylus-head { position: absolute; left: -10px; top: -10px; width: 20px; height: 20px; border: 2px solid var(--ink); border-radius: 50%; background: var(--aluminium); }
.stylus-head.lifted { background: var(--aluminium-shade); }
.stylus-hit { position: absolute; left: -22px; top: -22px; width: 44px; height: 44px; border: 0; border-radius: 50%; padding: 0; background: transparent; cursor: grab; pointer-events: auto; touch-action: none; }
.stylus-hit:focus-visible { outline: 2px solid var(--label); }
.tonearm-svg.arm-direct .arm-assembly, .tonearm-svg.arm-direct .stylus-group, .tonearm-svg.arm-direct .arm-weight { transition: none; }
.control-deck { right: 3.4%; bottom: 5%; width: 37%; gap: 8px; }
.display-window { min-height: 76px; padding: 9px 11px; border: 1px solid var(--aluminium-shade); background: var(--label); box-shadow: inset 0 1px rgba(217, 218, 213, .16); color: var(--aluminium); }
.display-top { color: rgba(217, 218, 213, .78); font: .75rem/1.2 var(--sans); letter-spacing: 0; text-transform: none; }
.display-track { margin: 5px 0 2px; color: var(--aluminium); font: 1rem/1.25 var(--sans); font-variant-numeric: tabular-nums; }
.display-time { color: var(--aluminium); font: .9rem var(--sans); font-variant-numeric: tabular-nums; letter-spacing: 0; }
.plinth-controls { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) auto; gap: 6px; }
.machine-button { min-height: 38px; padding: 6px 9px; border: 1px solid var(--aluminium-shade); border-radius: 4px; color: var(--ink); background: linear-gradient(180deg, var(--aluminium), var(--wall)); font: .86rem var(--sans); letter-spacing: 0; text-transform: none; box-shadow: none; cursor: pointer; }
.machine-button.primary { color: var(--ink); background: var(--aluminium); font-weight: 600; }
.machine-button:active, .sleeve-play:active, .load-single:active, .mixer-controls button:active { transform: scale(.97); }
.speed-button { min-width: 48px; font-variant-numeric: tabular-nums; }
.power-cluster { color: var(--ink); font: .82rem var(--sans); letter-spacing: 0; }
.power-led { background: var(--aluminium-shade); box-shadow: inset 0 0 0 1px rgba(35, 38, 31, .2); }
.power-led.is-on, .power-led.is-standby { background: var(--signal); box-shadow: 0 0 0 3px rgba(69, 209, 110, .18); }
.power-led.is-on { animation: none; }
.power-led.is-standby { animation: standby-breathe 3.2s ease-in-out infinite; }
@keyframes standby-breathe { 0%, 100% { opacity: .4; } 50% { opacity: .95; } }
.volume-row { color: var(--ink); font: .85rem var(--sans); letter-spacing: 0; text-transform: none; }
.volume-knob { border-color: var(--aluminium-shade); background: radial-gradient(circle at 34% 28%, var(--aluminium) 0 2%, transparent 3%), repeating-conic-gradient(from 4deg, var(--aluminium-shade) 0deg 1deg, transparent 1deg 12deg), radial-gradient(circle, var(--aluminium) 0 46%, var(--aluminium-shade) 48% 68%, var(--aluminium) 70% 73%, var(--aluminium-shade) 76%); box-shadow: inset 0 1px rgba(217, 218, 213, .6); }
.volume-knob::after { background: var(--label); box-shadow: none; }
.return-album { width: 100%; }
.sleeve { padding: 0; color: var(--ink); background: transparent; box-shadow: none; overflow: visible; }
.sleeve::before, .sleeve-head, .sleeve-title { display: none; }
.sleeve-list { list-style: none; margin: 0; padding: 0; border: 0; }
.sleeve-entry { border-bottom: 1px solid rgba(35, 38, 31, .18); }
.sleeve-track { display: grid; grid-template-columns: 2rem minmax(0, 1fr) auto; gap: 12px; padding: 12px 0; color: var(--ink); background: transparent; cursor: pointer; }
.sleeve-number { color: var(--label); font: 1rem var(--sans); font-variant-numeric: tabular-nums; }
.sleeve-title-text { color: var(--ink); font: 600 clamp(1rem, 1.3vw, 1.2rem)/1.35 var(--serif); }
.sleeve-duration { color: var(--ink); font: .95rem var(--sans); font-variant-numeric: tabular-nums; }
.sleeve-track.is-current { background: rgba(47, 93, 74, .08); }
.sleeve-track.is-highlight { background: rgba(47, 93, 74, .05); }
.sleeve-play { margin-top: 16px; padding: 8px 0; border: 0; border-bottom: 1px solid var(--label); color: var(--label); background: transparent; font: .95rem var(--sans); text-transform: none; cursor: pointer; }
.library { margin-top: clamp(36px, 6vw, 76px); }
.library-header { display: block; margin-bottom: 16px; padding: 0; border: 0; }
.library-header h2 { margin: 0; color: var(--ink); font: 500 clamp(1.7rem, 3vw, 2.4rem)/1.1 var(--serif); }
.library-kicker, .section-count, .take-count, .take-kicker, .library-intro, .gesture-note, .sleeve-kicker, .sleeve-mark, .sleeve-title, .key-hint { display: none; }
.library-section { display: block; margin: 0; border-top: 1px solid rgba(35, 38, 31, .24); }
.library-section:last-child { border-bottom: 1px solid rgba(35, 38, 31, .24); }
.library-section > summary { display: list-item; gap: 0; border: 0; padding: 13px 0; color: var(--ink); font: 600 1.15rem/1.3 var(--serif); cursor: pointer; }
.library-section > summary::marker { color: var(--label); }
.library-takes { padding: 0 0 8px clamp(10px, 2vw, 24px); }
.library-take { padding: 9px 0 14px; border-bottom: 1px solid rgba(35, 38, 31, .16); }
.take-heading { display: block; margin: 0 0 8px; color: var(--ink); font: 500 1rem/1.3 var(--serif); }
.library-mix { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 7px 12px; align-items: center; margin: 10px 0 14px; }
.mix-heading { display: flex; justify-content: space-between; align-items: center; gap: 10px; grid-column: 1 / -1; color: var(--ink); font: .95rem/1.35 var(--sans); }
.library-mix audio { display: block; grid-column: 1 / -1; width: 100%; max-width: 680px; height: 36px; margin: 0; }
.file-path { grid-column: 1 / -1; margin: 0; color: rgba(35, 38, 31, .7); font: .82rem/1.4 var(--sans); overflow-wrap: anywhere; }
.load-single { padding: 6px 9px; border: 1px solid var(--aluminium-shade); border-radius: 3px; background: transparent; color: var(--label); font: .86rem var(--sans); cursor: pointer; }
.stem-panel { margin: 7px 0 0; border-top: 1px solid rgba(35, 38, 31, .18); border-bottom: 1px solid rgba(35, 38, 31, .18); }
.stem-panel summary { padding: 9px 0; color: var(--ink); font: .9rem var(--sans); letter-spacing: 0; text-transform: none; cursor: pointer; }
.mixer-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; padding: 7px 0; }
.mixer-controls button { border: 1px solid var(--aluminium-shade); border-radius: 3px; padding: 6px 9px; color: var(--ink); background: var(--aluminium); font: .82rem var(--sans); cursor: pointer; }
.shared-seek-label { flex: 1 1 230px; color: var(--ink); font: .83rem var(--sans); }
.shared-seek, .volume input { width: 100%; vertical-align: middle; accent-color: var(--label); }
.mixer-time { color: var(--ink); font: .85rem var(--sans); font-variant-numeric: tabular-nums; }
.mixer-note { display: none; }
.stem-row { display: grid; grid-template-columns: minmax(140px, 1fr) auto auto minmax(120px, 180px); align-items: center; gap: 7px 12px; padding: 8px 0; border-top: 1px solid rgba(35, 38, 31, .15); }
.stem-row audio { display: none; }
.stem-name { color: var(--ink); font: .86rem var(--sans); overflow-wrap: anywhere; }
.toggle, .volume { color: var(--ink); font: .8rem var(--sans); white-space: nowrap; }
.volume input { width: 90px; }
.stem-row .file-path { grid-column: 1 / -1; margin-top: 0; }
.solo[aria-pressed="true"] { color: var(--label); border-color: var(--label); }
.warning { margin: 0 0 20px; padding: 10px 12px; color: var(--ink); border-left: 2px solid var(--label); background: rgba(47, 93, 74, .08); }
.warning ul { margin: 5px 0 0; padding-left: 1.25rem; }
.lp-media { position: fixed; width: 1px; height: 1px; opacity: 0; overflow: hidden; pointer-events: none; left: -10px; top: -10px; }
#selftest { white-space: pre-wrap; margin: 20px; padding: 12px; background: var(--aluminium); color: var(--label); font: 13px var(--sans); }
button { -webkit-tap-highlight-color: transparent; transition: transform 120ms var(--ease-out); }
button:active:not(:focus-visible) { transform: scale(.97); }
.track-pin:active:not(:focus-visible) { transform: translate(-50%, -50%) scale(.97); }
.track-pin:focus-visible::before { outline: 2px solid var(--label); outline-offset: 3px; }
.sleeve-track:focus-visible { outline-offset: 2px; }
.volume-knob:focus-visible { outline: 2px solid var(--label); outline-offset: 4px; }
@media (hover: hover) and (pointer: fine) {
  .machine-button:hover, .mixer-controls button:hover { background-color: rgba(47, 93, 74, .08); }
  .load-single:hover, .sleeve-play:hover { background-color: rgba(47, 93, 74, .08); }
  .sleeve-track:hover { background: rgba(47, 93, 74, .05); }
}
@media (min-width: 701px) {
  .hero-grid { grid-template-columns: minmax(0, 1.15fr) minmax(250px, .85fr); }
}
@media (max-width: 700px) {
  .room-shell { padding: 16px 12px 38px; }
  .room-header { margin-bottom: 20px; }
  .room-title h1 { font-size: clamp(2rem, 7vw, 2.5rem); }
  .hero-grid { grid-template-columns: minmax(0, 1fr); gap: 24px; padding: 0 0 40px; }
  .plinth { display: flex; flex-direction: column; gap: 9px; aspect-ratio: auto; overflow: visible; padding: 0; border: 0; border-radius: 0; background: transparent; box-shadow: none; }
  .plinth::before, .plinth::after { display: none; }
  .record-stage { position: relative; inset: auto; width: 100%; aspect-ratio: 1; overflow: hidden; border: 1px solid var(--aluminium-shade); border-radius: 7px; background: repeating-linear-gradient(90deg, rgba(35, 38, 31, .035) 0 1px, transparent 1px 3px), linear-gradient(135deg, var(--aluminium), var(--aluminium-shade)); box-shadow: 0 6px 12px rgba(35, 38, 31, .12); }
  .record-stage::before, .record-stage::after { display: none; }
  .platter { left: 7%; top: 7%; width: 86%; }
  .control-deck { position: relative; right: auto; bottom: auto; width: 100%; grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr); gap: 8px; padding: 9px; border: 1px solid var(--aluminium-shade); border-radius: 5px; background: var(--aluminium); }
  .display-window { grid-column: 2; grid-row: 1 / 3; min-width: 0; min-height: 0; padding: 8px; }
  .display-top { flex-direction: column; align-items: flex-start; gap: 3px; }
  .display-track { font-size: .92rem; white-space: normal; overflow-wrap: anywhere; }
  .display-time { font-size: clamp(.72rem, 2.4vw, .9rem); white-space: nowrap; }
  .plinth-controls { grid-column: 1; grid-row: 1; grid-template-columns: 1fr 1fr; gap: 5px; }
  .power-cluster { grid-column: 1 / -1; }
  .volume-row { grid-column: 1; grid-row: 2; }
  .return-album { grid-column: 1 / -1; }
  .machine-button { min-height: 38px; padding: 5px; font-size: .82rem; }
  .speed-button { min-width: 0; }
  .volume-knob { width: 36px; height: 36px; }
  .volume-knob::after { height: 9px; margin-top: -12px; transform-origin: 50% 15px; }
  .sleeve-track { grid-template-columns: 1.8rem minmax(0, 1fr) auto; gap: 9px; padding: 11px 0; }
  .stem-row { grid-template-columns: 1fr auto; }
  .stem-row .volume { grid-column: 1 / -1; }
  .stem-row .file-path { grid-column: 1 / -1; }
}
@media (max-width: 520px) {
  .room-shell { max-width: 420px; margin-left: 0; margin-right: 0; }
}
@media (prefers-reduced-motion: reduce) {
  .power-led.is-standby { animation: none; opacity: .72; }
  .arm-assembly, .stylus-group { transition: none !important; }
  button { transition: none; }
}
@media (prefers-reduced-motion: no-preference) {
  .power-led.is-standby { animation: standby-breathe 3.2s ease-in-out infinite; }
}
</style>
</head>
<body>
<div class="room-shell">
  <header class="room-header">
    <div class="room-title">
      <h1>기계가 아닙니다</h1>
    </div>
  </header>
  __WARNING__
  <main>
    <section class="hero-grid" aria-label="앨범 턴테이블과 트랙 목록">
      <div class="machine-column">
        <div class="plinth" id="plinth">
          <div class="record-stage" id="record-stage">
            <div class="platter" id="platter">
              <div class="platter-metal"></div>
              <div class="vinyl-disc" id="record" role="group" tabindex="0" aria-label="레코드. 스페이스로 재생, 왼쪽과 오른쪽 화살표로 탐색, 숫자 1부터 9로 곡 선택">
                <div class="record-label" id="record-label">
                  <span class="label-side" id="label-side">Side A</span>
                  <strong class="label-title" id="label-title">기계가 아닙니다</strong>
                  <span class="spindle"></span>
                  <span class="label-year">2026</span>
                </div>
              </div>
              <div class="record-overlay" id="record-overlay">
                <div class="record-sheen" id="record-sheen"></div>
                <div class="record-track-rings" id="track-rings"></div>
                <div class="record-pins" id="track-pins"></div>
              </div>
            </div>
            <div class="tonearm-svg arm-direct" id="tonearm-svg" aria-label="드래그할 수 있는 톤암">
              <div id="arm-assembly" class="arm-assembly">
                <div id="arm-hitline" class="arm-hitline" tabindex="0" role="slider" aria-label="톤암. 왼쪽과 오른쪽 화살표로 5초 탐색" aria-valuemin="0" aria-valuemax="0" aria-valuenow="0"></div>
              </div>
              <div id="arm-weight" class="arm-weight"></div>
              <div id="arm-pivot" class="arm-pivot"></div>
              <div id="stylus-group" class="stylus-group">
                <div id="stylus-head" class="stylus-head"></div>
                <button id="stylus-hit" class="stylus-hit" type="button" tabindex="0" aria-label="스타일러스를 드래그해 위치를 옮긴다."></button>
              </div>
            </div>
          </div>
          <div class="control-deck">
            <div class="display-window">
              <div class="display-top"><span id="side-position">0%</span><span id="power-state">모터 꺼짐</span></div>
              <strong class="display-track" id="current-track" aria-live="polite">대표 음원을 불러오는 중</strong>
              <span class="display-time" id="timecode">00:00 / 00:00</span>
            </div>
            <div class="plinth-controls">
              <button type="button" class="machine-button primary" id="motor-toggle" title="모터 켜기 또는 끄기">모터 켜기</button>
              <button type="button" class="machine-button" id="play-pause" title="재생 또는 일시정지 (Space)">재생</button>
              <button type="button" class="machine-button speed-button" id="speed-toggle" aria-label="회전 속도" title="회전 속도 바꾸기">33⅓</button>
              <div class="power-cluster"><span class="power-led" id="power-led"></span><span>전원</span></div>
            </div>
            <div class="volume-row">
              <span>볼륨 <span id="volume-value">82</span>%</span>
              <div class="volume-knob" id="volume-knob" role="slider" tabindex="0" aria-label="볼륨. 위아래 화살표로 조절" title="위아래 화살표로 조절" aria-valuemin="0" aria-valuemax="100" aria-valuenow="82"></div>
            </div>
            <button type="button" class="machine-button return-album" id="return-album">앨범으로 돌아가기</button>
          </div>
        </div>
      </div>
      <aside class="sleeve" aria-label="트랙 목록">
        <ol class="sleeve-list" id="sleeve-tracklist">__TRACK_ROWS__</ol>
        <button type="button" class="sleeve-play" id="album-play" title="앨범 순서 재생">앨범 순서 재생</button>
      </aside>
    </section>
    <section class="library" aria-label="음원 보관함">
      <header class="library-header">
        <h2>음원 보관함</h2>
      </header>
      <div class="library-body">__LIBRARY__</div>
    </section>
  </main>
</div>
<div class="lp-media" id="lp-media" aria-hidden="true">__LP_MEDIA__<audio id="single-player" preload="none"></audio></div>
<pre id="selftest" hidden></pre>
<script>
const selftestMode = location.hash === "#selftest";
const PIN_FAN_START = 36;
const PIN_FAN_STEP = 36;
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const albumTracks = [...document.querySelectorAll(".lp-metadata-track")].map((audio, index) => ({
  audio,
  index,
  number: audio.dataset.number || String(index + 1),
  title: audio.dataset.title || "",
  path: audio.dataset.path || "",
  duration: 0,
  offset: 0
}));
const singleAudio = document.getElementById("single-player");
const record = document.getElementById("record");
const platter = document.getElementById("platter");
const plinth = document.getElementById("plinth");
const pinLayer = document.getElementById("track-pins");
const ringLayer = document.getElementById("track-rings");
const armSvg = document.getElementById("tonearm-svg");
const trackRows = [...document.querySelectorAll(".sleeve-track")];
const timecode = document.getElementById("timecode");
const currentTrackLabel = document.getElementById("current-track");
const sidePosition = document.getElementById("side-position");
const powerLed = document.getElementById("power-led");
const powerState = document.getElementById("power-state");
const motorButton = document.getElementById("motor-toggle");
const playPauseButton = document.getElementById("play-pause");
const speedButton = document.getElementById("speed-toggle");
const returnButton = document.getElementById("return-album");
const volumeValueDisplay = document.getElementById("volume-value");
const numberOfTracks = albumTracks.length;
const outerRadiusPct = 44.5;
const innerRadiusPct = 21.3;
const grooveOuterRatio = .89;
const grooveInnerRatio = .426;
const grooveAngle = -11.25 * Math.PI / 180;
const nominalAngularSpeed33 = 200;
const selftestOutput = document.getElementById("selftest");

let totalDuration = 0;
let timelineReady = false;
let currentTrackIndex = 0;
let albumPosition = 0;
let singleMode = false;
let singleTitle = "";
let savedAlbumPosition = 0;
let motorOn = false;
let motorStartedAt = 0;
let braking = false;
let brakeStartedAt = 0;
let brakeStartRate = 1;
let brakeStartVelocity = 0;
let rotationAngle = 0;
let rotationVelocity = 0;
let inertia = false;
let inertiaStartedAt = 0;
let inertiaVelocity = 0;
let inertiaDirection = 1;
let recordDragging = false;
let lastPointerAngle = 0;
let lastPointerTime = 0;
let dragAngularVelocity = 0;
let dragSamples = [];
let volumeValue = 0.82;
let rpmMode = 33;
let armDragging = false;
let armDropPoint = null;
let armInstant = false;
let armInstantFrame = 0;
let armReady = false;
let lastFrameTime = performance.now();
let singleStartedAt = 0;
let previousMotorBeforeSingle = false;
let previousRpmBeforeSingle = 33;
let selftestFinished = false;
const mixerSyncTimers = [];

function formatTime(seconds) {
  if (!Number.isFinite(seconds)) return "00:00";
  const total = Math.max(0, Math.floor(seconds));
  return String(Math.floor(total / 60)).padStart(2, "0") + ":" + String(total % 60).padStart(2, "0");
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function speedMultiplier() {
  return rpmMode === 45 ? 1.35 : 1;
}

function activeAudio() {
  return singleMode ? singleAudio : albumTracks[currentTrackIndex]?.audio;
}

function positionNow() {
  if (singleMode) return Number.isFinite(singleAudio.currentTime) ? singleAudio.currentTime : 0;
  const track = albumTracks[currentTrackIndex];
  if (!track) return albumPosition;
  const local = Number.isFinite(track.audio.currentTime) ? track.audio.currentTime : 0;
  albumPosition = clamp(track.offset + local, 0, Math.max(0, totalDuration));
  return albumPosition;
}

function formatTrackLabel(index) {
  const track = albumTracks[index];
  if (!track) return "대표 음원을 불러오는 중";
  return track.title;
}

function setActiveVolumes() {
  for (const track of albumTracks) track.audio.volume = volumeValue;
  singleAudio.volume = volumeValue;
}

function updatePowerState() {
  const audio = activeAudio();
  const playing = !!audio && !audio.paused && !audio.ended;
  powerLed.classList.toggle("is-on", motorOn);
  powerLed.classList.toggle("is-standby", (timelineReady || singleMode) && !motorOn);
  powerState.textContent = motorOn ? "모터 켜짐" : (inertia ? "회전 중" : "모터 꺼짐");
  motorButton.textContent = motorOn ? "모터 끄기" : "모터 켜기";
  playPauseButton.textContent = playing ? "일시정지" : "재생";
}

function updateSelectedTrack() {
  trackRows.forEach((row, index) => row.classList.toggle("is-current", !singleMode && index === currentTrackIndex));
  document.querySelectorAll(".track-pin").forEach((pin, index) => pin.classList.toggle("is-current", !singleMode && index === currentTrackIndex));
  document.querySelectorAll(".track-ring").forEach((ring, index) => ring.classList.toggle("is-current", !singleMode && index === currentTrackIndex));
}

function updateTonearm() {
  if (!timelineReady || !albumTracks.length) return;
  const position = singleMode
    ? (Number.isFinite(singleAudio.duration) && singleAudio.duration > 0 ? singleAudio.currentTime / singleAudio.duration * totalDuration : 0)
    : positionNow();
  const fraction = clamp(position / totalDuration, 0, 1);
  const recordRect = record.getBoundingClientRect();
  const stageRect = document.getElementById("record-stage").getBoundingClientRect();
  const radius = recordRect.width / 2 * (grooveOuterRatio - fraction * (grooveOuterRatio - grooveInnerRatio));
  window.currentGrooveRadius = radius;
  const centerX = recordRect.left + recordRect.width / 2;
  const centerY = recordRect.top + recordRect.height / 2;
  const x = centerX + Math.cos(grooveAngle) * radius;
  const y = centerY + Math.sin(grooveAngle) * radius;
  const mobile = window.matchMedia("(max-width: 700px)").matches;
  const pivotX = stageRect.width * (mobile ? .9 : .744);
  const pivotY = stageRect.height * (mobile ? .12 : .123);
  const targetX = x - stageRect.left;
  const targetY = y - stageRect.top;
  const localX = targetX - pivotX;
  const localY = targetY - pivotY;
  const length = Math.hypot(localX, localY) || 1;
  const angle = Math.atan2(localY, localX) * 180 / Math.PI;
  document.getElementById("arm-assembly").style.transform =
    `translate(${pivotX}px, ${pivotY}px) rotate(${angle}deg) scaleX(${length})`;
  document.getElementById("stylus-group").style.transform =
    `translate(${targetX}px, ${targetY}px)`;
  const weight = document.getElementById("arm-weight");
  weight.style.transform =
    `translate(${(pivotX - localX / length * 28 - 17).toFixed(2)}px, ${(pivotY - localY / length * 28 - 17).toFixed(2)}px)`;
  const pivotDot = document.getElementById("arm-pivot");
  pivotDot.style.transform = `translate(${(pivotX - 15).toFixed(2)}px, ${(pivotY - 15).toFixed(2)}px)`;
  armSvg.classList.toggle("arm-direct", reducedMotion || armDragging || recordDragging || armInstant || !armReady);
  armReady = true;
  document.getElementById("arm-hitline").setAttribute("aria-valuenow", position.toFixed(1));
  window.currentTonearmAngle = angle;
  window.currentArmGeometry = { pivotX: stageRect.left + pivotX, pivotY: stageRect.top + pivotY, targetX: x, targetY: y, length, angle };
}

function updateDisplay() {
  const audio = activeAudio();
  if (singleMode) {
    const duration = Number.isFinite(singleAudio.duration) ? singleAudio.duration : 0;
    const current = Number.isFinite(singleAudio.currentTime) ? singleAudio.currentTime : 0;
    currentTrackLabel.textContent = singleTitle || "음원";
    timecode.textContent = formatTime(current) + " / " + formatTime(duration);
    sidePosition.textContent = "싱글 " + (duration ? Math.round(current / duration * 100) : 0) + "%";
  } else {
    const track = albumTracks[currentTrackIndex];
    const current = audio && Number.isFinite(audio.currentTime) ? audio.currentTime : 0;
    currentTrackLabel.textContent = formatTrackLabel(currentTrackIndex);
    timecode.textContent = formatTime(current) + " / " + formatTime(track ? track.duration : 0);
    const groove = totalDuration ? Math.round(positionNow() / totalDuration * 100) : 0;
    sidePosition.textContent = String(groove) + "%";
  }
  updateSelectedTrack();
  updatePowerState();
  updateTonearm();
}

function updateRecordVisual() {
  record.style.transform = "rotate(" + rotationAngle.toFixed(3) + "deg)";
}

function setAlbumPosition(position, playAfter = false) {
  if (!timelineReady || !albumTracks.length) return;
  const safePosition = clamp(position, 0, Math.max(0, totalDuration - 0.01));
  let index = albumTracks.length - 1;
  for (let i = 0; i < albumTracks.length; i++) {
    const end = albumTracks[i].offset + albumTracks[i].duration;
    if (safePosition < end || i === albumTracks.length - 1) {
      index = i;
      break;
    }
  }
  const track = albumTracks[index];
  const nextLocal = clamp(safePosition - track.offset, 0, Math.max(0, track.duration - 0.02));
  if (singleMode) return;
  if (index !== currentTrackIndex) {
    for (const candidate of albumTracks) {
      if (candidate !== track) candidate.audio.pause();
    }
    currentTrackIndex = index;
  }
  albumPosition = safePosition;
  if (track.audio.readyState >= 1) {
    try { track.audio.currentTime = nextLocal; } catch (_) {}
  } else {
    track.audio.addEventListener("loadedmetadata", () => {
      try { track.audio.currentTime = nextLocal; } catch (_) {}
      if (playAfter) startMotor();
    }, { once: true });
  }
  updateDisplay();
  if (playAfter) startMotor();
}

function setSinglePosition(position) {
  if (!singleMode) return;
  const duration = Number.isFinite(singleAudio.duration) ? singleAudio.duration : 0;
  if (singleAudio.readyState >= 1) {
    try { singleAudio.currentTime = clamp(position, 0, Math.max(0, duration - 0.02)); } catch (_) {}
  }
  updateDisplay();
}

function startMotor() {
  if (!singleMode && !timelineReady) return;
  const wasOn = motorOn;
  motorOn = true;
  braking = false;
  inertia = false;
  motorStartedAt = performance.now() - (wasOn || reducedMotion ? 800 : 0);
  const audio = activeAudio();
  if (audio) {
    audio.volume = volumeValue;
    audio.playbackRate = wasOn || reducedMotion ? speedMultiplier() : speedMultiplier() * 0.5;
    audio.play().catch(() => {});
  }
  updateDisplay();
}

function pausePlayback() {
  const audio = activeAudio();
  if (audio) audio.pause();
  updateDisplay();
}

function togglePlayPause() {
  const audio = activeAudio();
  if (audio && !audio.paused) {
    pausePlayback();
  } else {
    if (motorOn) {
      audio?.play().catch(() => {});
      updateDisplay();
    } else {
      startMotor();
    }
  }
}

function stopMotor() {
  const audio = activeAudio();
  if (!motorOn && !inertia) {
    if (audio) audio.pause();
    updateDisplay();
    return;
  }
  braking = true;
  brakeStartedAt = performance.now();
  brakeStartRate = audio ? audio.playbackRate : speedMultiplier();
  brakeStartVelocity = rotationVelocity;
  motorOn = false;
  inertia = false;
  updateDisplay();
}

function toggleMotor() {
  if (motorOn || inertia || braking) stopMotor();
  else startMotor();
}

function setSpeed(mode) {
  rpmMode = mode;
  speedButton.textContent = mode === 45 ? "45" : "33⅓";
  speedButton.setAttribute("aria-pressed", mode === 45 ? "true" : "false");
  speedButton.setAttribute("aria-label", "회전 속도 " + (mode === 45 ? "45" : "33⅓"));
  const audio = activeAudio();
  if (audio && motorOn) audio.playbackRate = speedMultiplier();
}

function scrubByDelta(deltaDegrees, elapsedSeconds, fromPointer = false) {
  if (!deltaDegrees || !elapsedSeconds) return { before: positionNow(), after: positionNow() };
  const before = positionNow();
  const secondsPerRevolution = 1.8 / speedMultiplier();
  const range = singleMode ? (Number.isFinite(singleAudio.duration) ? singleAudio.duration : 0) : totalDuration;
  const after = clamp(before + deltaDegrees / 360 * secondsPerRevolution, 0, range);
  rotationAngle += deltaDegrees;
  if (singleMode) setSinglePosition(after);
  else setAlbumPosition(after, false);
  const nominalAngularSpeed = nominalAngularSpeed33 * speedMultiplier();
  const rate = clamp(Math.abs(deltaDegrees / elapsedSeconds) / nominalAngularSpeed * speedMultiplier(), 0.25, 4);
  const audio = activeAudio();
  if (audio) {
    audio.playbackRate = rate;
    if (!selftestMode && (deltaDegrees > 0 || motorOn)) audio.play().catch(() => {});
    if (deltaDegrees < 0 && !motorOn) audio.pause();
  }
  updateRecordVisual();
  updateDisplay();
  return { before, after };
}

function freezeTonearm() {
  if (armInstantFrame) cancelAnimationFrame(armInstantFrame);
  armInstantFrame = 0;
  armInstant = false;
  for (const element of [document.getElementById("arm-assembly"), document.getElementById("stylus-group"), document.getElementById("arm-weight")]) {
    const presentation = getComputedStyle(element).transform;
    if (presentation !== "none") {
      const matrix = new DOMMatrix(presentation);
      element.setAttribute("transform", `matrix(${matrix.a} ${matrix.b} ${matrix.c} ${matrix.d} ${matrix.e} ${matrix.f})`);
    }
  }
  armSvg.classList.add("arm-direct");
}

function makeArmInstant() {
  armInstant = true;
  if (armInstantFrame) cancelAnimationFrame(armInstantFrame);
  armInstantFrame = requestAnimationFrame(() => {
    armInstant = false;
    armInstantFrame = 0;
    if (timelineReady) updateTonearm();
  });
}

function goToTrack(index, play = true, instantArm = false) {
  if (!timelineReady || index < 0 || index >= albumTracks.length) return;
  if (singleMode) returnToAlbum(false);
  if (instantArm) makeArmInstant();
  setAlbumPosition(albumTracks[index].offset, false);
  if (play) startMotor();
}

function rebuildTimeline() {
  if (!albumTracks.length || albumTracks.some(track => !(track.duration > 0))) return;
  let offset = 0;
  for (const track of albumTracks) {
    track.offset = offset;
    offset += track.duration;
  }
  totalDuration = offset;
  timelineReady = true;
  const armHitline = document.getElementById("arm-hitline");
  armHitline.setAttribute("aria-valuemin", "0");
  armHitline.setAttribute("aria-valuemax", String(totalDuration));
  ringLayer.replaceChildren();
  pinLayer.replaceChildren();
  const cueLineAngleDegrees = grooveAngle * 180 / Math.PI + 28;
  albumTracks.forEach((track, index) => {
    const fraction = totalDuration ? track.offset / totalDuration : 0;
    const radius = outerRadiusPct - fraction * (outerRadiusPct - innerRadiusPct);
    const angleDegrees = cueLineAngleDegrees + PIN_FAN_START + index * PIN_FAN_STEP;
    const angle = angleDegrees * Math.PI / 180;
    const x = 50 + radius * Math.cos(angle);
    const y = 50 + radius * Math.sin(angle);
    const ring = document.createElement("span");
    ring.className = "track-ring";
    ring.dataset.trackIndex = String(index);
    ring.dataset.radius = radius.toFixed(4);
    ring.style.setProperty("--diameter", (radius * 2).toFixed(4) + "%");
    ringLayer.appendChild(ring);

    const pin = document.createElement("button");
    pin.type = "button";
    pin.className = "track-pin";
    pin.dataset.trackIndex = String(index);
    pin.dataset.num = String(index + 1);
    pin.dataset.radius = radius.toFixed(4);
    pin.dataset.angle = angleDegrees.toFixed(4);
    pin.style.setProperty("--pin-x", x.toFixed(4) + "%");
    pin.style.setProperty("--pin-y", y.toFixed(4) + "%");
    const label = (index + 1) + "번 " + track.title;
    const tooltip = label + ", " + formatTime(track.duration);
    pin.title = tooltip;
    pin.setAttribute("aria-label", tooltip);
    pin.innerHTML = '<span class="sr-only">' + escapeText(label) + '</span>';
    const highlightPin = value => {
      const ring = ringLayer.querySelector(`[data-track-index="${index}"]`);
      if (ring) ring.classList.toggle("is-highlight", value);
      pin.classList.toggle("is-highlight", value);
    };
    pin.addEventListener("pointerenter", event => { if (event.pointerType === "mouse") highlightPin(true); });
    pin.addEventListener("pointerleave", event => { if (event.pointerType === "mouse") highlightPin(false); });
    pin.addEventListener("focus", () => highlightPin(true));
    pin.addEventListener("blur", () => highlightPin(false));
    pin.addEventListener("click", event => {
      event.stopPropagation();
      goToTrack(index, true, event.detail === 0 && !selftestMode);
    });
    pinLayer.appendChild(pin);
    const row = trackRows[index];
    if (row) {
      const duration = row.querySelector("[data-duration]");
      if (duration) duration.textContent = formatTime(track.duration);
    }
  });
  document.getElementById("label-title").textContent = "기계가 아닙니다";
  updateDisplay();
}

function escapeText(value) {
  return String(value).replace(/[&<>"']/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[character]);
}

for (const track of albumTracks) {
  track.audio.addEventListener("loadedmetadata", () => {
    track.duration = Number.isFinite(track.audio.duration) ? track.audio.duration : 0;
    rebuildTimeline();
  });
  track.audio.addEventListener("error", () => {
    track.duration = 0;
    updateDisplay();
  });
  track.audio.addEventListener("timeupdate", updateDisplay);
  track.audio.addEventListener("ended", () => {
    if (singleMode || currentTrackIndex !== track.index) return;
    if (track.index < albumTracks.length - 1) {
      setAlbumPosition(albumTracks[track.index + 1].offset, true);
    } else {
      motorOn = false;
      braking = false;
      updateDisplay();
    }
  });
}
for (const eventName of ["loadedmetadata", "timeupdate", "play", "pause", "ended"]) {
  singleAudio.addEventListener(eventName, () => {
    if (eventName === "ended") motorOn = false;
    updateDisplay();
  });
}

trackRows.forEach((row, index) => {
  const highlight = value => {
    document.querySelectorAll(".track-pin, .track-ring").forEach(node => {
      node.classList.toggle("is-highlight", value && Number(node.dataset.trackIndex) === index);
    });
  };
  row.addEventListener("pointerenter", event => { if (event.pointerType === "mouse") highlight(true); });
  row.addEventListener("pointerleave", event => { if (event.pointerType === "mouse") highlight(false); });
  row.addEventListener("focus", () => highlight(true));
  row.addEventListener("blur", () => highlight(false));
  row.addEventListener("click", event => goToTrack(index, true, event.detail === 0));
});

const tracklist = document.getElementById("sleeve-tracklist");
tracklist.addEventListener("pointerover", event => {
  if (event.pointerType !== "mouse") return;
  const row = event.target.closest(".sleeve-track");
  if (!row) return;
  const index = Number(row.dataset.trackIndex);
  document.querySelectorAll(".track-pin, .track-ring").forEach(node => node.classList.toggle("is-highlight", Number(node.dataset.trackIndex) === index));
});
tracklist.addEventListener("pointerout", event => {
  if (event.pointerType !== "mouse") return;
  if (event.relatedTarget && event.currentTarget.contains(event.relatedTarget)) return;
  document.querySelectorAll(".track-pin, .track-ring").forEach(node => node.classList.remove("is-highlight"));
});

function returnToAlbum(resume = true) {
  if (!singleMode) return;
  singleAudio.pause();
  singleAudio.removeAttribute("src");
  singleAudio.load();
  singleMode = false;
  plinth.classList.remove("single-mode");
  document.getElementById("label-title").textContent = "기계가 아닙니다";
  document.getElementById("label-side").textContent = "Side A";
  setSpeed(previousRpmBeforeSingle);
  motorOn = false;
  braking = false;
  inertia = false;
  setAlbumPosition(savedAlbumPosition, false);
  if (resume && previousMotorBeforeSingle) startMotor();
  else {
    motorOn = false;
    updateDisplay();
  }
}

document.querySelectorAll(".load-single").forEach(button => {
  button.addEventListener("click", () => {
    savedAlbumPosition = singleMode ? savedAlbumPosition : positionNow();
    previousMotorBeforeSingle = motorOn;
    previousRpmBeforeSingle = rpmMode;
    for (const track of albumTracks) track.audio.pause();
    singleAudio.pause();
    singleMode = true;
    plinth.classList.add("single-mode");
    singleTitle = button.dataset.discTitle || "음원";
    document.getElementById("label-title").textContent = singleTitle;
    document.getElementById("label-side").textContent = "싱글";
    singleAudio.src = button.dataset.src;
    singleAudio.load();
    singleAudio.currentTime = 0;
    setSpeed(45);
    motorOn = false;
    startMotor();
  });
});
returnButton.addEventListener("click", () => returnToAlbum(true));
document.getElementById("album-play").addEventListener("click", () => {
  if (singleMode) returnToAlbum(false);
  if (!motorOn) startMotor();
  else activeAudio()?.play().catch(() => {});
});
motorButton.addEventListener("click", toggleMotor);
playPauseButton.addEventListener("click", togglePlayPause);
speedButton.addEventListener("click", () => setSpeed(rpmMode === 33 ? 45 : 33));
window.addEventListener("resize", () => {
  if (timelineReady) updateDisplay();
});

const volumeKnob = document.getElementById("volume-knob");
function setVolume(value) {
  volumeValue = clamp(value, 0, 1);
  volumeKnob.setAttribute("aria-valuenow", String(Math.round(volumeValue * 100)));
  volumeValueDisplay.textContent = String(Math.round(volumeValue * 100));
  volumeKnob.style.setProperty("--knob-angle", (-135 + volumeValue * 270) + "deg");
  for (const track of albumTracks) track.audio.volume = volumeValue;
  singleAudio.volume = volumeValue;
}
let knobPointerY = null;
volumeKnob.addEventListener("pointerdown", event => {
  knobPointerY = event.clientY;
  volumeKnob.setPointerCapture(event.pointerId);
});
volumeKnob.addEventListener("pointermove", event => {
  if (knobPointerY === null) return;
  const delta = knobPointerY - event.clientY;
  knobPointerY = event.clientY;
  setVolume(volumeValue + delta / 220);
});
volumeKnob.addEventListener("pointerup", () => { knobPointerY = null; });
volumeKnob.addEventListener("pointercancel", () => { knobPointerY = null; });
volumeKnob.addEventListener("wheel", event => {
  event.preventDefault();
  setVolume(volumeValue + (event.deltaY < 0 ? .03 : -.03));
}, { passive: false });
volumeKnob.addEventListener("keydown", event => {
  if (event.key === "ArrowUp" || event.key === "ArrowRight") {
    event.preventDefault(); setVolume(volumeValue + .03);
  } else if (event.key === "ArrowDown" || event.key === "ArrowLeft") {
    event.preventDefault(); setVolume(volumeValue - .03);
  }
});
setVolume(volumeValue);

let lastRecordPointer = null;
function averageRecentAngularVelocity(now) {
  if (dragSamples.length < 2) return dragAngularVelocity;
  const cutoff = now - 80;
  let firstIndex = dragSamples.findIndex(sample => sample.time >= cutoff);
  if (firstIndex < 0) return 0;
  if (firstIndex > 0) firstIndex -= 1;
  const first = dragSamples[firstIndex];
  const last = dragSamples[dragSamples.length - 1];
  const elapsed = (last.time - first.time) / 1000;
  return elapsed > 0 ? (last.angle - first.angle) / elapsed : 0;
}
record.addEventListener("pointerdown", event => {
  if (recordDragging) return;
  if (event.target.closest(".track-pin")) return;
  freezeTonearm();
  inertia = false;
  braking = false;
  recordDragging = true;
  record.classList.add("is-dragging");
  try { record.setPointerCapture(event.pointerId); } catch (_) {}
  const rect = record.getBoundingClientRect();
  lastPointerAngle = Math.atan2(event.clientY - (rect.top + rect.height / 2), event.clientX - (rect.left + rect.width / 2));
  lastPointerTime = performance.now();
  lastRecordPointer = event.pointerId;
  dragAngularVelocity = 0;
  dragSamples = [{ time: lastPointerTime, angle: rotationAngle }];
});
record.addEventListener("pointermove", event => {
  if (!recordDragging || event.pointerId !== lastRecordPointer) return;
  const rect = record.getBoundingClientRect();
  const angle = Math.atan2(event.clientY - (rect.top + rect.height / 2), event.clientX - (rect.left + rect.width / 2));
  let delta = (angle - lastPointerAngle) * 180 / Math.PI;
  if (delta > 180) delta -= 360;
  if (delta < -180) delta += 360;
  const now = performance.now();
  const elapsed = Math.max(.016, (now - lastPointerTime) / 1000);
  if (Math.abs(delta) > .01) {
    scrubByDelta(delta, elapsed, true);
    dragSamples.push({ time: now, angle: rotationAngle });
    while (dragSamples.length > 2 && dragSamples[1].time < now - 120) dragSamples.shift();
    dragAngularVelocity = averageRecentAngularVelocity(now);
  }
  lastPointerAngle = angle;
  lastPointerTime = now;
});
function releaseRecordDrag() {
  if (!recordDragging) return;
  dragAngularVelocity = averageRecentAngularVelocity(performance.now());
  recordDragging = false;
  record.classList.remove("is-dragging");
  if (reducedMotion) {
    inertia = false;
    rotationVelocity = motorOn ? nominalAngularSpeed33 * speedMultiplier() : 0;
    const audio = activeAudio();
    if (audio && !motorOn) audio.pause();
  } else if (Math.abs(dragAngularVelocity) > 8) {
    inertia = true;
    inertiaStartedAt = performance.now();
    inertiaVelocity = Math.abs(dragAngularVelocity);
    inertiaDirection = Math.sign(dragAngularVelocity);
  } else {
    const audio = activeAudio();
    if (audio && !motorOn) audio.pause();
    inertia = false;
  }
  updatePowerState();
}
record.addEventListener("pointerup", releaseRecordDrag);
record.addEventListener("pointercancel", releaseRecordDrag);

function pointFromPointer(event) {
  return { x: event.clientX, y: event.clientY };
}
function setArmDrop(point) {
  const rect = record.getBoundingClientRect();
  const centerX = rect.left + rect.width / 2;
  const centerY = rect.top + rect.height / 2;
  const radius = Math.hypot(point.x - centerX, point.y - centerY);
  const outer = rect.width / 2 * grooveOuterRatio;
  const inner = rect.width / 2 * grooveInnerRatio;
  const fraction = clamp((outer - radius) / (outer - inner), 0, 1);
  armDropPoint = { point, fraction, inside: radius <= rect.width / 2 && radius >= inner - 7 };
  if (singleMode) {
    const duration = Number.isFinite(singleAudio.duration) ? singleAudio.duration : 0;
    setSinglePosition(fraction * duration);
  } else if (timelineReady) {
    setAlbumPosition(fraction * totalDuration, false);
  }
}
function beginArmDrag(event) {
  event.preventDefault();
  event.stopPropagation();
  freezeTonearm();
  armDragging = true;
  armDropPoint = null;
  document.getElementById("stylus-head").classList.remove("lifted");
  const audio = activeAudio();
  if (audio) audio.pause();
  const target = event.currentTarget;
  target.setPointerCapture(event.pointerId);
  setArmDrop(pointFromPointer(event));
}
function moveArmDrag(event) {
  if (!armDragging) return;
  setArmDrop(pointFromPointer(event));
}
function endArmDrag(event) {
  if (!armDragging) return;
  armDragging = false;
  if (armDropPoint && armDropPoint.inside) {
    if (singleMode) {
      startMotor();
    } else {
      setAlbumPosition(armDropPoint.fraction * totalDuration, false);
      startMotor();
    }
    document.getElementById("stylus-head").classList.remove("lifted");
  } else {
    const audio = activeAudio();
    if (audio) audio.pause();
    document.getElementById("stylus-head").classList.add("lifted");
    updateDisplay();
  }
}
for (const armTarget of [document.getElementById("stylus-hit"), document.getElementById("arm-hitline")]) {
  armTarget.addEventListener("pointerdown", beginArmDrag);
  armTarget.addEventListener("pointermove", moveArmDrag);
  armTarget.addEventListener("pointerup", endArmDrag);
  armTarget.addEventListener("pointercancel", endArmDrag);
  armTarget.addEventListener("keydown", event => {
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      const delta = event.key === "ArrowRight" ? 5 : -5;
      makeArmInstant();
      if (singleMode) setSinglePosition(singleAudio.currentTime + delta);
      else setAlbumPosition(positionNow() + delta, false);
    } else if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      togglePlayPause();
    }
  });
}

document.addEventListener("keydown", event => {
  const target = event.target;
  if (target.matches("input, textarea, select, audio, [contenteditable='true'], [role='slider']")) return;
  if (event.code === "Space" && !target.closest("button, summary, [role='button']")) {
    event.preventDefault();
    togglePlayPause();
  } else if ((event.key === "ArrowLeft" || event.key === "ArrowRight") && !target.closest("[role='slider']")) {
    event.preventDefault();
    const delta = event.key === "ArrowLeft" ? -5 : 5;
    makeArmInstant();
    if (singleMode) setSinglePosition(singleAudio.currentTime + delta);
    else setAlbumPosition(positionNow() + delta, false);
  } else if (/^[1-9]$/.test(event.key) && !event.ctrlKey && !event.metaKey && !event.altKey) {
    const index = Number(event.key) - 1;
    if (index < albumTracks.length) {
      event.preventDefault();
      goToTrack(index, true, true);
    }
  }
});

function setSingleDragPosition(position) {
  if (singleMode) setSinglePosition(position);
}

function animationFrame(now) {
  if (selftestMode && selftestFinished) return;
  const dt = Math.min(.06, Math.max(0, (now - lastFrameTime) / 1000));
  lastFrameTime = now;
  let nominal = nominalAngularSpeed33 * speedMultiplier();
  if (motorOn) {
    const ramp = reducedMotion ? 1 : clamp((now - motorStartedAt) / 800, 0, 1);
    if (inertia) {
      const elapsed = (now - inertiaStartedAt) / 1000;
      const flickVelocity = inertiaDirection * inertiaVelocity;
      rotationVelocity = nominal + (flickVelocity - nominal) * Math.exp(-elapsed / .62);
      if (Math.abs(rotationVelocity - nominal) < 2) inertia = false;
    } else {
      rotationVelocity = nominal * ramp;
    }
    const audio = activeAudio();
    if (audio && !recordDragging) {
      if (inertia && !reducedMotion) {
        if (rotationVelocity <= 0) {
          audio.pause();
        } else {
          audio.playbackRate = clamp(rotationVelocity / nominal * speedMultiplier(), .25, 4);
          if (audio.paused) audio.play().catch(() => {});
        }
      } else if (!audio.paused) {
        audio.playbackRate = speedMultiplier() * (reducedMotion ? 1 : .5 + .5 * ramp);
      }
    }
  } else if (braking) {
    const progress = clamp((now - brakeStartedAt) / 720, 0, 1);
    rotationVelocity = brakeStartVelocity * Math.max(0, 1 - progress);
    const audio = activeAudio();
    const rate = brakeStartRate * (1 - progress);
    if (audio && !audio.paused) {
      if (rate < .25 || progress >= 1) {
        audio.pause();
        audio.playbackRate = speedMultiplier();
        braking = false;
        rotationVelocity = 0;
      } else {
        audio.playbackRate = rate;
      }
    } else if (progress >= 1) {
      braking = false;
      rotationVelocity = 0;
    }
  } else if (inertia) {
    const elapsed = (now - inertiaStartedAt) / 1000;
    const velocity = inertiaVelocity * Math.exp(-elapsed / 1.05);
    rotationVelocity = inertiaDirection * velocity;
    const audio = activeAudio();
    if (audio && inertiaDirection > 0 && velocity > nominal * .25 && !audio.paused) {
      audio.playbackRate = clamp(velocity / nominal * speedMultiplier(), .25, 4);
    } else if (audio && inertiaDirection < 0) {
      audio.pause();
    }
    if (velocity < nominal * .25) {
      inertia = false;
      rotationVelocity = 0;
      if (audio) audio.pause();
    }
  } else {
    rotationVelocity = 0;
  }
  if (!reducedMotion && !recordDragging && rotationVelocity) {
    rotationAngle += rotationVelocity * dt;
    updateRecordVisual();
  }
  requestAnimationFrame(animationFrame);
}
if (!selftestMode) requestAnimationFrame(animationFrame);

function addMixerSync() {
  document.querySelectorAll(".mixer").forEach(mixer => {
    const rows = [...mixer.querySelectorAll(".stem-row")];
    const audios = rows.map(row => row.querySelector("audio"));
    const seek = mixer.querySelector(".shared-seek");
    const timeLabel = mixer.querySelector(".mixer-time");
    let seeking = false;
    const durations = new Array(audios.length).fill(0);
    function commonDuration() {
      const ready = durations.filter(value => value > 0);
      return ready.length ? Math.min(...ready) : 0;
    }
    function setPosition(seconds, force = false) {
      for (const audio of audios) {
        if (audio.readyState < 1 || !Number.isFinite(audio.duration)) continue;
        const target = Math.min(seconds, Math.max(0, audio.duration - 0.02));
        if (force || Math.abs(audio.currentTime - target) > 0.05) {
          try { audio.currentTime = target; } catch (_) {}
        }
      }
    }
    function applyMix() {
      const anySolo = rows.some(row => row.querySelector(".solo").getAttribute("aria-pressed") === "true");
      rows.forEach((row, index) => {
        const muted = row.querySelector(".mute").checked;
        const solo = row.querySelector(".solo").getAttribute("aria-pressed") === "true";
        audios[index].muted = muted || (anySolo && !solo);
        audios[index].volume = Number(row.querySelector(".stem-volume").value);
      });
    }
    audios.forEach((audio, index) => {
      audio.addEventListener("loadedmetadata", () => {
        durations[index] = audio.duration;
        const duration = commonDuration();
        if (duration > 0) seek.max = String(duration);
      });
      audio.addEventListener("timeupdate", () => {
        if (index === 0 && !seeking) {
          seek.value = String(audio.currentTime);
          timeLabel.textContent = formatTime(audio.currentTime);
        }
      });
      rows[index].querySelector(".mute").addEventListener("change", applyMix);
      rows[index].querySelector(".stem-volume").addEventListener("input", applyMix);
      rows[index].querySelector(".solo").addEventListener("click", event => {
        const button = event.currentTarget;
        button.setAttribute("aria-pressed", button.getAttribute("aria-pressed") !== "true");
        applyMix();
      });
    });
    seek.addEventListener("pointerdown", () => { seeking = true; });
    seek.addEventListener("pointerup", () => { seeking = false; });
    seek.addEventListener("input", () => {
      const seconds = Number(seek.value);
      setPosition(seconds, true);
      timeLabel.textContent = formatTime(seconds);
    });
    mixer.querySelector(".play-all").addEventListener("click", () => {
      applyMix();
      const master = audios[0];
      if (master && master.readyState >= 1) setPosition(master.currentTime);
      audios.forEach(audio => audio.play().catch(() => {}));
    });
    mixer.querySelector(".pause-all").addEventListener("click", () => audios.forEach(audio => audio.pause()));
    mixer.querySelector(".stop-all").addEventListener("click", () => {
      audios.forEach(audio => {
        audio.pause();
        if (audio.readyState >= 1) {
          try { audio.currentTime = 0; } catch (_) {}
        }
      });
      seek.value = "0";
      timeLabel.textContent = "00:00";
    });
    mixerSyncTimers.push(window.setInterval(() => {
      const master = audios[0];
      if (!master || master.paused || master.ended) return;
      audios.slice(1).forEach(audio => {
        if (audio.readyState >= 1 && Math.abs(audio.currentTime - master.currentTime) > 0.05) {
          try { audio.currentTime = Math.min(master.currentTime, Math.max(0, audio.duration - 0.02)); } catch (_) {}
        }
      });
      if (!seeking) {
        seek.value = String(master.currentTime);
        timeLabel.textContent = formatTime(master.currentTime);
      }
    }, 250));
  });
}
if (!selftestMode) addMixerSync();

async function runSelftest() {
  const results = [];
  const check = (name, passed, detail) => {
    results.push({ name, passed, detail });
  };
  const waitForMetadata = async () => {
    const start = performance.now();
    while (performance.now() - start < 16000) {
      if (timelineReady || albumTracks.some(track => track.audio.error)) return;
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  };
  const simulateRecordDrag = async degrees => {
    const before = positionNow();
    const rect = record.getBoundingClientRect();
    const radius = rect.width * .32;
    const steps = Math.max(1, Math.round(Math.abs(degrees) / 22.5));
    const pointerId = 77;
    const send = (type, angle, buttons) => {
      const radians = angle * Math.PI / 180;
      record.dispatchEvent(new PointerEvent(type, {
        bubbles: true,
        cancelable: true,
        pointerId,
        pointerType: "mouse",
        isPrimary: true,
        button: 0,
        buttons,
        clientX: rect.left + rect.width / 2 + Math.cos(radians) * radius,
        clientY: rect.top + rect.height / 2 + Math.sin(radians) * radius
      }));
    };
    send("pointerdown", 0, 1);
    for (let step = 1; step <= steps; step++) {
      await new Promise(resolve => setTimeout(resolve, 16));
      send("pointermove", degrees * step / steps, 1);
    }
    send("pointerup", degrees, 0);
    const releaseInertia = inertia;
    const releaseDirection = inertiaDirection;
    const releaseVelocity = dragAngularVelocity;
    for (const track of albumTracks) track.audio.pause();
    motorOn = false;
    braking = false;
    inertia = false;
    return { before, after: positionNow(), releaseInertia, releaseDirection, releaseVelocity };
  };
  try {
    await waitForMetadata();
    const shellWidth = document.querySelector(".room-shell").getBoundingClientRect().width;
    const plinthWidth = document.querySelector(".plinth").getBoundingClientRect().width;
    const sleeveWidth = document.querySelector(".sleeve").getBoundingClientRect().width;
    check("responsive viewport width", document.documentElement.scrollWidth <= window.innerWidth,
      `inner=${window.innerWidth}; document=${document.documentElement.scrollWidth}; shell=${shellWidth.toFixed(1)}; plinth=${plinthWidth.toFixed(1)}; sleeve=${sleeveWidth.toFixed(1)}`);
    const geometry = window.currentArmGeometry;
    const pivotRect = document.getElementById("arm-pivot").getBoundingClientRect();
    const stylusRect = document.getElementById("stylus-head").getBoundingClientRect();
    const pivotError = Math.hypot(
      geometry.pivotX - (pivotRect.left + pivotRect.width / 2),
      geometry.pivotY - (pivotRect.top + pivotRect.height / 2)
    );
    const stylusCenterX = stylusRect.left + stylusRect.width / 2;
    const stylusCenterY = stylusRect.top + stylusRect.height / 2;
    const stylusError = Math.hypot(
      geometry.targetX - stylusCenterX,
      geometry.targetY - stylusCenterY
    );
    const shaftRect = document.getElementById("arm-assembly").getBoundingClientRect();
    const radians = geometry.angle * Math.PI / 180;
    const expectedWidth = Math.abs(Math.cos(radians)) * geometry.length + Math.abs(Math.sin(radians));
    const expectedHeight = Math.abs(Math.sin(radians)) * geometry.length + Math.abs(Math.cos(radians));
    const shaftError = Math.max(Math.abs(shaftRect.width - expectedWidth), Math.abs(shaftRect.height - expectedHeight));
    check("tonearm shaft joins its pivot and stylus", pivotError < 2 && stylusError < 2 && shaftError < 2,
      `pivot=${pivotError.toFixed(1)}px; stylus=${stylusError.toFixed(1)}px; shaft=${shaftError.toFixed(1)}px`);
    const label = document.getElementById("record-label");
    const labelTitle = document.getElementById("label-title");
    const spindle = label.querySelector(".spindle");
    const labelYear = label.querySelector(".label-year");
    const labelRect = label.getBoundingClientRect();
    const titleRect = labelTitle.getBoundingClientRect();
    const spindleRect = spindle.getBoundingClientRect();
    const yearRect = labelYear.getBoundingClientRect();
    const labelOk = Math.abs(labelRect.width - labelRect.height) < 1 &&
      labelTitle.scrollWidth <= labelTitle.clientWidth + 1 &&
      titleRect.bottom <= spindleRect.top + 1 &&
      spindleRect.bottom <= yearRect.top + 1;
    check("center label is circular with clear one-line text", labelOk,
      `label=${labelRect.width.toFixed(1)}×${labelRect.height.toFixed(1)}; title=${labelTitle.clientWidth}px; spindle gap=${(spindleRect.top - titleRect.bottom).toFixed(1)}px`);
    const durationsOk = albumTracks.length > 0 && albumTracks.every(track => track.duration > 0);
    check("all representative durations > 0", durationsOk, albumTracks.map(track => formatTime(track.duration)).join(", "));
    const pins = [...document.querySelectorAll(".track-pin")];
    const pinsOutsideRecord = pins.length === albumTracks.length && pins.every(pin => !record.contains(pin));
    check("pins are outside the rotating element", pinsOutsideRecord, `outside=${pins.filter(pin => !record.contains(pin)).length}/${pins.length}`);
    const centersBeforeSpin = pins.map(pin => {
      const rect = pin.getBoundingClientRect();
      return { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 };
    });
    const savedRotation = rotationAngle;
    rotationAngle += nominalAngularSpeed33 * 2;
    updateRecordVisual();
    await new Promise(resolve => setTimeout(resolve, 16));
    const maxPinMovement = Math.max(0, ...pins.map((pin, index) => {
      const rect = pin.getBoundingClientRect();
      return Math.hypot(rect.left + rect.width / 2 - centersBeforeSpin[index].x, rect.top + rect.height / 2 - centersBeforeSpin[index].y);
    }));
    rotationAngle = savedRotation;
    updateRecordVisual();
    check("pin centers stay fixed through two seconds of motor rotation", maxPinMovement < 1, `maximum movement=${maxPinMovement.toFixed(3)}px`);
    const radii = pins.map(pin => Number(pin.dataset.radius));
    const pinOk = pins.length === albumTracks.length && radii.every((radius, index) => index === 0 || radius < radii[index - 1]);
    check("one pin per track with monotonically decreasing radii", pinOk, radii.map(value => value.toFixed(3)).join(" > "));
    const angles = pins.map(pin => Number(pin.dataset.angle));
    const cueLine = grooveAngle * 180 / Math.PI + 28;
    const uniqueAngles = new Set(angles.map(angle => angle.toFixed(3))).size === albumTracks.length;
    const alternatingAngles = angles.every((angle, index) => Math.abs(angle - (cueLine + PIN_FAN_START + index * PIN_FAN_STEP)) < .001);
    const anglesOk = pins.length === albumTracks.length && uniqueAngles && alternatingAngles;
    check("pin angles fan out from the arm cue line and remain distinct", anglesOk,
      `${angles.map(angle => (angle - cueLine).toFixed(2)).join("°, ")}° from cue line`);
    const hitTargets = pins.map(pin => {
      const rect = pin.getBoundingClientRect();
      const hitWidth = Number.parseFloat(getComputedStyle(pin, "::before").width);
      const hitHeight = Number.parseFloat(getComputedStyle(pin, "::before").height);
      return {
        x: rect.left + rect.width / 2,
        y: rect.top + rect.height / 2,
        radius: Math.min(hitWidth, hitHeight) / 2,
        width: hitWidth,
        height: hitHeight
      };
    });
    const circleOverlapShare = (a, b) => {
      const distance = Math.hypot(a.x - b.x, a.y - b.y);
      const radius = Math.min(a.radius, b.radius);
      if (distance >= a.radius + b.radius) return 0;
      const area = a.radius ** 2 * Math.acos((distance ** 2 + a.radius ** 2 - b.radius ** 2) / (2 * distance * a.radius)) +
        b.radius ** 2 * Math.acos((distance ** 2 + b.radius ** 2 - a.radius ** 2) / (2 * distance * b.radius)) -
        .5 * Math.sqrt(Math.max(0, (-distance + a.radius + b.radius) * (distance + a.radius - b.radius) * (distance - a.radius + b.radius) * (distance + a.radius + b.radius)));
      return area / (Math.PI * radius ** 2);
    };
    let maxHitOverlap = 0;
    let maxHitOverlapPair = "";
    for (let left = 0; left < hitTargets.length; left++) {
      for (let right = left + 1; right < hitTargets.length; right++) {
        const overlap = circleOverlapShare(hitTargets[left], hitTargets[right]);
        if (overlap > maxHitOverlap) {
          maxHitOverlap = overlap;
          maxHitOverlapPair = `${left + 1}/${right + 1}, distance=${Math.hypot(hitTargets[left].x - hitTargets[right].x, hitTargets[left].y - hitTargets[right].y).toFixed(1)}px`;
        }
      }
    }
    const hitAreasOk = hitTargets.every(target => target.width >= 28 && target.height >= 28) && maxHitOverlap <= .3;
    check("pin hit areas are at least 28px and overlap at most 30%", hitAreasOk, `minimum=${Math.min(...hitTargets.map(target => Math.min(target.width, target.height))).toFixed(0)}px; maximum overlap=${(maxHitOverlap * 100).toFixed(1)}% between ${maxHitOverlapPair}`);
    if (timelineReady && pins.length >= 6) {
      const cueStart = performance.now();
      pins[3].click();
      await new Promise(resolve => setTimeout(resolve, 50));
      pins[5].click();
      const cueElapsed = performance.now() - cueStart;
      for (const track of albumTracks) track.audio.pause();
      motorOn = false;
      braking = false;
      inertia = false;
      const trackSixStart = albumTracks[5].offset;
      const pinPosition = positionNow();
      const recordRadius = record.getBoundingClientRect().width / 2;
      const expectedRadius = recordRadius * (grooveOuterRatio - trackSixStart / totalDuration * (grooveOuterRatio - grooveInnerRatio));
      const observedRadius = window.currentGrooveRadius;
      const transitionDuration = parseFloat(getComputedStyle(document.getElementById("arm-assembly")).transitionDuration) * 1000;
      const transitionOk = reducedMotion ? transitionDuration < 1 : transitionDuration > 0 && transitionDuration <= 300;
      const cueOk = currentTrackIndex === 5 && Math.abs(pinPosition - trackSixStart) < .5 &&
        Math.abs(observedRadius - expectedRadius) < 1 && cueElapsed < 100 && transitionOk;
      check("pin 4 then pin 6 retargets the arm within 100ms", cueOk,
        `track=${currentTrackIndex + 1}; radius=${observedRadius.toFixed(2)}/${expectedRadius.toFixed(2)}px; clicks=${cueElapsed.toFixed(1)}ms; arm transition=${transitionDuration.toFixed(0)}ms`);
      const angleStart = window.currentTonearmAngle;
      const forward = await simulateRecordDrag(360);
      const angleForward = window.currentTonearmAngle;
      const forwardOk = Math.abs((forward.after - forward.before) - 1.8) <= .5;
      check("one dragged forward revolution advances about 1.8 s", forwardOk, `${(forward.after - forward.before).toFixed(3)} s`);
      const forwardReleaseOk = forward.releaseInertia && forward.releaseDirection === 1 && forward.releaseVelocity > 0;
      check("forward release momentum keeps its direction", forwardReleaseOk,
        `velocity=${forward.releaseVelocity.toFixed(1)}deg/s; direction=${forward.releaseDirection}`);
      const backward = await simulateRecordDrag(-180);
      const angleBackward = window.currentTonearmAngle;
      const backwardOk = Math.abs((backward.after - backward.before) + .9) <= .5;
      check("half dragged reverse revolution seeks back about 0.9 s", backwardOk, `${(backward.after - backward.before).toFixed(3)} s`);
      const backwardReleaseOk = backward.releaseInertia && backward.releaseDirection === -1 && backward.releaseVelocity < 0;
      check("reverse release momentum keeps its direction", backwardReleaseOk,
        `velocity=${backward.releaseVelocity.toFixed(1)}deg/s; direction=${backward.releaseDirection}`);
      const armForwardDelta = angleForward - angleStart;
      const armReverseDelta = angleBackward - angleForward;
      const armOk = Math.sign(armForwardDelta) === -Math.sign(armReverseDelta) &&
        Math.abs(armForwardDelta) > .0001 && Math.abs(armReverseDelta) > .0001;
      check("tonearm angle follows groove position monotonically", armOk, `${angleStart.toFixed(4)} → ${angleForward.toFixed(4)} → ${angleBackward.toFixed(4)} deg`);
    } else {
      check("pin / scrub / tonearm tests", false, "timeline or pins not ready");
    }
  } catch (error) {
    check("self-test runtime", false, error && error.stack ? error.stack : String(error));
  }
  const failed = results.filter(result => !result.passed);
  selftestOutput.hidden = false;
  selftestOutput.textContent =
    (failed.length ? "SELFTEST FAIL" : "SELFTEST PASS") + String.fromCharCode(10) +
    results.map(result => (result.passed ? "PASS" : "FAIL") + " | " + result.name + " | " + result.detail).join(String.fromCharCode(10));
  for (const track of albumTracks) track.audio.pause();
  motorOn = false;
  braking = false;
  selftestFinished = true;
  mixerSyncTimers.forEach(timer => clearInterval(timer));
  freezeTonearm();
  armInstant = true;
  updateDisplay();
  armInstant = false;
  if (selftestMode) {
    document.activeElement?.blur();
    document.documentElement.style.scrollBehavior = "auto";
    window.scrollTo(0, 0);
  }
}
if (selftestMode) {
  document.documentElement.style.scrollBehavior = "auto";
  window.scrollTo(0, 0);
  selftestOutput.hidden = false;
  selftestOutput.textContent = "SELFTEST RUNNING";
  setTimeout(runSelftest, 0);
}
</script>
</body>
</html>
"""
    if warning_html:
        html_page = html_page.replace("__WARNING__", warning_html)
    else:
        html_page = html_page.replace("__WARNING__", "")
    media = "\n".join(
        f'<audio class="lp-metadata-track" data-track-index="{index}" '
        f'data-number="{html.escape(str(item.get("number", "")), quote=True)}" '
        f'data-title="{html.escape(item["title"], quote=True)}" '
        f'data-path="{html.escape(item["path"], quote=True)}" '
        f'preload="metadata" src="{html.escape(item["href"], quote=True)}"></audio>'
        for index, item in enumerate(reps)
    ) + "\n"
    html_page = html_page.replace("__TRACK_ROWS__", track_rows)
    html_page = html_page.replace("__LIBRARY__", items_html)
    html_page = html_page.replace("__LP_MEDIA__", media)
    return html_page


def main() -> int:
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sections, audio_items, warnings = build_inventory()
    items_html, rendered_count = render_sections(sections)
    if rendered_count != len({item["path"] for item in audio_items}):
        raise RuntimeError("Player item count is inconsistent")
    page = render_page(sections, items_html, warnings)
    missing = validate_sources(page)
    if missing:
        raise RuntimeError("Player source path validation failed: " + "; ".join(missing))
    OUTPUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")
    print(f"Sections: {len(sections)}")
    print(f"Takes: {sum(len(section['takes']) for section in sections)}")
    print(f"Audio items: {rendered_count}")
    print("Representative files: parsed from tracklist" if not warnings else "Warnings: " + " | ".join(warnings))
    print("Source hrefs: all decode to existing repository files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
