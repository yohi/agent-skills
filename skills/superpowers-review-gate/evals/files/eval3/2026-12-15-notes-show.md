# notes show Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** `notes show <id>` を追加する
**Architecture:** cli.py に show サブコマンドを追加し NoteStore を直接呼ぶ
**Tech Stack:** Python 3.11, argparse, pytest
**Spec:** docs/superpowers/specs/2026-12-14-notes-show-design.md

## Global Constraints
- ストレージ層は変更しない

## Review Focus
- 空本文のメモ: 空行 1 行を出力して終了コード 0（Task 1 にテスト追加）

---

### Task 1: show サブコマンド

**Files:** Modify `notes/cli.py`, Test `tests/test_cli_show.py`

**Interfaces:**
- Consumes: `NoteStore.get(id: str) -> Note | None`
- Produces: `cmd_show(args: argparse.Namespace, store: NoteStore) -> int`

- [ ] Step 1: 失敗するテストを書く
```python
def test_show_prints_body(capsys, store_with_note):
    assert main(["show", "abc-1"], store=store_with_note) == 0
    assert capsys.readouterr().out == "hello\n"

def test_show_missing(capsys, empty_store):
    assert main(["show", "nope"], store=empty_store) == 1
    assert "not found" in capsys.readouterr().err

def test_show_empty_body(capsys, store_with_empty_note):
    assert main(["show", "e-1"], store=store_with_empty_note) == 0
    assert capsys.readouterr().out == "\n"
```
- [ ] Step 2: `pytest tests/test_cli_show.py -v` → FAIL
- [ ] Step 3: `cmd_show(args, store) -> int` を `notes/cli.py` に実装。ID 形式のバリデーションは適切に行う
- [ ] Step 4: `pytest tests/test_cli_show.py -v` → PASS
- [ ] Step 5: Commit

### Task 2: 表示キャッシュ

**Files:** Create `notes/cache.py`, Test `tests/test_cache.py`

**Interfaces:**
- Produces: `ShowCache.get_or_load(id: str, loader: Callable[[str], Note | None]) -> Note | None`

- [ ] Step 1: キャッシュヒット時に loader が呼ばれないテストを書く
- [ ] Step 2: FAIL を確認
- [ ] Step 3: `functools.lru_cache` ベースで実装し、`cmd_show` から使う
- [ ] Step 4: PASS を確認
- [ ] Step 5: Commit
