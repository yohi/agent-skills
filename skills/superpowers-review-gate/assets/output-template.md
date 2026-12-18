# Output Template

Emit exactly this shape. Replace `<...>`; drop optional sections that are
empty, except `確認事項` and `Finding 一覧`, which say `なし` when empty.

Keep it compact without dropping content:

- Goal Contract: list stated items only; put all `UNSPECIFIED` items on one
  line (`UNSPECIFIED: AUTHORITY, HOLD_SCOPE`).
- Finding `状態` line: only in re-reviews.
- `未証明条件 / Owner 判断`: omit when there is none.
- `次工程`: only rows that apply.
- Each finding field states the point once; do not restate the same evidence
  in `問題` and `なぜ問題か`.

---

**総評:** <2–4 lines: what was reviewed, the decisive issues>

**Implementation Readiness:** `<BLOCKED | NEEDS REVISION | READY>` /
**Document Readiness:** `<DOCUMENT_READY | DOCUMENT_READY_WITH_BLOCKERS | DOCUMENT_REVISION_REQUIRED | DOCUMENT_NOT_ASSESSABLE>`

~~~~markdown
# 修正プロンプト

修正スコープ: ドキュメントのみ
**DO NOT MODIFY SOURCE CODE** — 修正対象は下記レビュー対象ドキュメントに限定する。

> **本レビューの指摘を鵜呑みにしないこと。** 各 Finding は修正着手前に必ず自身で妥当性を評価する。対象ドキュメント・コード・上流スキルの実記述と照合し、誤検知・前提の誤り・過剰な要求と判断したものは修正せず、その理由を記録して報告する。

## レビュー対象

- 設計書: `<path or 未提供>`
- 実装計画書: `<path or 未提供>`
- 差分確定経路: `<helper script | gh api compare | .diff | local git | 該当なし>`（比較元: `<base>`）
- 参照した上流スキル: `<loaded current version | bundled checklist>`

## Project Goal Contract

| 項目 | 内容 |
|---|---|
| PROJECT_GOAL | <… or UNSPECIFIED> |
| DELIVERABLES | <…> |
| SUCCESS_CRITERIA | <…> |
| AUTHORITY | <…> |
| HOLD_SCOPE | <…> |
| OWNER_DECISIONS | <…> |

## 判定

- Implementation Readiness: `<…>`
- Document Readiness: `<…>`
- Owner 受入 / 設計採択 / Implementation GO / Gate 解除: いずれも未承認（本レビューは承認を代行しない）

## Finding 一覧

### <ID 例: SRG-001> [<Blocker|Major|Minor>] [Confidence: <High|Medium|Low>] <短い見出し>

- **状態（再レビュー時）:** <RESOLVED | PARTIALLY RESOLVED | UNRESOLVED | REGRESSED | NOT APPLICABLE | 新規>
- **場所:** `<file>:<section or line>`
- **問題:** <何が起きているか。引用で根拠を示す>
- **なぜ問題か:** <実装者がどんな設計判断を迫られるか / 何が壊れるか>
- **修正方針:** <どの文書のどの節をどう直すか>
- **完了条件:** <修正後に確認できる状態>
- **未証明条件 / Owner 判断:** <あれば>

## 確認事項

- <低確信度だが重要な可能性。なければ「なし」>

## 今回のレビューの貢献と残作業

- <成果物の完成にどう寄与したか>
- <文書上の残作業>

## 次工程

| 分類 | 内容 | 優先理由 | 必要な権限・承認状態 | 終了条件 |
|---|---|---|---|---|
| <DOCUMENT_REMEDIATION / EVIDENCE_CHECK / OWNER_DECISION / IMPLEMENTATION_HOLD> | <…> | <…> | <…> | <…> |

## 完了条件

- 上記 Finding のうち Blocker / Major がすべて解消されていること
  （誤検知として理由が記録され、再レビューで `NOT APPLICABLE` と判定されたものも
  満たしたものとみなす）
- 設計書と実装計画書の両方をレビューした場合のみ: 両者に仕様・用語・型/インターフェース・エラー処理・テスト方針・非機能要件の乖離がないこと（片方のみのレビューではこの条件を適用しない）
- ソースコードに変更がないこと
~~~~
