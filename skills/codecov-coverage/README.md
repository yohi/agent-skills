# Codecov Coverage

既存の Codecov データを公式 REST API v2 から取得する読み取り専用 Skill です。
CI の設定・Coverage upload・Quality Gate の変更は行いません。

## 利用

Python 3.9+ が必要です。個人用 API Access Token を承認済みの秘密情報管理手段から
環境変数 CODECOV_API_TOKEN に設定してください。CI の CODECOV_TOKEN とは区別します。
詳細は [SKILL.md](SKILL.md) を参照してください。
CODECOV_SKILL_DIR には、対象リポジトリや PR checkout の外にある信頼済みの
インストール先（codecov-coverage ディレクトリ）の確認済み絶対パスを指定します。
信頼済みパスを確認できない場合は Token を使わず停止してください。

```bash
python3 "$CODECOV_SKILL_DIR/scripts/codecov.py" pr --repo yohi/justice --pr 447 --base "$BASE_SHA" --head "$HEAD_SHA"
python3 -m unittest discover -s "$CODECOV_SKILL_DIR/tests" -v
```

テストはネットワーク接続・実 Token を必要としません。API実環境へのアクセスは
利用者の承認と権限の範囲で実施してください。
