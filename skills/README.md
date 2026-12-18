# Agent Skills

このディレクトリでは、あなた専用の自作エージェントスキル（Agent Skills）を管理します。

## スキルの追加方法

1. `skills/` ディレクトリ内に、新しいスキル名のフォルダを作成します（例：`skills/my-useful-skill/`）。
2. そのフォルダ内に `SKILL.md` を作成し、YAMLフロントマター（`name` と `description`）およびエージェントへの指示を記述します。
3. 必要に応じて、`scripts/` フォルダを追加して実行可能なスクリプトを配置します。

## スキルの構成例

```text
skills/
└── my-useful-skill/
    ├── SKILL.md            # スキルの指示定義（必須）
    └── scripts/            # 実行スクリプト（任意）
        └── run.sh
```

## 登録スキル一覧

| スキル名 | 役割 | 使う場面 | 補足 |
|---|---|---|---|
| `agent-driven-setup` | AI エージェント主導のセットアップ導入 | リポジトリのインストールや開発環境構築を AI エージェントへ委譲できるようにしたいとき | 既存資産の調査、Setup Contract による静的監査・E2E検証（MCP/CLI対応）までカバー |
| `codecov-coverage` | Codecov Coverageの読み取り専用分析 | PR・Commit・FileのCoverage、未テスト行、低下を調査したいとき | 公式API v2、SHA照合、Python標準ライブラリ |
| `doc-sync-verifier` | ドキュメント整合性の検証 | 仕様書・設計書・表の不一致を裏取りしたいとき | ソースコードではなく文書だけを根拠に判断 |
| `git-master` | Git 操作の安全な実行 | コミット分割、履歴整理、履歴調査をしたいとき | Conventional Commits（日本語）に対応 |
| `github-quality-setup` | GitHub 品質・セキュリティ基盤の構築 | CodeRabbit / Dependabot / CodeQL / Semgrep / SonarCloud / Codecov などを入れたいとき | 参照資料として `references/tool-configs.md` と `evals/evals.json` を含む |
| `github-release-packages` | リリース・パッケージ公開の自動化 | release-please による GitHub Releases 作成や npm / Docker (ghcr.io) / Python / Go / Rust 等のパッケージ公開を構築したいとき | 言語別設定 (`references/`)、マニフェストモードに対応 |
| `makefile-organization` | Makefile の分割・整理 | 大きな Makefile を機能別に整理したいとき | 詳細仕様は `REFERENCE.md` に分離 |
| `superpowers-review-gate` | superpowers 設計書・実装計画の実装着手前レビュー | brainstorming / writing-plans の成果物（またはそれを含むブランチ URL）を実装前に審査したいとき | 読み取り専用。Implementation / Document Readiness を分離し、ドキュメント限定の修正プロンプトを出力 |
| `temporary-credential-agent` | 一時クレデンシャルによる安全なクラウド操作 | AWS / Cloudflare / Grafana / HCP Terraform 等に対して秘密値を隠蔽したまま最小権限で調査・設定を実行したいとき | Bitwarden Secrets Manager 連携、権限隔離・監査・回収ポリシーを定義 |

必要なら、各スキル名から `skills/<name>/SKILL.md` を開いて詳細を確認してください。
