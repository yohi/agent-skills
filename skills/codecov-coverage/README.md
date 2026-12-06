# Codecov Coverage

既存の Codecov データを公式 REST API v2 から取得する読み取り専用 Skill です。
CI の設定・Coverage upload・Quality Gate の変更は行いません。

## 利用

Python 3.9+ が必要です。個人用 API Access Token を承認済みの秘密情報管理手段から
環境変数 CODECOV_API_TOKEN に設定してください。CI の CODECOV_TOKEN とは区別します。
詳細は [SKILL.md](SKILL.md) を参照してください。

```bash
python3 skills/codecov-coverage/scripts/codecov.py pr --repo yohi/justice --pr 447 --base "$BASE_SHA" --head "$HEAD_SHA"
python3 -m unittest discover -s skills/codecov-coverage/tests -v
```

テストはネットワーク接続・実 Token を必要としません。API実環境へのアクセスは
利用者の承認と権限の範囲で実施してください。
