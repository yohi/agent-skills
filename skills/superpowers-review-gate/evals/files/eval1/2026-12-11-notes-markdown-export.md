# notes Markdown エクスポート Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Markdown エクスポートを追加する
**Architecture:** 既存 Exporter プロトコルに MarkdownExporter を追加
**Tech Stack:** Python 3.11 標準ライブラリ, pytest
**Spec:** docs/superpowers/specs/2026-12-10-notes-markdown-export-design.md

## Global Constraints
- Python 3.11、標準ライブラリのみ

---

### Task 1: slugify

**Files:** Create `notes/slug.py`, Test `tests/test_slug.py`

**Interfaces:**
- Produces: `slugify(title: str) -> str`, `unique_name(base: str, taken: set[str]) -> str`

- [ ] Step 1: 失敗するテストを書く
```python
def test_slugify_basic():
    assert slugify("Hello World!") == "hello-world"

def test_unique_name_collision():
    assert unique_name("a", {"a", "a-2"}) == "a-3"
```
- [ ] Step 2: `pytest tests/test_slug.py -v` → FAIL (ImportError)
- [ ] Step 3: 実装
```python
import re
import unicodedata

def slugify(title: str) -> str:
    normalized = unicodedata.normalize("NFKC", title).lower()
    normalized = re.sub(r"[^\w\s-]", "", normalized)
    normalized = re.sub(r"[\s_]+", "-", normalized).strip("-")
    return normalized or "untitled"

def unique_name(base: str, taken: set[str]) -> str:
    if base not in taken:
        return base
    i = 2
    while f"{base}-{i}" in taken:
        i += 1
    return f"{base}-{i}"
```
- [ ] Step 4: `pytest tests/test_slug.py -v` → PASS
- [ ] Step 5: Commit

### Task 2: レンダリング

**Files:** Create `notes/render.py`, Test `tests/test_render.py`

**Interfaces:**
- Consumes: `Note`（既存 `notes/model.py`）
- Produces: `render_note(note: Note) -> str`

- [ ] Step 1: 失敗するテストを書く
```python
def test_render_front_matter():
    note = Note(title="T", body="b", created_at=datetime(2026, 1, 1), tags=["x"])
    out = render_note(note)
    assert out.startswith("---\ntitle: T\ncreated_at: 2026-01-01T00:00:00\ntags: [x]\n---\n")
    assert out.endswith("b\n")
```
- [ ] Step 2: `pytest tests/test_render.py -v` → FAIL
- [ ] Step 3: 実装
```python
def render_note(note: Note) -> str:
    lines = ["---"]
    lines.append(f"title: {note.title}")
    lines.append(f"created_at: {note.created_at.isoformat()}")
    lines.append(f"tags: [{', '.join(note.tags)}]")
    lines.append("---")
    lines.append("")
    lines.append(note.body)
    return "\n".join(lines) + "\n"
```
- [ ] Step 4: `pytest tests/test_render.py -v` → PASS
- [ ] Step 5: Commit

### Task 3: MarkdownExporter

**Files:** Create `notes/exporters/markdown.py`, Test `tests/test_markdown_exporter.py`

**Interfaces:**
- Consumes: `slugify`, `unique_name`（Task 1）, `render_markdown(note: Note) -> str`（Task 2）
- Produces: `MarkdownExporter.export(notes: list[Note], out_dir: Path) -> list[Path]`

- [ ] Step 1: 失敗するテストを書く
```python
def test_export_writes_one_file_per_note(tmp_path):
    notes = [Note(title="A", body="1", created_at=datetime(2026,1,1), tags=[]),
             Note(title="A", body="2", created_at=datetime(2026,1,2), tags=[])]
    paths = MarkdownExporter().export(notes, tmp_path)
    assert [p.name for p in paths] == ["a.md", "a-2.md"]
```
- [ ] Step 2: `pytest tests/test_markdown_exporter.py -v` → FAIL
- [ ] Step 3: 実装
```python
from pathlib import Path
from notes.render import render_markdown
from notes.slug import slugify, unique_name

class MarkdownExporter:
    def export(self, notes, out_dir: Path) -> list[Path]:
        out_dir.mkdir(parents=True, exist_ok=True)
        taken: set[str] = set()
        paths = []
        for note in notes:
            name = unique_name(slugify(note.title), taken)
            taken.add(name)
            path = out_dir / f"{name}.md"
            path.write_text(render_markdown(note), encoding="utf-8")
            paths.append(path)
        return paths
```
- [ ] Step 4: `pytest tests/test_markdown_exporter.py -v` → PASS
- [ ] Step 5: Commit

### Task 4: CLI 配線

**Files:** Modify `notes/cli.py`, Test `tests/test_cli_export.py`

- [ ] Step 1: `--format md` を受け付けるテストを書く
- [ ] Step 2: FAIL を確認
- [ ] Step 3: `export` サブコマンドに `md` を追加し MarkdownExporter を呼ぶ
- [ ] Step 4: PASS を確認
- [ ] Step 5: Commit
