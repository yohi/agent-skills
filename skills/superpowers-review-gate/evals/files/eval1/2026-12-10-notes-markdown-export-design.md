# notes CLI: Markdown エクスポート 設計書

## 意図と背景
`notes` CLI のユーザーが、メモを他ツール（Obsidian 等）へ移行できるよう、メモを Markdown ファイルとして書き出したい。現状は JSON エクスポートのみ。

## ゴール / 非ゴール / アンチゴール
- ゴール: `notes export --format md <dir>` で全メモを 1 メモ 1 ファイルで書き出す
- 非ゴール: インポート、添付ファイルの書き出し
- アンチゴール: 既存 JSON エクスポートの出力が変わること

## 制約
- Python 3.11、標準ライブラリのみ
- 既存の `notes/exporters/` 配下の Exporter プロトコルに従う

## アプローチ
1. 既存 Exporter プロトコルに `MarkdownExporter` を追加（採用: Owner 選択。既存 JSON と同じ拡張点で済むため）
2. pandoc を外部呼び出し（不採用: 依存追加）
3. テンプレートエンジン導入（不採用: YAGNI）

## 設計
- `notes/render.py` に `render_note(note: Note) -> str` を置き、YAML front matter（title, created_at, tags）＋本文を返す
- `notes/exporters/markdown.py` に `MarkdownExporter.export(notes: list[Note], out_dir: Path) -> list[Path]`
- ファイル名は `slugify(title)`、衝突時は `-2`, `-3` を付与
- 出力先が存在しない場合は作成。書き込み不可なら `ExportError` を送出し CLI は終了コード 1

## 作り手に任せる部分
- slugify の実装詳細、テスト fixture の具体値
