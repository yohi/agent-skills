# notes CLI: show コマンド 設計書

## 意図と背景
メモ ID を指定して 1 件の本文を端末に表示したい。現状は `list` で一覧しか見られない。

## ゴール / 非ゴール / アンチゴール
- ゴール: `notes show <id>` で本文を標準出力へ表示
- 非ゴール: 編集、ページャ連携
- アンチゴール: `list` の出力形式が変わること

## 制約
- 既存 `NoteStore.get(id: str) -> Note | None` を使う（ストレージ層は変更しない）

## アプローチ
1. `cli.py` に `show` サブコマンドを追加し NoteStore を直接呼ぶ（採用: Owner 選択）
2. 新しい service 層を挟む（不採用: 現状の CLI は全コマンドが NoteStore 直呼び）

## エラー処理
- ID が存在しない: 標準エラーに `note not found: <id>` を出し終了コード 2
- ID 形式不正（英数字とハイフン以外）: 標準エラーに `invalid note id: <id>` を出し終了コード 2

## テスト方針
- CLI レベルの pytest（capsys）で正常系と 2 種のエラーを確認
